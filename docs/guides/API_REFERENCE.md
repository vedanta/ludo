# API Reference

## Ludo Premium API v1.0
## Version: 1.0.0

Complete API reference for the Ludo Premium backend services.

---

## Overview

The Ludo Premium API provides RESTful endpoints for game management, player authentication, and real-time gameplay. The API is designed with performance, security, and developer experience in mind.

**Base URL**: `https://api.ludo-premium.com/api/v1`
**Protocol**: HTTPS only
**Format**: JSON
**Authentication**: JWT Bearer tokens

### Quick Start

```bash
# Health check
curl https://api.ludo-premium.com/health

# Create a game
curl -X POST https://api.ludo-premium.com/api/v1/games \
  -H "Content-Type: application/json" \
  -d '{"player_count": 2, "players": ["Alice", "Bob"]}'
```

---

## Authentication

### Overview
The API uses JWT (JSON Web Token) authentication with access and refresh token rotation for security.

### Headers
```http
Authorization: Bearer <access_token>
Content-Type: application/json
X-Request-ID: <unique-request-id>
```

### Token Structure
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

---

## Authentication Endpoints

### POST /auth/login
Authenticate a user and receive JWT tokens.

**Request Body:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "user": {
      "id": "uuid",
      "username": "string",
      "created_at": "2025-12-26T10:30:00Z"
    },
    "tokens": {
      "access_token": "string",
      "refresh_token": "string",
      "token_type": "bearer",
      "expires_in": 1800
    }
  }
}
```

**Error Responses:**
- `401` - Invalid credentials
- `429` - Too many login attempts

---

### POST /auth/refresh
Refresh an expired access token using a refresh token.

**Request Body:**
```json
{
  "refresh_token": "string"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "access_token": "string",
    "token_type": "bearer",
    "expires_in": 1800
  }
}
```

---

### POST /auth/logout
Revoke tokens and end session.

**Headers:**
```http
Authorization: Bearer <access_token>
```

**Response:**
```json
{
  "success": true,
  "message": "Successfully logged out"
}
```

---

## Game Management

### GET /games
Retrieve a list of games.

**Query Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `status` | string | Filter by game status | `all` |
| `player_id` | uuid | Filter games by player | - |
| `limit` | integer | Number of games to return | `20` |
| `offset` | integer | Pagination offset | `0` |
| `sort` | string | Sort order (`created_at`, `-created_at`) | `-created_at` |

**Example Request:**
```bash
curl -X GET "https://api.ludo-premium.com/api/v1/games?status=playing&limit=10" \
  -H "Authorization: Bearer <token>"
```

**Response:**
```json
{
  "success": true,
  "data": {
    "games": [
      {
        "id": "uuid",
        "status": "playing",
        "current_player": 0,
        "players": [
          {
            "id": "uuid",
            "name": "Alice",
            "color": "red",
            "position": 0,
            "score": 2
          },
          {
            "id": "uuid",
            "name": "Bob",
            "color": "blue",
            "position": 1,
            "score": 1
          }
        ],
        "created_at": "2025-12-26T10:30:00Z",
        "updated_at": "2025-12-26T10:35:00Z"
      }
    ],
    "pagination": {
      "total": 1,
      "limit": 10,
      "offset": 0,
      "has_next": false
    }
  }
}
```

---

### POST /games
Create a new game.

**Request Body:**
```json
{
  "player_count": 2,
  "players": ["Alice", "Bob"],
  "settings": {
    "enable_sound": true,
    "animation_speed": "normal",
    "difficulty": "normal"
  }
}
```

**Field Descriptions:**
- `player_count`: Number of players (2-4)
- `players`: Array of player names (optional, can be generated)
- `settings`: Game configuration options

**Response:**
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "status": "waiting",
    "current_player": 0,
    "players": [
      {
        "id": "uuid",
        "name": "Alice",
        "color": "red",
        "position": 0,
        "pieces": [
          {
            "id": "uuid",
            "position": -1,
            "state": "home"
          }
        ]
      }
    ],
    "board_state": {
      "dice_value": null,
      "last_roll": null,
      "consecutive_sixes": 0
    },
    "settings": {
      "enable_sound": true,
      "animation_speed": "normal",
      "difficulty": "normal"
    },
    "created_at": "2025-12-26T10:30:00Z"
  }
}
```

