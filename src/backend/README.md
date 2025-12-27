# Ludo Game Backend

Premium digital Ludo game backend with elegant design focus. Built with FastAPI for high performance and type safety.

## Features

- **RESTful API** - Complete game management with OpenAPI documentation
- **Real-time Ready** - WebSocket foundation for future multiplayer
- **Type-Safe** - Full TypeScript-style validation with Pydantic
- **Performance Optimized** - Caching, rate limiting, and monitoring
- **Premium Quality** - Production-ready with comprehensive testing

## Architecture

### Core Components

- **FastAPI Application** - High-performance async web framework
- **Game Engine** - Complete Ludo rules implementation
- **Authentication** - JWT-based auth with refresh tokens
- **Caching Layer** - Redis/in-memory for game state optimization
- **Middleware Stack** - Auth, rate limiting, performance monitoring

### API Structure

```
/api/v1/
├── games/          # Game management
├── auth/           # Authentication
├── users/          # User management
└── ws/             # WebSocket endpoints
```

## Quick Start

### Prerequisites

- Python 3.11+
- Redis (optional, falls back to in-memory)
- PostgreSQL (optional, uses browser storage for now)

### Installation

1. **Clone and setup**
```bash
cd src/backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
```

2. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your settings
```

3. **Run development server**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

4. **Access API documentation**
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## API Endpoints

### Game Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/games/` | Create new game |
| GET | `/api/v1/games/` | List games |
| GET | `/api/v1/games/{id}` | Get game details |
| PUT | `/api/v1/games/{id}` | Update game settings |
| DELETE | `/api/v1/games/{id}` | Delete game |
| POST | `/api/v1/games/{id}/start` | Start game |
| POST | `/api/v1/games/{id}/moves` | Execute move |
| GET | `/api/v1/games/{id}/state` | Get game state |

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register user |
| POST | `/api/v1/auth/login` | User login |
| POST | `/api/v1/auth/refresh` | Refresh tokens |
| POST | `/api/v1/auth/logout` | User logout |

## Game Flow

### 1. Create Game
```bash
curl -X POST "http://localhost:8000/api/v1/games/" \
  -H "Content-Type: application/json" \
  -d '{
    "players": [
      {"name": "Alice", "color": "red"},
      {"name": "Bob", "color": "blue"}
    ],
    "settings": {
      "animation_speed": "normal",
      "sound_enabled": true
    }
  }'
```

### 2. Start Game
```bash
curl -X POST "http://localhost:8000/api/v1/games/{game_id}/start"
```

### 3. Execute Moves
```bash
curl -X POST "http://localhost:8000/api/v1/games/{game_id}/moves" \
  -H "Content-Type: application/json" \
  -d '{
    "player_index": 0,
    "piece_id": "piece-uuid",
    "dice_value": 6
  }'
```

## Testing

### Run Tests
```bash
# All tests
pytest

# Specific test files
pytest tests/backend/test_api_games.py
pytest tests/backend/test_game_engine.py

# With coverage
pytest --cov=src/backend --cov-report=html

# Performance tests
pytest -m performance
```

### Test Categories

- **Unit Tests** - Individual component testing
- **Integration Tests** - API endpoint testing
- **Performance Tests** - Load and speed testing
- **WebSocket Tests** - Real-time communication

## Configuration

### Environment Variables

Key configuration options:

```env
# Development
ENVIRONMENT=development
DEBUG=true
PORT=8000

# Database (optional)
DATABASE_URL=postgresql+asyncpg://user:pass@localhost/db

# Cache (optional)
REDIS_URL=redis://localhost:6379/0

# Authentication
JWT_SECRET_KEY=your-secret-key

# Rate Limiting
RATE_LIMIT_ENABLED=true
RATE_LIMIT_REQUESTS=100
```

### Performance Tuning

- **Caching**: Game state cached for 1 hour
- **Rate Limiting**: Configurable per endpoint
- **Connection Pooling**: Database connections optimized
- **Middleware**: Request/response monitoring

## Deployment

### Docker

```bash
# Build image
docker build -t ludo-backend .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL=your-db-url \
  -e REDIS_URL=your-redis-url \
  ludo-backend
```

### Production Configuration

1. **Set environment to production**
```env
ENVIRONMENT=production
DEBUG=false
JWT_SECRET_KEY=secure-production-key
```

2. **Configure external services**
```env
DATABASE_URL=postgresql://prod-db
REDIS_URL=redis://prod-cache
SENTRY_DSN=your-sentry-dsn
```

3. **Enable monitoring**
```env
PERFORMANCE_MONITORING=true
LOG_LEVEL=INFO
```

## Development

### Code Style

```bash
# Format code
black .
ruff --fix .

# Type checking
mypy .
```

### Adding Features

1. **API Endpoints**: Add routes in `api/routes/`
2. **Business Logic**: Implement in `services/`
3. **Data Models**: Define in `schemas/` and `models/`
4. **Tests**: Add comprehensive test coverage

### Architecture Guidelines

- **Separation of Concerns**: API, business logic, and data layers
- **Type Safety**: Full Pydantic validation
- **Error Handling**: Structured exception hierarchy
- **Performance**: Async/await throughout
- **Testing**: >90% code coverage target

## Monitoring

### Health Checks

- `/health` - Basic health status
- `/ready` - Readiness for traffic

### Metrics

- Request/response times
- Error rates
- Active game count
- Cache hit rates

### Logging

Structured JSON logging with:
- Request tracing
- Performance metrics
- Security events
- Error tracking

## Future Enhancements

### Phase 1 (Current)
- ✅ Core game engine
- ✅ RESTful API
- ✅ Local multiplayer support
- ✅ Comprehensive testing

### Phase 2 (Planned)
- 🔄 WebSocket real-time multiplayer
- 🔄 User registration and profiles
- 🔄 Game statistics and leaderboards
- 🔄 PostgreSQL integration

### Phase 3 (Future)
- 📋 AI opponents
- 📋 Tournament system
- 📋 Social features
- 📋 Mobile push notifications

## Support

- **Documentation**: `/api/docs` for interactive API docs
- **Health Check**: `/health` for service status
- **Logs**: Structured JSON logging for debugging
- **Testing**: Comprehensive test suite for validation