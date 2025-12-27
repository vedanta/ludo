# Ludo Game Database Layer

A comprehensive, type-safe database layer for the Ludo game supporting both browser storage (MVP) and future PostgreSQL integration.

## Overview

This database layer is designed to support the Ludo game's data needs across multiple phases:

- **Phase 1 (MVP)**: Browser storage for local multiplayer
- **Phase 2**: PostgreSQL integration for online multiplayer
- **Phase 3**: Advanced features with user management and statistics

## Architecture

### Storage Strategy

```
Browser Storage (MVP)     →     PostgreSQL (Future)
├── localStorage                ├── Production Database
├── sessionStorage             ├── Connection Pooling
└── In-memory cache            └── Migration System
```

### Data Models

```
Game State
├── Game (core game data)
├── Players (2-4 players per game)
├── Pieces (4 pieces per player)
├── Moves (game history)
├── Settings (game configuration)
└── Statistics (user stats)
```

## Directory Structure

```
src/database/
├── schema/
│   └── schema.sql              # PostgreSQL schema definition
├── models/
│   ├── base.ts                # Base types and utilities
│   ├── game.ts                # Game-related models
│   ├── user.ts                # User and statistics models
│   ├── storage.ts             # Browser storage implementation
│   └── index.ts               # Centralized exports
├── migrations/
│   ├── 001_initial_schema.sql # Initial database schema
│   └── 002_user_system.sql    # User system and statistics
├── seeds/
│   └── seed_data.sql          # Sample data for development
└── README.md                  # This file
```

## Core Models

### Game Models

```typescript
interface Game {
  id: UUID;
  status: 'waiting' | 'playing' | 'finished';
  player_count: number;
  current_player_index: number;
  winner_id?: UUID;
  dice_value?: number;
  consecutive_sixes: number;
  created_at: Timestamp;
  finished_at?: Timestamp;
}

interface Player {
  id: UUID;
  game_id: UUID;
  player_index: number;
  name: string;
  color: 'red' | 'blue' | 'green' | 'yellow';
  is_winner: boolean;
  pieces_home: number;
  pieces_finished: number;
}

interface Piece {
  id: UUID;
  player_id: UUID;
  piece_index: number;
  position: number; // -1=home, 0-51=board, 52-57=finish
  is_home: boolean;
  is_safe: boolean;
  is_finished: boolean;
}
```

### Storage Models

```typescript
interface StorageManager {
  // Game state operations
  saveCurrentGame(gameState: CompleteGameState): Promise<void>;
  loadCurrentGame(): Promise<CompleteGameState | null>;
  clearCurrentGame(): Promise<void>;

  // Game history
  addToHistory(gameState: CompleteGameState): Promise<void>;
  getGameHistory(limit?: number): Promise<GameHistoryEntry[]>;

  // Saved games
  saveGame(name: string, gameState: CompleteGameState): Promise<UUID>;
  loadSavedGame(gameId: UUID): Promise<CompleteGameState | null>;

  // User data
  saveUserPreferences(preferences: UserPreferences): Promise<void>;
  saveUserStats(stats: UserStats): Promise<void>;
}
```

## Usage Examples

### Basic Game Operations

```typescript
import { Factory, StorageManager, GameStatus } from './database/models';

// Create a new game
const gameData = Factory.createGame(4, ['Alice', 'Bob', 'Charlie', 'Diana']);

// Create storage manager
const storage = Factory.createStorage(true); // persistent=true

// Save game state
const gameState = {
  game: gameData,
  players: [...], // created players
  pieces: [...],  // created pieces
  settings: Factory.createGameSettings(gameData.id),
  recent_moves: [],
  move_count: 0
};

await storage.saveCurrentGame(gameState);

// Load game state
const loadedState = await storage.loadCurrentGame();
if (loadedState) {
  console.log(`Loaded game: ${loadedState.game.id}`);
}
```

### Game State Validation

```typescript
import { Validators, ValidationResult } from './database/models';

// Validate game data
const result: ValidationResult = Validators.game(gameData);
if (!result.isValid) {
  console.error('Validation errors:', result.errors);
}

// Validate player data
const playerResult = Validators.player(playerData);
if (playerResult.warnings?.length) {
  console.warn('Validation warnings:', playerResult.warnings);
}
```

### Working with Game State

```typescript
import { Utils, Constants } from './database/models';

// Check if game is complete
const isComplete = Utils.game.isComplete(game, players);

// Get next player
const nextPlayer = Utils.game.getNextPlayer(currentIndex, playerCount);

// Calculate game duration
const duration = Utils.game.calculateDuration(game);

// Position utilities
const positionInfo = Utils.position.getInfo(piecePosition);
if (positionInfo.isHome) {
  console.log('Piece is at home');
}
```

### User Statistics

```typescript
import { Factory, Utils } from './database/models';

// Create user stats
const stats = Factory.createUserStats();

// Update after game
const updatedStats = Utils.user.updateStatsAfterGame(stats, {
  duration_seconds: 1200,
  moves_made: 45,
  is_winner: true,
  favorite_color: 'red'
});

// Get user level
const level = Utils.user.getLevel(updatedStats);
console.log(`Level ${level.level} (${level.progress * 100}% to next)`);
```

## Browser Storage Implementation

### Storage Keys

```typescript
enum StorageKey {
  CURRENT_GAME = 'ludo_current_game',
  GAME_HISTORY = 'ludo_game_history',
  USER_PREFERENCES = 'ludo_user_preferences',
  USER_STATS = 'ludo_user_stats',
  SAVED_GAMES = 'ludo_saved_games'
}
```

