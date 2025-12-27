-- Migration 001: Initial Schema
-- Created: 2025-12-26
-- Description: Create initial database schema for Ludo game
-- Target: PostgreSQL 15+

-- ==============================================================================
-- UP MIGRATION
-- ==============================================================================

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Games table
CREATE TABLE games (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    status VARCHAR(20) NOT NULL CHECK (status IN ('waiting', 'playing', 'finished')),
    player_count INTEGER NOT NULL CHECK (player_count BETWEEN 2 AND 4),
    current_player_index INTEGER NOT NULL DEFAULT 0 CHECK (current_player_index >= 0),
    winner_id UUID,
    dice_value INTEGER CHECK (dice_value BETWEEN 1 AND 6),
    consecutive_sixes INTEGER NOT NULL DEFAULT 0 CHECK (consecutive_sixes <= 3),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    finished_at TIMESTAMP WITH TIME ZONE
);

-- Players table
CREATE TABLE players (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    game_id UUID NOT NULL,
    player_index INTEGER NOT NULL CHECK (player_index BETWEEN 0 AND 3),
    name VARCHAR(50) NOT NULL DEFAULT 'Player',
    color VARCHAR(10) NOT NULL CHECK (color IN ('red', 'blue', 'green', 'yellow')),
    is_winner BOOLEAN NOT NULL DEFAULT FALSE,
    pieces_home INTEGER NOT NULL DEFAULT 4 CHECK (pieces_home BETWEEN 0 AND 4),
    pieces_finished INTEGER NOT NULL DEFAULT 0 CHECK (pieces_finished BETWEEN 0 AND 4),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    CONSTRAINT players_game_id_fkey FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE,
    CONSTRAINT players_unique_index UNIQUE(game_id, player_index),
    CONSTRAINT players_unique_color UNIQUE(game_id, color)
);

-- Pieces table
CREATE TABLE pieces (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    player_id UUID NOT NULL,
    piece_index INTEGER NOT NULL CHECK (piece_index BETWEEN 0 AND 3),
    position INTEGER NOT NULL DEFAULT -1, -- -1 = home, 0-51 = board positions, 52-57 = finish area
    is_home BOOLEAN NOT NULL DEFAULT TRUE,
    is_safe BOOLEAN NOT NULL DEFAULT FALSE,
    is_finished BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    CONSTRAINT pieces_player_id_fkey FOREIGN KEY (player_id) REFERENCES players(id) ON DELETE CASCADE,
    CONSTRAINT pieces_unique_index UNIQUE(player_id, piece_index)
);

-- Moves table
CREATE TABLE moves (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    game_id UUID NOT NULL,
    player_id UUID NOT NULL,
    piece_id UUID NOT NULL,
    move_sequence INTEGER NOT NULL,
    dice_value INTEGER NOT NULL CHECK (dice_value BETWEEN 1 AND 6),
    from_position INTEGER NOT NULL,
    to_position INTEGER NOT NULL,
    captured_piece_id UUID,
    is_undo BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    CONSTRAINT moves_game_id_fkey FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE,
    CONSTRAINT moves_player_id_fkey FOREIGN KEY (player_id) REFERENCES players(id) ON DELETE CASCADE,
    CONSTRAINT moves_piece_id_fkey FOREIGN KEY (piece_id) REFERENCES pieces(id) ON DELETE CASCADE,
    CONSTRAINT moves_captured_piece_fkey FOREIGN KEY (captured_piece_id) REFERENCES pieces(id)
);

-- Game settings table
CREATE TABLE game_settings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    game_id UUID NOT NULL,
    animation_speed DECIMAL(3,2) NOT NULL DEFAULT 1.00 CHECK (animation_speed BETWEEN 0.5 AND 2.0),
    sound_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    sound_volume DECIMAL(3,2) NOT NULL DEFAULT 0.75 CHECK (sound_volume BETWEEN 0.0 AND 1.0),
    auto_move BOOLEAN NOT NULL DEFAULT FALSE,
    show_valid_moves BOOLEAN NOT NULL DEFAULT TRUE,
    theme_variant VARCHAR(20) NOT NULL DEFAULT 'classic',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    CONSTRAINT game_settings_game_id_fkey FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE,
    CONSTRAINT game_settings_unique_game UNIQUE(game_id)
);

-- Add foreign key constraint for winner_id after players table is created
ALTER TABLE games ADD CONSTRAINT games_winner_id_fkey FOREIGN KEY (winner_id) REFERENCES players(id);

-- Create indexes
CREATE INDEX idx_games_status ON games(status);
CREATE INDEX idx_games_created_at ON games(created_at);
CREATE INDEX idx_games_player_count ON games(player_count);

CREATE INDEX idx_players_game_id ON players(game_id);
CREATE INDEX idx_players_color ON players(color);

CREATE INDEX idx_pieces_player_id ON pieces(player_id);
CREATE INDEX idx_pieces_position ON pieces(position);
CREATE INDEX idx_pieces_status ON pieces(is_home, is_finished);

