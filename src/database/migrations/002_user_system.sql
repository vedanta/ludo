-- Migration 002: User System and Statistics
-- Created: 2025-12-26
-- Description: Add user management, statistics, and multiplayer support for future phases
-- Target: PostgreSQL 15+

-- ==============================================================================
-- UP MIGRATION
-- ==============================================================================

-- Users table for online multiplayer
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(30) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    display_name VARCHAR(50) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login_at TIMESTAMP WITH TIME ZONE
);

-- User statistics
CREATE TABLE user_stats (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    games_played INTEGER NOT NULL DEFAULT 0,
    games_won INTEGER NOT NULL DEFAULT 0,
    total_moves INTEGER NOT NULL DEFAULT 0,
    total_playtime_seconds INTEGER NOT NULL DEFAULT 0,
    longest_game_seconds INTEGER NOT NULL DEFAULT 0,
    favorite_color VARCHAR(10) CHECK (favorite_color IN ('red', 'blue', 'green', 'yellow')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    CONSTRAINT user_stats_user_id_fkey FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT user_stats_unique_user UNIQUE(user_id)
);

-- User preferences
CREATE TABLE user_preferences (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    preferred_color VARCHAR(10) CHECK (preferred_color IN ('red', 'blue', 'green', 'yellow')),
    default_animation_speed DECIMAL(3,2) NOT NULL DEFAULT 1.00 CHECK (default_animation_speed BETWEEN 0.1 AND 3.0),
    default_sound_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    default_sound_volume DECIMAL(3,2) NOT NULL DEFAULT 0.75 CHECK (default_sound_volume BETWEEN 0.0 AND 1.0),
    auto_resume_games BOOLEAN NOT NULL DEFAULT TRUE,
    notifications_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    theme_preference VARCHAR(20) NOT NULL DEFAULT 'classic',
    language VARCHAR(2) NOT NULL DEFAULT 'en',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    CONSTRAINT user_preferences_user_id_fkey FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT user_preferences_unique_user UNIQUE(user_id)
);

-- Game participants (links users to games for multiplayer)
CREATE TABLE game_participants (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    game_id UUID NOT NULL,
    user_id UUID NOT NULL,
    player_id UUID NOT NULL,
    joined_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    CONSTRAINT game_participants_game_id_fkey FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE,
    CONSTRAINT game_participants_user_id_fkey FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT game_participants_player_id_fkey FOREIGN KEY (player_id) REFERENCES players(id) ON DELETE CASCADE,
    CONSTRAINT game_participants_unique_game_user UNIQUE(game_id, user_id),
    CONSTRAINT game_participants_unique_game_player UNIQUE(game_id, player_id)
);

-- Achievement definitions
CREATE TABLE achievements (
    id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    icon VARCHAR(10) NOT NULL,
    category VARCHAR(20) NOT NULL CHECK (category IN ('games', 'moves', 'time', 'special')),
    requirement_type VARCHAR(20) NOT NULL CHECK (requirement_type IN ('count', 'condition', 'streak')),
    requirement_target INTEGER NOT NULL,
    requirement_field VARCHAR(50),
    reward_points INTEGER NOT NULL DEFAULT 0,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- User achievements progress
CREATE TABLE user_achievements (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    achievement_id VARCHAR(50) NOT NULL,
    progress INTEGER NOT NULL DEFAULT 0,
    is_completed BOOLEAN NOT NULL DEFAULT FALSE,
    earned_at TIMESTAMP WITH TIME ZONE,
    notification_shown BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    CONSTRAINT user_achievements_user_id_fkey FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT user_achievements_achievement_id_fkey FOREIGN KEY (achievement_id) REFERENCES achievements(id),
    CONSTRAINT user_achievements_unique UNIQUE(user_id, achievement_id)
);

-- Schema migrations tracking table
CREATE TABLE IF NOT EXISTS schema_migrations (
    version VARCHAR(10) PRIMARY KEY,
    applied_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for performance
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_active ON users(is_active);
CREATE INDEX idx_users_last_login ON users(last_login_at);

CREATE INDEX idx_user_stats_user_id ON user_stats(user_id);
CREATE INDEX idx_user_stats_games_played ON user_stats(games_played);
CREATE INDEX idx_user_stats_games_won ON user_stats(games_won);

CREATE INDEX idx_user_preferences_user_id ON user_preferences(user_id);

CREATE INDEX idx_game_participants_game_id ON game_participants(game_id);
CREATE INDEX idx_game_participants_user_id ON game_participants(user_id);
CREATE INDEX idx_game_participants_joined_at ON game_participants(joined_at);

CREATE INDEX idx_achievements_category ON achievements(category);
CREATE INDEX idx_achievements_active ON achievements(is_active);

CREATE INDEX idx_user_achievements_user_id ON user_achievements(user_id);
CREATE INDEX idx_user_achievements_achievement_id ON user_achievements(achievement_id);
CREATE INDEX idx_user_achievements_completed ON user_achievements(is_completed);
CREATE INDEX idx_user_achievements_earned_at ON user_achievements(earned_at);

-- Add triggers for updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_user_stats_updated_at BEFORE UPDATE ON user_stats
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_user_preferences_updated_at BEFORE UPDATE ON user_preferences
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_user_achievements_updated_at BEFORE UPDATE ON user_achievements
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Create enhanced views
CREATE VIEW user_profiles AS
SELECT
    u.id,
    u.username,
    u.display_name,
    u.created_at,
    u.last_login_at,
    us.games_played,
    us.games_won,
    CASE
        WHEN us.games_played > 0 THEN ROUND((us.games_won::DECIMAL / us.games_played), 3)
        ELSE 0
    END as win_rate,
    us.total_moves,
    us.total_playtime_seconds,
    us.favorite_color,
    up.preferred_color,
    up.theme_preference,
    up.language
FROM users u
LEFT JOIN user_stats us ON u.id = us.user_id
LEFT JOIN user_preferences up ON u.id = up.user_id
WHERE u.is_active = TRUE;

CREATE VIEW user_leaderboard AS
SELECT
    u.username,
    u.display_name,
    us.games_played,
    us.games_won,
    CASE
        WHEN us.games_played > 0 THEN ROUND((us.games_won::DECIMAL / us.games_played), 3)
        ELSE 0
    END as win_rate,
    us.total_moves,
    us.total_playtime_seconds,
    RANK() OVER (ORDER BY us.games_won DESC, win_rate DESC) as wins_rank,
    RANK() OVER (ORDER BY win_rate DESC, us.games_played DESC) as win_rate_rank
FROM users u
INNER JOIN user_stats us ON u.id = us.user_id
WHERE u.is_active = TRUE AND us.games_played >= 5
ORDER BY us.games_won DESC, win_rate DESC;

CREATE VIEW achievement_progress AS
SELECT
    u.username,
    u.display_name,
    a.name as achievement_name,
    a.description,
    a.icon,
    a.category,
    ua.progress,
    a.requirement_target,
    ua.is_completed,
    ua.earned_at,
    CASE
        WHEN a.requirement_target > 0 THEN ROUND((ua.progress::DECIMAL / a.requirement_target) * 100, 1)
        ELSE 0
    END as progress_percentage
FROM users u
INNER JOIN user_achievements ua ON u.id = ua.user_id
INNER JOIN achievements a ON ua.achievement_id = a.id
WHERE u.is_active = TRUE
ORDER BY ua.is_completed DESC, progress_percentage DESC;

-- Create utility functions
CREATE OR REPLACE FUNCTION create_user_account(
    p_username VARCHAR(30),
    p_email VARCHAR(255),
    p_display_name VARCHAR(50),
    p_password_hash VARCHAR(255)
)
RETURNS UUID AS $$
DECLARE
    user_id UUID;
BEGIN
    -- Create user
    INSERT INTO users (username, email, display_name, password_hash)
    VALUES (p_username, p_email, p_display_name, p_password_hash)
    RETURNING id INTO user_id;

    -- Create default stats
    INSERT INTO user_stats (user_id) VALUES (user_id);

    -- Create default preferences
    INSERT INTO user_preferences (user_id) VALUES (user_id);

    -- Initialize achievements
    INSERT INTO user_achievements (user_id, achievement_id)
    SELECT user_id, a.id
    FROM achievements a
    WHERE a.is_active = TRUE;

    RETURN user_id;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION update_user_stats_after_game(
    p_user_id UUID,
    p_moves_made INTEGER,
    p_game_duration_seconds INTEGER,
    p_is_winner BOOLEAN,
    p_favorite_color VARCHAR(10) DEFAULT NULL
)
RETURNS VOID AS $$
BEGIN
    UPDATE user_stats
    SET
        games_played = games_played + 1,
        games_won = games_won + CASE WHEN p_is_winner THEN 1 ELSE 0 END,
        total_moves = total_moves + p_moves_made,
        total_playtime_seconds = total_playtime_seconds + p_game_duration_seconds,
        longest_game_seconds = GREATEST(longest_game_seconds, p_game_duration_seconds),
        favorite_color = COALESCE(p_favorite_color, favorite_color),
        updated_at = NOW()
    WHERE user_id = p_user_id;

    -- Update achievement progress
    PERFORM update_achievement_progress(p_user_id);
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION update_achievement_progress(p_user_id UUID)
RETURNS VOID AS $$
DECLARE
    stats_record RECORD;
    achievement_record RECORD;
    current_value INTEGER;
BEGIN
    -- Get user stats
    SELECT * INTO stats_record FROM user_stats WHERE user_id = p_user_id;

    -- Update each achievement
    FOR achievement_record IN
        SELECT a.*, ua.progress, ua.is_completed
        FROM achievements a
        INNER JOIN user_achievements ua ON a.id = ua.achievement_id
        WHERE ua.user_id = p_user_id AND ua.is_completed = FALSE AND a.is_active = TRUE
    LOOP
        -- Get current value based on requirement field
        current_value := CASE achievement_record.requirement_field
            WHEN 'games_played' THEN stats_record.games_played
            WHEN 'games_won' THEN stats_record.games_won
            WHEN 'total_moves' THEN stats_record.total_moves
            WHEN 'total_playtime_seconds' THEN stats_record.total_playtime_seconds
            ELSE 0
        END;

        -- Update progress
        UPDATE user_achievements
        SET
            progress = current_value,
            is_completed = (current_value >= achievement_record.requirement_target),
            earned_at = CASE
                WHEN current_value >= achievement_record.requirement_target THEN NOW()
                ELSE earned_at
            END,
            notification_shown = CASE
                WHEN current_value >= achievement_record.requirement_target AND achievement_record.is_completed = FALSE THEN FALSE
                ELSE notification_shown
            END,
            updated_at = NOW()
        WHERE user_id = p_user_id AND achievement_id = achievement_record.id;
    END LOOP;
END;
$$ LANGUAGE plpgsql;

-- Create cleanup function for old data
CREATE OR REPLACE FUNCTION cleanup_old_user_data(days_old INTEGER DEFAULT 365)
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER := 0;
BEGIN
    -- Clean up inactive users and their data
    DELETE FROM users
    WHERE is_active = FALSE
      AND last_login_at < NOW() - INTERVAL '1 day' * days_old;

    GET DIAGNOSTICS deleted_count = ROW_COUNT;

    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- Insert default achievements
INSERT INTO achievements (id, name, description, icon, category, requirement_type, requirement_target, requirement_field, reward_points) VALUES
('first_game', 'First Steps', 'Complete your first game', '🎯', 'games', 'count', 1, 'games_played', 100),
('first_win', 'Victory!', 'Win your first game', '🏆', 'games', 'count', 1, 'games_won', 200),
('marathon_player', 'Marathon Player', 'Play for more than an hour total', '⏰', 'time', 'count', 3600, 'total_playtime_seconds', 300),
('move_master', 'Move Master', 'Make 1000 moves', '🎲', 'moves', 'count', 1000, 'total_moves', 500),
('consistent_player', 'Consistent Player', 'Play 10 games', '🎯', 'games', 'count', 10, 'games_played', 250),
('champion', 'Champion', 'Win 5 games', '👑', 'games', 'count', 5, 'games_won', 400),
('expert_player', 'Expert Player', 'Play 25 games', '🏅', 'games', 'count', 25, 'games_played', 500),
('ludo_master', 'Ludo Master', 'Win 20 games', '🌟', 'games', 'count', 20, 'games_won', 800),
('move_veteran', 'Move Veteran', 'Make 5000 moves', '🎯', 'moves', 'count', 5000, 'total_moves', 1000),
('time_player', 'Dedicated Player', 'Play for more than 5 hours total', '🕰️', 'time', 'count', 18000, 'total_playtime_seconds', 600);

-- Record migration
INSERT INTO schema_migrations (version, applied_at)
VALUES ('002', NOW())
ON CONFLICT (version) DO NOTHING;

-- ==============================================================================
-- DOWN MIGRATION
-- ==============================================================================

/*
-- To rollback this migration, run the following:

DROP VIEW IF EXISTS achievement_progress;
DROP VIEW IF EXISTS user_leaderboard;
DROP VIEW IF EXISTS user_profiles;
DROP FUNCTION IF EXISTS cleanup_old_user_data(INTEGER);
DROP FUNCTION IF EXISTS update_achievement_progress(UUID);
DROP FUNCTION IF EXISTS update_user_stats_after_game(UUID, INTEGER, INTEGER, BOOLEAN, VARCHAR);
DROP FUNCTION IF EXISTS create_user_account(VARCHAR, VARCHAR, VARCHAR, VARCHAR);
DROP TABLE IF EXISTS user_achievements CASCADE;
DROP TABLE IF EXISTS achievements CASCADE;
DROP TABLE IF EXISTS game_participants CASCADE;
DROP TABLE IF EXISTS user_preferences CASCADE;
DROP TABLE IF EXISTS user_stats CASCADE;
DROP TABLE IF EXISTS users CASCADE;

DELETE FROM schema_migrations WHERE version = '002';
*/