**Error Responses:**
- `400` - Invalid request data
- `429` - Rate limit exceeded

---

### GET /games/{game_id}
Retrieve a specific game by ID.

**Path Parameters:**
- `game_id`: UUID of the game

**Response:**
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "status": "playing",
    "current_player": 1,
    "players": [...],
    "board_state": {
      "dice_value": 4,
      "last_roll": "2025-12-26T10:34:00Z",
      "consecutive_sixes": 0,
      "valid_moves": [
        {
          "piece_id": "uuid",
          "from_position": 10,
          "to_position": 14,
          "move_type": "normal"
        }
      ]
    },
    "move_history": [
      {
        "id": "uuid",
        "player_id": "uuid",
        "piece_id": "uuid",
        "from_position": 6,
        "to_position": 10,
        "dice_value": 4,
        "move_type": "normal",
        "executed_at": "2025-12-26T10:33:00Z"
      }
    ],
    "created_at": "2025-12-26T10:30:00Z",
    "updated_at": "2025-12-26T10:34:00Z"
  }
}
```

**Error Responses:**
- `404` - Game not found
- `403` - Access denied

---

### PUT /games/{game_id}
Update game settings (only before game starts).

**Request Body:**
```json
{
  "settings": {
    "enable_sound": false,
    "animation_speed": "fast"
  }
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "settings": {
      "enable_sound": false,
      "animation_speed": "fast",
      "difficulty": "normal"
    },
    "updated_at": "2025-12-26T10:31:00Z"
  }
}
```

---

### DELETE /games/{game_id}
Delete a game (only creator or admin).

**Response:**
```json
{
  "success": true,
  "message": "Game deleted successfully"
}
```

---

## Gameplay

### POST /games/{game_id}/start
Start a game that's in 'waiting' status.

**Response:**
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "status": "playing",
    "current_player": 0,
    "message": "Game started! Alice's turn to roll."
  }
}
```

---

### POST /games/{game_id}/roll
Roll the dice for the current player.

**Headers:**
```http
Authorization: Bearer <access_token>
X-Player-ID: <player_uuid>
```

**Response:**
```json
{
  "success": true,
  "data": {
    "dice_value": 6,
    "rolled_at": "2025-12-26T10:35:00Z",
    "extra_turn": true,
    "valid_moves": [
      {
        "piece_id": "uuid",
        "from_position": -1,
        "to_position": 0,
        "move_type": "enter_board"
      },
      {
        "piece_id": "uuid",
        "from_position": 10,
        "to_position": 16,
        "move_type": "normal"
      }
    ],
    "game_state": {
      "current_player": 0,
      "consecutive_sixes": 1
    }
  }
}
```

**Error Responses:**
- `400` - Not your turn
- `409` - Dice already rolled
- `423` - Game not in playing state

---

### POST /games/{game_id}/move
Make a move with a piece.

**Request Body:**
```json
{
  "piece_id": "uuid",
  "to_position": 16
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "move": {
      "id": "uuid",
      "piece_id": "uuid",
      "from_position": 10,
      "to_position": 16,
      "move_type": "normal",
      "captures": [],
      "executed_at": "2025-12-26T10:35:30Z"
    },
    "game_state": {
      "current_player": 1,
      "next_action": "roll",
      "winner": null
    },
    "affected_pieces": [
      {
        "piece_id": "uuid",
        "new_position": 16,
        "new_state": "in_play"
      }
    ]
  }
}
```

**Move Types:**
- `enter_board`: Move piece from home to start position
- `normal`: Regular movement on board
- `capture`: Capture opponent piece
- `enter_finish`: Move piece to finish area
- `finish`: Complete piece journey

**Error Responses:**
- `400` - Invalid move
- `409` - Must roll dice first
- `422` - Piece cannot make that move

---

### POST /games/{game_id}/skip
Skip turn (when no valid moves available).

**Response:**
```json
{
  "success": true,
  "data": {
    "current_player": 1,
    "message": "Turn skipped. Bob's turn to roll."
  }
}
```

---

## Game State