CREATE INDEX idx_moves_game_id ON moves(game_id);
CREATE INDEX idx_moves_player_id ON moves(player_id);
CREATE INDEX idx_moves_sequence ON moves(game_id, move_sequence);
CREATE INDEX idx_moves_created_at ON moves(created_at);

-- Create triggers for updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE 'plpgsql';

CREATE TRIGGER update_games_updated_at BEFORE UPDATE ON games
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_pieces_updated_at BEFORE UPDATE ON pieces
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_game_settings_updated_at BEFORE UPDATE ON game_settings
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Create validation triggers
CREATE OR REPLACE FUNCTION validate_game_state()
RETURNS TRIGGER AS $$
BEGIN
    -- Ensure current_player_index is within valid range
    IF NEW.current_player_index >= NEW.player_count THEN
        RAISE EXCEPTION 'current_player_index must be less than player_count';
    END IF;

    -- Ensure finished games have a winner
    IF NEW.status = 'finished' AND NEW.winner_id IS NULL THEN
        RAISE EXCEPTION 'finished games must have a winner_id';
    END IF;

    -- Set finished_at timestamp for finished games
    IF NEW.status = 'finished' AND NEW.finished_at IS NULL THEN
        NEW.finished_at = NOW();
    ELSIF NEW.status != 'finished' THEN
        NEW.finished_at = NULL;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE 'plpgsql';

CREATE TRIGGER validate_games_state BEFORE INSERT OR UPDATE ON games
    FOR EACH ROW EXECUTE FUNCTION validate_game_state();

-- Create views
CREATE VIEW active_games AS
SELECT
    g.*,
    COUNT(p.id) as actual_player_count,
    STRING_AGG(p.name, ', ' ORDER BY p.player_index) as player_names
FROM games g
LEFT JOIN players p ON g.id = p.game_id
WHERE g.status IN ('waiting', 'playing')
GROUP BY g.id;

CREATE VIEW game_summaries AS
SELECT
    g.id,
    g.status,
    g.player_count,
    g.created_at,
    g.finished_at,
    EXTRACT(EPOCH FROM (COALESCE(g.finished_at, NOW()) - g.created_at)) as duration_seconds,
    w.name as winner_name,
    w.color as winner_color,
    COUNT(m.id) as total_moves
FROM games g
LEFT JOIN players w ON g.winner_id = w.id
LEFT JOIN moves m ON g.id = m.game_id AND m.is_undo = FALSE
GROUP BY g.id, w.name, w.color;

-- Create utility functions
CREATE OR REPLACE FUNCTION create_game(
    p_player_count INTEGER DEFAULT 4,
    p_player_names TEXT[] DEFAULT ARRAY['Player 1', 'Player 2', 'Player 3', 'Player 4']
)
RETURNS UUID AS $$
DECLARE
    game_id UUID;
    player_id UUID;
    colors TEXT[] := ARRAY['red', 'blue', 'green', 'yellow'];
    i INTEGER;
    j INTEGER;
BEGIN
    -- Create game
    INSERT INTO games (player_count, status)
    VALUES (p_player_count, 'waiting')
    RETURNING id INTO game_id;

    -- Create players and their pieces
    FOR i IN 0..(p_player_count - 1) LOOP
        INSERT INTO players (game_id, player_index, name, color)
        VALUES (
            game_id,
            i,
            COALESCE(p_player_names[i + 1], 'Player ' || (i + 1)),
            colors[i + 1]
        )
        RETURNING id INTO player_id;

        -- Create 4 pieces for each player
        FOR j IN 0..3 LOOP
            INSERT INTO pieces (player_id, piece_index)
            VALUES (player_id, j);
        END LOOP;
    END LOOP;

    -- Create default game settings
    INSERT INTO game_settings (game_id) VALUES (game_id);

    RETURN game_id;
END;
$$ LANGUAGE plpgsql;

-- Record migration
INSERT INTO schema_migrations (version, applied_at)
VALUES ('001', NOW())
ON CONFLICT (version) DO NOTHING;

-- ==============================================================================
-- DOWN MIGRATION
-- ==============================================================================

/*
-- To rollback this migration, run the following:

DROP VIEW IF EXISTS game_summaries;
DROP VIEW IF EXISTS active_games;
DROP FUNCTION IF EXISTS create_game(INTEGER, TEXT[]);
DROP FUNCTION IF EXISTS validate_game_state() CASCADE;
DROP FUNCTION IF EXISTS update_updated_at_column() CASCADE;
DROP TABLE IF EXISTS game_settings CASCADE;
DROP TABLE IF EXISTS moves CASCADE;
DROP TABLE IF EXISTS pieces CASCADE;
DROP TABLE IF EXISTS players CASCADE;
DROP TABLE IF EXISTS games CASCADE;
DROP EXTENSION IF EXISTS "uuid-ossp";

DELETE FROM schema_migrations WHERE version = '001';
*/