### Data Persistence

```typescript
// Auto-save current game
const storage = new BrowserStorageManager();

// Game state persists across browser sessions
await storage.saveCurrentGame(gameState);

// Resume game on page reload
const savedGame = await storage.loadCurrentGame();
if (savedGame) {
  // Resume from where user left off
  resumeGame(savedGame);
}

// Clean up old data
await storage.cleanup(30); // Remove data older than 30 days
```

## PostgreSQL Schema (Future)

### Database Tables

- **games** - Core game sessions
- **players** - Player data per game
- **pieces** - Individual piece positions
- **moves** - Complete move history
- **users** - User accounts (Phase 2)
- **user_stats** - Player statistics
- **achievements** - Achievement system

### Key Features

- **ACID Compliance** - Full transaction support
- **Foreign Key Constraints** - Data integrity
- **Indexes** - Optimized query performance
- **Triggers** - Automatic timestamp updates
- **Views** - Simplified data access
- **Functions** - Game logic helpers

## Migration Path

### Phase 1 → Phase 2 Migration

```sql
-- Export browser data
SELECT export_browser_data();

-- Import to PostgreSQL
CALL import_browser_data(browser_data);

-- Verify migration
SELECT verify_data_integrity();
```

### Migration Steps

1. **Data Export** - Export browser storage to JSON
2. **Schema Setup** - Create PostgreSQL tables
3. **Data Import** - Import and validate data
4. **User Migration** - Create user accounts
5. **Verification** - Ensure data integrity

## Performance Considerations

### Browser Storage Limits

- **localStorage**: ~5-10MB per domain
- **sessionStorage**: ~5MB per tab
- **Compression**: JSON compression for large states
- **Cleanup**: Automatic cleanup of old data

### Optimization Strategies

- **Lazy Loading** - Load game data on demand
- **Incremental Saves** - Save only changed data
- **Background Cleanup** - Remove old games automatically
- **Compression** - Minimize storage footprint

## Testing

### Test Coverage

```bash
# Run all database tests
npm test tests/database/

# Run specific test suites
npm test tests/database/test_models.py     # Model tests
npm test tests/database/test_storage.py    # Storage tests

# Run with coverage
npm test tests/database/ --coverage
```

### Test Categories

- **Unit Tests** - Model validation, utilities
- **Integration Tests** - Storage operations
- **Performance Tests** - Large data sets
- **Browser Tests** - Cross-browser compatibility

## Data Validation

### Validation Rules

```typescript
// Game validation
- status: required, enum
- player_count: 2-4 players
- current_player_index: 0 <= index < player_count
- dice_value: 1-6 (if set)

// Player validation
- name: required, max 50 chars
- color: unique within game
- pieces_home + pieces_finished <= 4

// Piece validation
- position: -1 to 57
- consistency: home/board/finish flags match position
- safety: safe squares correctly identified
```

### Error Handling

```typescript
try {
  const result = Validators.game(gameData);
  if (!result.isValid) {
    throw new ValidationError(result.errors.join(', '));
  }
} catch (error) {
  if (error instanceof ValidationError) {
    // Handle validation error
  } else if (error instanceof DatabaseError) {
    // Handle database error
  }
}
```

## Security Considerations

### Data Protection

- **No Sensitive Data** - No passwords or PII in browser storage
- **Input Validation** - All data validated before storage
- **XSS Prevention** - Sanitized data output
- **CSRF Protection** - Future API endpoints

### Privacy

- **Local Storage** - Data stays on user's device
- **No Tracking** - No external data collection
- **User Control** - Users can clear their data
- **Minimal Data** - Only essential game data stored

## Future Enhancements

### Phase 2 Features

- **User Accounts** - Registration and authentication
- **Online Multiplayer** - Real-time game sessions
- **Leaderboards** - Global player rankings
- **Achievements** - Unlock system

### Phase 3 Features

- **Tournament System** - Organized competitions
- **Social Features** - Friends and messaging
- **Advanced Statistics** - Detailed analytics
- **Game Replays** - Save and replay games

## Contributing

### Adding New Models

1. Define TypeScript interfaces in appropriate model file
2. Add validation functions using consistent patterns
3. Create factory functions for default values
4. Add utility functions for common operations
5. Write comprehensive tests

### Modifying Storage

1. Update storage version number
2. Add migration logic for data compatibility
3. Test with existing data
4. Update documentation

### Database Schema Changes

1. Create new migration file
2. Test migration on sample data
3. Update TypeScript models
4. Add rollback instructions

## Troubleshooting

### Common Issues

**Storage Quota Exceeded**
```typescript
// Check available space
const usage = getStorageUsage();
if (usage.used / usage.available > 0.9) {
  await storage.cleanup(7); // Cleanup week-old data
}
```

**Data Corruption**
```typescript
// Validate before loading
const result = validateStorageData(rawData);
if (!result.isValid) {
  console.error('Corrupted data:', result.errors);
  await storage.clearCurrentGame();
}
```

**Performance Issues**
```typescript
// Use pagination for large datasets
const recentGames = await storage.getGameHistory(10);

// Cleanup regularly
setInterval(async () => {
  await storage.cleanup(30);
}, 24 * 60 * 60 * 1000); // Daily cleanup
```

## API Reference

See individual model files for complete API documentation:

- **[Base Models](./models/base.ts)** - Core types and utilities
- **[Game Models](./models/game.ts)** - Game state management
- **[User Models](./models/user.ts)** - User data and statistics
- **[Storage Models](./models/storage.ts)** - Storage operations
- **[Index](./models/index.ts)** - Complete API exports