### GET /games/{game_id}/state
Get current game state (real-time snapshot).

**Response:**
```json
{
  "success": true,
  "data": {
    "game_id": "uuid",
    "status": "playing",
    "current_player": 1,
    "turn_state": {
      "action_required": "roll",
      "time_limit": 60,
      "time_remaining": 45
    },
    "board_state": {
      "pieces": {
        "player_0": [
          {"id": "uuid", "position": 16, "state": "in_play"},
          {"id": "uuid", "position": -1, "state": "home"},
          {"id": "uuid", "position": -1, "state": "home"},
          {"id": "uuid", "position": -1, "state": "home"}
        ],
        "player_1": [...]
      },
      "dice": {
        "value": null,
        "rolled_at": null,
        "consecutive_sixes": 0
      }
    },
    "score": {
      "player_0": {"pieces_finished": 0, "pieces_in_play": 1},
      "player_1": {"pieces_finished": 0, "pieces_in_play": 0}
    }
  }
}
```

---

### GET /games/{game_id}/moves
Get move history for a game.

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `player_id` | uuid | Filter by player |
| `limit` | integer | Number of moves |
| `since` | timestamp | Moves since timestamp |

**Response:**
```json
{
  "success": true,
  "data": {
    "moves": [
      {
        "id": "uuid",
        "player_id": "uuid",
        "player_name": "Alice",
        "piece_id": "uuid",
        "from_position": 10,
        "to_position": 16,
        "dice_value": 6,
        "move_type": "normal",
        "captures": [],
        "executed_at": "2025-12-26T10:35:30Z",
        "duration_ms": 1250
      }
    ],
    "pagination": {
      "total": 15,
      "limit": 50,
      "has_next": false
    }
  }
}
```

---

## Player Management

### GET /games/{game_id}/players
Get all players in a game.

**Response:**
```json
{
  "success": true,
  "data": {
    "players": [
      {
        "id": "uuid",
        "name": "Alice",
        "color": "red",
        "position": 0,
        "is_current": true,
        "statistics": {
          "pieces_home": 3,
          "pieces_in_play": 1,
          "pieces_finished": 0,
          "moves_made": 8,
          "captures_made": 2,
          "sixes_rolled": 3
        },
        "joined_at": "2025-12-26T10:30:00Z"
      }
    ]
  }
}
```

---

### PUT /games/{game_id}/players/{player_id}
Update player information.

**Request Body:**
```json
{
  "name": "Alice Smith"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "name": "Alice Smith",
    "updated_at": "2025-12-26T10:36:00Z"
  }
}
```

---

## Real-time Features

### WebSocket Connection
For real-time game updates, connect to the WebSocket endpoint.

**URL:** `wss://api.ludo-premium.com/ws/games/{game_id}`

**Authentication:**
```javascript
const ws = new WebSocket(`wss://api.ludo-premium.com/ws/games/${gameId}?token=${accessToken}`)
```

**Message Types:**

**Game State Update:**
```json
{
  "type": "game_state_update",
  "data": {
    "game_id": "uuid",
    "current_player": 1,
    "board_state": {...},
    "updated_at": "2025-12-26T10:37:00Z"
  }
}
```

**Player Action:**
```json
{
  "type": "player_action",
  "data": {
    "action": "dice_rolled",
    "player_id": "uuid",
    "player_name": "Bob",
    "value": 4,
    "timestamp": "2025-12-26T10:37:15Z"
  }
}
```

**Move Made:**
```json
{
  "type": "move_made",
  "data": {
    "move": {...},
    "game_state": {...},
    "affected_pieces": [...]
  }
}
```

**Game Ended:**
```json
{
  "type": "game_ended",
  "data": {
    "winner": {
      "id": "uuid",
      "name": "Alice",
      "color": "red"
    },
    "final_scores": [...],
    "duration": "00:15:30"
  }
}
```

---

## Error Handling

### Error Response Format
All errors follow a consistent format:

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input data",
    "details": {
      "field": "player_count",
      "reason": "Must be between 2 and 4"
    },
    "timestamp": "2025-12-26T10:30:00Z",
    "request_id": "req_abc123"
  }
}
```

### HTTP Status Codes

| Code | Meaning | Description |
|------|---------|-------------|
| `200` | OK | Request successful |
| `201` | Created | Resource created successfully |
| `400` | Bad Request | Invalid request data |
| `401` | Unauthorized | Authentication required |
| `403` | Forbidden | Access denied |
| `404` | Not Found | Resource not found |
| `409` | Conflict | Request conflicts with current state |
| `422` | Unprocessable Entity | Valid request, but cannot process |
| `423` | Locked | Resource temporarily locked |
| `429` | Too Many Requests | Rate limit exceeded |
| `500` | Internal Server Error | Server error |
| `503` | Service Unavailable | Service temporarily unavailable |

### Common Error Codes

| Code | Description | Resolution |
|------|-------------|-----------|
| `INVALID_TOKEN` | JWT token invalid or expired | Refresh token or re-authenticate |
| `GAME_NOT_FOUND` | Game ID doesn't exist | Verify game ID |
| `NOT_YOUR_TURN` | Player trying to act out of turn | Wait for turn |
| `INVALID_MOVE` | Move violates game rules | Check valid moves |
| `GAME_FULL` | Cannot join, game at capacity | Create new game |
| `RATE_LIMIT_EXCEEDED` | Too many requests | Wait before retrying |

---

## Rate Limiting

### Limits
- **Authentication**: 5 requests per minute per IP
- **Game Actions**: 60 requests per minute per user
- **API Queries**: 100 requests per minute per user

### Headers
```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 87
X-RateLimit-Reset: 1672077600
X-RateLimit-Retry-After: 13
```

---

## Webhooks

### Game Events
Configure webhooks to receive game event notifications.

**Endpoint Configuration:**
```json
{
  "url": "https://your-app.com/webhooks/ludo",
  "events": ["game.started", "game.ended", "move.made"],
  "secret": "webhook_secret_key"
}
```

**Event Payload:**
```json
{
  "event": "game.ended",
  "data": {
    "game_id": "uuid",
    "winner": {...},
    "players": [...],
    "duration": "00:15:30"
  },
  "timestamp": "2025-12-26T10:45:00Z",
  "signature": "sha256=..."
}
```

---

## SDK Examples

### JavaScript/TypeScript
```typescript
import { LudoAPI } from '@ludo-premium/api-client'

const api = new LudoAPI({
  apiUrl: 'https://api.ludo-premium.com',
  apiKey: 'your-api-key'
})

// Create game
const game = await api.games.create({
  player_count: 2,
  players: ['Alice', 'Bob']
})

// Roll dice
const rollResult = await api.games.roll(game.id)

// Make move
const move = await api.games.move(game.id, {
  piece_id: 'piece-uuid',
  to_position: 16
})
```

### Python
```python
from ludo_api import LudoClient

client = LudoClient(
    api_url='https://api.ludo-premium.com',
    api_key='your-api-key'
)

# Create game
game = client.games.create(
    player_count=2,
    players=['Alice', 'Bob']
)

# Roll dice
roll_result = client.games.roll(game['id'])

# Make move
move = client.games.move(game['id'], {
    'piece_id': 'piece-uuid',
    'to_position': 16
})
```

---

## Testing

### Test Environment
**Base URL**: `https://api-staging.ludo-premium.com`

### Test Data
Use these test game IDs for development:
- `test-game-waiting`: Game in waiting state
- `test-game-playing`: Game in progress
- `test-game-finished`: Completed game

### Postman Collection
Import our Postman collection for easy API testing:
```
https://api.ludo-premium.com/postman/collection.json
```

---

## Changelog

### v1.0.0 (2025-12-26)
- Initial API release
- Game management endpoints
- Real-time WebSocket support
- JWT authentication
- Rate limiting and security features

---

## Support

### API Status
Monitor API health: https://status.ludo-premium.com

### Documentation
- Interactive API docs: https://api.ludo-premium.com/docs
- OpenAPI spec: https://api.ludo-premium.com/openapi.json

### Contact
- Technical support: api-support@ludo-premium.com
- Documentation issues: docs@ludo-premium.com
- General inquiries: hello@ludo-premium.com

---

**Built with FastAPI and designed for premium gaming experiences.**