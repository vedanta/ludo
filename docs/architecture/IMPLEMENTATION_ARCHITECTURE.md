# Implementation Architecture Document

## Project: Ludo Premium Digital Board Game
## Version: 1.0.0

---

## 1. Technology Stack

### 1.1 Overview

| Layer | Technology | Version | Purpose |
|-------|------------|---------|---------|
| **Frontend** | React | 18.2.0 | UI Framework with concurrent features |
| **Build Tool** | Vite | 5.0.8 | Lightning-fast development and builds |
| **Language** | TypeScript | 5.2.2 | Type-safe development |
| **Styling** | Tailwind CSS | 3.3.6 | Utility-first styling system |
| **Animation** | Framer Motion | 10.16.16 | Performance-optimized animations |
| **State** | Zustand | 4.4.7 | Lightweight state management |
| **Data Fetching** | TanStack Query | 5.8.4 | Server state management |
| **Audio** | Tone.js | 14.8.49 | Web Audio API abstraction |
| **Backend** | FastAPI | 0.104+ | Modern Python web framework |
| **Database** | PostgreSQL | 15 | Relational database |
| **Cache** | Redis | 7.x | High-performance caching |
| **ORM** | SQLAlchemy | 2.x | Python SQL toolkit |

### 1.2 Development Tools

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **Vite** | Build tool | ESM-first, HMR, optimized builds |
| **ESLint** | Code linting | React, TypeScript rules |
| **Prettier** | Code formatting | Consistent code style |
| **Vitest** | Unit testing | Fast test runner |
| **Testing Library** | Component testing | React-specific utilities |
| **Playwright** | E2E testing | Cross-browser automation |
| **Docker** | Containerization | Multi-stage builds |
| **Docker Compose** | Local development | Service orchestration |

## 2. Project Structure

```
ludo/
├── src/
│   ├── database/
│   │   ├── schema/              # PostgreSQL schema definitions
│   │   │   ├── schema.sql       # Main database schema
│   │   │   ├── indexes.sql      # Performance indexes
│   │   │   └── constraints.sql  # Foreign keys and constraints
│   │   ├── models/              # TypeScript data models
│   │   │   ├── base.ts          # Base model interfaces
│   │   │   ├── game.ts          # Game state models
│   │   │   ├── user.ts          # User and player models
│   │   │   └── storage.ts       # Storage abstractions
│   │   ├── migrations/          # Database migration scripts
│   │   │   ├── 001_initial.sql  # Initial schema
│   │   │   └── 002_indexes.sql  # Performance improvements
│   │   └── seeds/               # Development data
│   │       └── sample_games.sql # Test game data
│   │
│   ├── backend/
│   │   ├── api/                 # API route definitions
│   │   │   ├── routes/          # Route handlers
│   │   │   │   ├── games.py     # Game CRUD operations
│   │   │   │   ├── auth.py      # Authentication endpoints
│   │   │   │   └── health.py    # Health check endpoints
│   │   │   └── __init__.py      # Router configuration
│   │   ├── services/            # Business logic layer
│   │   │   ├── game_engine.py   # Core game logic
│   │   │   ├── auth.py          # Authentication service
│   │   │   ├── cache.py         # Caching service
│   │   │   └── storage.py       # Data persistence
│   │   ├── schemas/             # Pydantic models
│   │   │   ├── game.py          # Game data validation
│   │   │   ├── user.py          # User data validation
│   │   │   └── response.py      # API response models
│   │   ├── middleware/          # Request/response processing
│   │   │   ├── auth.py          # JWT authentication
│   │   │   ├── rate_limit.py    # Rate limiting
│   │   │   └── performance.py   # Metrics collection
│   │   ├── utils/               # Utility functions
│   │   │   ├── logger.py        # Structured logging
│   │   │   ├── cache.py         # Cache utilities
│   │   │   └── security.py      # Security helpers
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration management
│   │   └── requirements.txt     # Python dependencies
│   │
│   └── frontend/
│       ├── public/              # Static assets
│       │   ├── manifest.json    # PWA manifest
│       │   ├── sw.js           # Service worker
│       │   └── icons/          # App icons (various sizes)
│       ├── src/
│       │   ├── components/      # React components
│       │   │   ├── ui/          # Base UI components
│       │   │   │   ├── Button.tsx
│       │   │   │   ├── Card.tsx
│       │   │   │   ├── Modal.tsx
│       │   │   │   └── Input.tsx
│       │   │   ├── layout/      # Layout components
│       │   │   │   ├── Layout.tsx
│       │   │   │   ├── Header.tsx
│       │   │   │   └── Footer.tsx
│       │   │   ├── game/        # Game-specific components
│       │   │   │   ├── GameBoard.tsx
│       │   │   │   ├── GameEngine.tsx
│       │   │   │   ├── PlayerPanel.tsx
│       │   │   │   ├── Dice.tsx
│       │   │   │   └── Piece.tsx
│       │   │   └── pwa/         # PWA components
│       │   │       ├── InstallPrompt.tsx
│       │   │       └── UpdateNotification.tsx
│       │   ├── hooks/           # Custom React hooks
│       │   │   ├── useGame.ts   # Game state management
│       │   │   ├── useAudio.ts  # Audio management
│       │   │   ├── usePWA.ts    # PWA features
│       │   │   └── useStorage.ts # Storage operations
│       │   ├── lib/             # Utility libraries
│       │   │   ├── api.ts       # API client configuration
│       │   │   ├── storage.ts   # Browser storage wrapper
│       │   │   ├── audio.ts     # Audio system
│       │   │   ├── game-logic.ts # Client-side game logic
│       │   │   └── utils.ts     # Helper functions
│       │   ├── stores/          # Zustand stores
│       │   │   ├── gameStore.ts # Game state store
│       │   │   ├── uiStore.ts   # UI state store
│       │   │   └── authStore.ts # Authentication store
│       │   ├── types/           # TypeScript definitions
│       │   │   ├── game.ts      # Game type definitions
│       │   │   ├── api.ts       # API type definitions
│       │   │   └── global.ts    # Global type definitions
│       │   ├── pages/           # Page components
│       │   │   ├── HomePage.tsx
│       │   │   ├── GamePage.tsx
│       │   │   └── SettingsPage.tsx
│       │   ├── styles/          # Global styles
│       │   │   ├── globals.css  # Global CSS
│       │   │   └── components.css # Component styles
│       │   ├── App.tsx          # Root application
│       │   └── main.tsx         # Application entry point
│       ├── package.json         # Frontend dependencies
│       ├── vite.config.ts       # Vite configuration
│       ├── tailwind.config.js   # Tailwind configuration
│       ├── tsconfig.json        # TypeScript configuration
│       └── .env.example         # Environment variables template
│
├── tests/
│   ├── backend/                 # Backend test suites
│   │   ├── unit/               # Unit tests
│   │   │   ├── test_game_engine.py
│   │   │   ├── test_auth.py
│   │   │   └── test_api.py
│   │   ├── integration/        # Integration tests
│   │   │   ├── test_game_flow.py
│   │   │   └── test_api_integration.py
│   │   └── fixtures/           # Test data and fixtures
│   ├── frontend/               # Frontend test suites
│   │   ├── unit/               # Component unit tests
│   │   │   ├── GameBoard.test.tsx
│   │   │   ├── PlayerPanel.test.tsx
│   │   │   └── gameStore.test.ts
│   │   ├── integration/        # Integration tests
│   │   │   └── GameFlow.test.tsx
│   │   └── setup.ts            # Test configuration
│   └── e2e/                    # End-to-end tests
│       ├── game-flow.spec.ts   # Complete game scenarios
│       ├── pwa.spec.ts         # PWA functionality
│       └── accessibility.spec.ts # A11y compliance
│
├── docs/                       # Documentation
├── docker-compose.yml          # Development environment
├── docker-compose.prod.yml     # Production environment
├── Dockerfile.frontend         # Frontend container
├── Dockerfile.backend          # Backend container
└── README.md                   # Project overview
```

## 3. Backend Implementation

### 3.1 API Design

**REST Conventions**:
- RESTful resource-oriented URLs (`/api/v1/games/{id}`)
- HTTP methods for CRUD operations (GET, POST, PUT, DELETE)
- Consistent JSON response format with metadata
- Error responses with RFC 7807 problem details

**API Versioning**:
- URL-based versioning (`/api/v1/`)
- Backward compatibility maintenance
- Deprecation notices in response headers
- Migration guides for version changes

**Error Handling**:
```python
# Standardized error response format
{
  "error": "VALIDATION_ERROR",
  "message": "Invalid move: piece cannot move to occupied square",
  "details": {
    "field": "piece_position",
    "code": "INVALID_MOVE",
    "suggestion": "Select a piece with valid moves available"
  },
  "timestamp": "2025-12-26T10:30:00Z",
  "request_id": "req_abc123"
}
```

### 3.2 Service Layer Architecture

**Game Engine Service**:
```python
class GameEngineService:
    """Core game logic and rule enforcement"""

    async def create_game(self, settings: GameSettings) -> Game
    async def join_game(self, game_id: UUID, player: Player) -> Game
    async def make_move(self, game_id: UUID, move: Move) -> MoveResult
    async def validate_move(self, game: Game, move: Move) -> bool
    async def check_win_condition(self, game: Game) -> Optional[UUID]
```

**Authentication Service**:
```python
class AuthService:
    """JWT-based authentication with refresh tokens"""

    async def authenticate_user(self, credentials: UserCredentials) -> AuthResult
    async def refresh_token(self, refresh_token: str) -> AuthResult
    async def revoke_token(self, token: str) -> bool
    async def validate_token(self, token: str) -> TokenPayload
```

**Cache Service**:
```python
class CacheService:
    """Redis-based caching for performance"""

    async def get_game_state(self, game_id: UUID) -> Optional[Game]
    async def set_game_state(self, game: Game, ttl: int = 3600) -> bool
    async def invalidate_game(self, game_id: UUID) -> bool
    async def get_leaderboard(self, limit: int = 10) -> List[PlayerScore]
```

### 3.3 Database Access Patterns

**Repository Pattern**:
```python
class GameRepository:
    """Data access layer for games"""

    async def create(self, game: Game) -> Game
    async def get_by_id(self, game_id: UUID) -> Optional[Game]
    async def update(self, game: Game) -> Game
    async def delete(self, game_id: UUID) -> bool
    async def find_active_games(self, player_id: UUID) -> List[Game]
```

**ORM Models**:
```python
class Game(Base):
    __tablename__ = "games"

    id = Column(UUID, primary_key=True, default=uuid4)
    status = Column(Enum(GameStatus), nullable=False)
    current_player = Column(Integer, nullable=False)
    board_state = Column(JSON, nullable=False)
    settings = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    players = relationship("Player", back_populates="game", cascade="all, delete")
    moves = relationship("Move", back_populates="game", cascade="all, delete")
```

### 3.4 Authentication Implementation

**JWT Strategy**:
```python
class JWTAuth:
    """JWT token management"""

    def create_access_token(self, payload: dict, expires_delta: timedelta = None) -> str
    def create_refresh_token(self, user_id: UUID) -> str
    def decode_token(self, token: str) -> dict
    def is_token_valid(self, token: str) -> bool
    def get_token_payload(self, token: str) -> Optional[dict]
```

**Middleware Integration**:
```python
class AuthenticationMiddleware:
    """FastAPI middleware for JWT validation"""

    async def __call__(self, request: Request, call_next):
        # Extract and validate JWT token
        # Set user context for downstream handlers
        # Handle authentication errors gracefully
```

## 4. Frontend Implementation

### 4.1 Component Architecture

**Component Hierarchy**:
```
App
├── Layout
│   ├── Header
│   └── Navigation
├── Router
│   ├── HomePage
│   ├── GamePage
│   │   ├── GameBoard
│   │   │   ├── BoardSVG
│   │   │   ├── GamePieces
│   │   │   └── PlayerAreas
│   │   ├── PlayerPanel
│   │   ├── GameControls
│   │   └── GameMenu
│   └── SettingsPage
└── Modals
    ├── TutorialModal
    ├── GameSetupModal
    └── InstallPrompt
```

**Design Patterns**:
- **Compound Components**: Complex UI components with multiple parts
- **Render Props**: Flexible component composition
- **Custom Hooks**: Reusable stateful logic
- **Context Providers**: Global state distribution

### 4.2 State Management

**Zustand Store Structure**:
```typescript
interface GameStore {
  // Game state
  game: Game | null
  isLoading: boolean
  error: string | null

  // UI state
  selectedPiece: PieceId | null
  showGameMenu: boolean
  showSettings: boolean

  // Actions
  createGame: (settings: GameSettings) => Promise<void>
  makeMove: (move: Move) => Promise<void>
  rollDice: () => Promise<number>
  toggleGameMenu: () => void

  // Persistence
  saveCurrentGame: () => Promise<void>
  loadSavedGame: () => Promise<boolean>
}
```

**State Persistence**:
```typescript
// Persistent store with automatic saving
const useGameStore = create<GameStore>()(
  persist(
    (set, get) => ({
      // Store implementation
    }),
    {
      name: 'ludo-game-state',
      storage: createJSONStorage(() => localStorage),
      partialize: (state) => ({
        game: state.game,
        settings: state.settings
      }),
    }
  )
)
```

### 4.3 API Integration

**TanStack Query Setup**:
```typescript
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000, // 5 minutes
      retry: 3,
      refetchOnWindowFocus: false,
    },
  },
})

// Game queries
export const useGame = (gameId: string) => {
  return useQuery({
    queryKey: ['games', gameId],
    queryFn: () => apiClient.getGame(gameId),
    enabled: !!gameId,
  })
}

export const useCreateGame = () => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: apiClient.createGame,
    onSuccess: (game) => {
      queryClient.setQueryData(['games', game.id], game)
      queryClient.invalidateQueries({ queryKey: ['games'] })
    },
  })
}
```

**API Client Configuration**:
```typescript
class ApiClient {
  private baseURL: string
  private httpClient: AxiosInstance

  constructor() {
    this.baseURL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
    this.httpClient = axios.create({
      baseURL: `${this.baseURL}/api/v1`,
      timeout: 10000,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    this.setupInterceptors()
  }

  private setupInterceptors() {
    // Request interceptor for auth tokens
    this.httpClient.interceptors.request.use((config) => {
      const token = getAuthToken()
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    })

    // Response interceptor for error handling
    this.httpClient.interceptors.response.use(
      (response) => response,
      (error) => this.handleResponseError(error)
    )
  }
}
```

### 4.4 Animation System

**Framer Motion Configuration**:
```typescript
// Piece movement animation
const pieceVariants = {
  idle: { scale: 1, rotate: 0 },
  selected: { scale: 1.1, rotate: 5 },
  moving: {
    scale: 1.05,
    transition: { duration: 0.8, ease: "easeInOut" }
  },
  captured: {
    scale: 0,
    rotate: 360,
    transition: { duration: 0.5 }
  }
}

// Board transition animations
const pageVariants = {
  initial: { opacity: 0, scale: 0.95 },
  animate: {
    opacity: 1,
    scale: 1,
    transition: { duration: 0.3, ease: "easeOut" }
  },
  exit: {
    opacity: 0,
    scale: 1.05,
    transition: { duration: 0.2 }
  }
}
```

### 4.5 PWA Implementation

**Service Worker Strategy**:
```typescript
// Cache-first strategy for game assets
const CACHE_NAME = 'ludo-v1.0.0'
const STATIC_ASSETS = [
  '/',
  '/manifest.json',
  '/icons/icon-192.png',
  '/sounds/dice-roll.mp3'
]

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(STATIC_ASSETS))
  )
})

self.addEventListener('fetch', (event) => {
  event.respondWith(
    caches.match(event.request)
      .then(response => response || fetch(event.request))
  )
})
```

**Install Prompt Component**:
```typescript
export const useInstallPrompt = () => {
  const [deferredPrompt, setDeferredPrompt] = useState<BeforeInstallPromptEvent | null>(null)
  const [showInstallPrompt, setShowInstallPrompt] = useState(false)

  useEffect(() => {
    const handleBeforeInstallPrompt = (e: BeforeInstallPromptEvent) => {
      e.preventDefault()
      setDeferredPrompt(e)
      setShowInstallPrompt(true)
    }

    window.addEventListener('beforeinstallprompt', handleBeforeInstallPrompt)
    return () => window.removeEventListener('beforeinstallprompt', handleBeforeInstallPrompt)
  }, [])

  const installApp = async () => {
    if (deferredPrompt) {
      deferredPrompt.prompt()
      const { outcome } = await deferredPrompt.userChoice
      setDeferredPrompt(null)
      setShowInstallPrompt(false)
    }
  }

  return { showInstallPrompt, installApp }
}
```

## 5. Database Implementation

### 5.1 Schema Design

**Core Tables**:
```sql
-- Games table with comprehensive state tracking
CREATE TABLE games (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    status game_status NOT NULL DEFAULT 'waiting',
    current_player INTEGER NOT NULL DEFAULT 0,
    board_state JSONB NOT NULL,
    game_settings JSONB NOT NULL,
    winner UUID REFERENCES players(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Players with color and position tracking
CREATE TABLE players (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    game_id UUID NOT NULL REFERENCES games(id) ON DELETE CASCADE,
    name VARCHAR(50) NOT NULL,
    color player_color NOT NULL,
    position INTEGER NOT NULL,
    is_ai BOOLEAN DEFAULT FALSE,
    score INTEGER DEFAULT 0,
    pieces_home INTEGER DEFAULT 4,
    pieces_finished INTEGER DEFAULT 0
);

-- Game pieces with position and state
CREATE TABLE pieces (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    player_id UUID NOT NULL REFERENCES players(id) ON DELETE CASCADE,
    position INTEGER NOT NULL DEFAULT -1, -- -1 = home, 0-51 = board, 52+ = finished
    state piece_state DEFAULT 'home',
    last_moved_at TIMESTAMP WITH TIME ZONE,
    move_count INTEGER DEFAULT 0
);

-- Move history for replay and analytics
CREATE TABLE moves (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    game_id UUID NOT NULL REFERENCES games(id) ON DELETE CASCADE,
    player_id UUID NOT NULL REFERENCES players(id) ON DELETE CASCADE,
    piece_id UUID NOT NULL REFERENCES pieces(id) ON DELETE CASCADE,
    from_position INTEGER NOT NULL,
    to_position INTEGER NOT NULL,
    dice_value INTEGER NOT NULL,
    move_type move_type NOT NULL,
    executed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    duration_ms INTEGER, -- Time taken to make move
    metadata JSONB -- Additional move context
);
```

**Indexes for Performance**:
```sql
-- Query optimization indexes
CREATE INDEX idx_games_status ON games(status);
CREATE INDEX idx_games_created_at ON games(created_at DESC);
CREATE INDEX idx_players_game_id ON players(game_id);
CREATE INDEX idx_pieces_player_id ON pieces(player_id);
CREATE INDEX idx_pieces_position ON pieces(position);
CREATE INDEX idx_moves_game_id_executed_at ON moves(game_id, executed_at DESC);
CREATE INDEX idx_moves_player_id ON moves(player_id);

-- Composite indexes for common queries
CREATE INDEX idx_games_status_updated_at ON games(status, updated_at DESC);
CREATE INDEX idx_pieces_player_state ON pieces(player_id, state);
```

### 5.2 Migration Strategy

**Version Management**:
```sql
-- Migration tracking table
CREATE TABLE schema_migrations (
    version VARCHAR(50) PRIMARY KEY,
    applied_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    description TEXT
);

-- Migration script template
-- Migration: 001_initial_schema.sql
-- Description: Initial database schema for Ludo game
BEGIN;

-- Schema creation here...

INSERT INTO schema_migrations (version, description)
VALUES ('001', 'Initial database schema for Ludo game');

COMMIT;
```

## 6. Testing Strategy

### 6.1 Frontend Testing

**Unit Tests with Vitest**:
```typescript
// Component testing with Testing Library
import { render, screen, fireEvent } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { GameBoard } from '@/components/game/GameBoard'

describe('GameBoard', () => {
  it('renders board with correct dimensions', () => {
    const mockGame = createMockGame()
    render(<GameBoard game={mockGame} />)

    const board = screen.getByRole('main', { name: /game board/i })
    expect(board).toBeInTheDocument()
    expect(board).toHaveClass('board-container')
  })

  it('highlights valid moves when piece is selected', async () => {
    const mockGame = createMockGame()
    const onMove = vi.fn()

    render(<GameBoard game={mockGame} onMove={onMove} />)

    const piece = screen.getByRole('button', { name: /red piece 1/i })
    fireEvent.click(piece)

    const validSquares = screen.getAllByRole('button', { name: /valid move/i })
    expect(validSquares).toHaveLength(2) // Based on dice roll
  })
})
```

**Store Testing**:
```typescript
// Zustand store testing
import { renderHook, act } from '@testing-library/react'
import { useGameStore } from '@/stores/gameStore'

describe('GameStore', () => {
  it('creates new game with correct initial state', async () => {
    const { result } = renderHook(() => useGameStore())

    await act(async () => {
      await result.current.createGame({
        playerCount: 2,
        players: ['Alice', 'Bob']
      })
    })

    expect(result.current.game).toBeDefined()
    expect(result.current.game?.players).toHaveLength(2)
    expect(result.current.game?.status).toBe('playing')
  })
})
```

### 6.2 Backend Testing

**API Testing with pytest**:
```python
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

class TestGameAPI:
    def test_create_game(self):
        """Test game creation endpoint"""
        response = client.post("/api/v1/games", json={
            "player_count": 2,
            "players": ["Alice", "Bob"]
        })

        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "waiting"
        assert len(data["players"]) == 2

    def test_make_move_valid(self):
        """Test valid move execution"""
        # Setup game
        game_response = client.post("/api/v1/games", json={
            "player_count": 2,
            "players": ["Alice", "Bob"]
        })
        game_id = game_response.json()["id"]

        # Make move
        move_response = client.post(f"/api/v1/games/{game_id}/moves", json={
            "piece_id": "piece-1",
            "to_position": 6,
            "dice_value": 6
        })

        assert move_response.status_code == 200
        assert move_response.json()["success"] is True
```

**Service Layer Testing**:
```python
import pytest
from unittest.mock import AsyncMock
from services.game_engine import GameEngineService
from models.game import Game, Player, Move

class TestGameEngine:
    @pytest.fixture
    def game_service(self):
        return GameEngineService()

    @pytest.fixture
    def mock_game(self):
        return Game(
            id=uuid4(),
            status="playing",
            players=[
                Player(name="Alice", color="red"),
                Player(name="Bob", color="blue")
            ]
        )

    async def test_validate_move_valid(self, game_service, mock_game):
        """Test move validation for valid moves"""
        move = Move(piece_id="piece-1", to_position=6, dice_value=6)

        result = await game_service.validate_move(mock_game, move)

        assert result is True

    async def test_validate_move_invalid_out_of_bounds(self, game_service, mock_game):
        """Test move validation for out of bounds moves"""
        move = Move(piece_id="piece-1", to_position=60, dice_value=6)

        result = await game_service.validate_move(mock_game, move)

        assert result is False
```

### 6.3 Integration Testing

**End-to-End Testing with Playwright**:
```typescript
import { test, expect } from '@playwright/test'

test.describe('Complete Game Flow', () => {
  test('players can complete a full game', async ({ page }) => {
    // Navigate to app
    await page.goto('/')

    // Start new game
    await page.click('button:text("New Game")')
    await page.fill('input[name="player1"]', 'Alice')
    await page.fill('input[name="player2"]', 'Bob')
    await page.click('button:text("Start Game")')

    // Verify game started
    await expect(page.locator('.game-board')).toBeVisible()
    await expect(page.locator('.current-player')).toContainText('Alice')

    // Make moves until game completion
    while (await page.locator('.game-winner').isVisible() === false) {
      await page.click('.dice-button')
      await page.waitForSelector('.piece-moveable', { timeout: 2000 }).catch(() => {})

      const moveablePieces = await page.locator('.piece-moveable').count()
      if (moveablePieces > 0) {
        await page.click('.piece-moveable:first-child')
      }
    }

    // Verify game completion
    await expect(page.locator('.game-winner')).toBeVisible()
    await expect(page.locator('button:text("Play Again")')).toBeVisible()
  })

  test('game state persists across page reloads', async ({ page }) => {
    // Start game and make some moves
    await page.goto('/')
    await page.click('button:text("New Game")')
    await page.click('button:text("Start Game")')

    await page.click('.dice-button')
    const moveCount = await page.locator('.move-history .move').count()

    // Reload page
    await page.reload()

    // Verify game state restored
    await expect(page.locator('.game-board')).toBeVisible()
    await expect(page.locator('.move-history .move')).toHaveCount(moveCount)
  })
})
```

## 7. Configuration Management

### 7.1 Environment Variables

**Frontend Configuration**:
```typescript
// Environment configuration with validation
interface Config {
  apiUrl: string
  enableSound: boolean
  enableAnalytics: boolean
  buildVersion: string
}

const config: Config = {
  apiUrl: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  enableSound: import.meta.env.VITE_ENABLE_SOUND === 'true',
  enableAnalytics: import.meta.env.VITE_ENABLE_ANALYTICS === 'true',
  buildVersion: import.meta.env.VITE_BUILD_VERSION || 'development',
}

// Environment validation
function validateConfig(config: Config): void {
  if (!config.apiUrl) {
    throw new Error('API_URL is required')
  }

  try {
    new URL(config.apiUrl)
  } catch {
    throw new Error('API_URL must be a valid URL')
  }
}

validateConfig(config)
export { config }
```

**Backend Configuration**:
```python
from pydantic import BaseSettings, validator
from typing import List

class Settings(BaseSettings):
    # Application
    environment: str = "development"
    debug: bool = False
    secret_key: str

    # Database
    database_url: str
    redis_url: str = "redis://localhost:6379/0"

    # API
    cors_origins: List[str] = ["http://localhost:3000"]
    api_prefix: str = "/api/v1"

    # Authentication
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 30

    # Rate limiting
    rate_limit_requests: int = 100
    rate_limit_period: int = 60

    class Config:
        env_file = ".env"
        case_sensitive = False

    @validator('cors_origins', pre=True)
    def validate_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(',')]
        return v

settings = Settings()
```

### 7.2 Feature Flags

**Frontend Feature Flags**:
```typescript
interface FeatureFlags {
  enableTutorial: boolean
  enableSoundEffects: boolean
  enableGameAnalytics: boolean
  enableOfflineMode: boolean
  enablePWAFeatures: boolean
}

const featureFlags: FeatureFlags = {
  enableTutorial: true,
  enableSoundEffects: config.enableSound,
  enableGameAnalytics: config.enableAnalytics && config.environment === 'production',
  enableOfflineMode: true,
  enablePWAFeatures: 'serviceWorker' in navigator,
}

export const useFeatureFlag = (flag: keyof FeatureFlags): boolean => {
  return featureFlags[flag]
}
```

### 7.3 Build Configuration

**Vite Configuration**:
```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  build: {
    target: 'es2020',
    minify: 'terser',
    sourcemap: true,
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom'],
          ui: ['framer-motion', 'lucide-react'],
          game: ['tone', 'zustand'],
        },
      },
    },
  },
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
  preview: {
    port: 3000,
  },
})
```

**Docker Configuration**:
```dockerfile
# Multi-stage build for frontend
FROM node:20-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build

FROM nginx:alpine as production
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

## 8. Build & Deployment

### 8.1 Build Process

**Frontend Build Pipeline**:
```bash
# Development build
npm run dev          # Start development server with HMR

# Production build
npm run type-check   # TypeScript compilation check
npm run lint         # ESLint code quality check
npm run test         # Run unit tests
npm run build        # Vite production build
npm run preview      # Preview production build locally
```

**Backend Build Pipeline**:
```bash
# Development
pip install -r requirements-dev.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Production
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 8.2 Docker Configuration

**Development Environment**:
```yaml
# docker-compose.yml
version: '3.8'

services:
  frontend:
    build:
      context: ./src/frontend
      dockerfile: Dockerfile.dev
    ports:
      - "3000:3000"
    volumes:
      - ./src/frontend:/app
      - /app/node_modules
    environment:
      - VITE_API_URL=http://localhost:8000

  backend:
    build: ./src/backend
    ports:
      - "8000:8000"
    volumes:
      - ./src/backend:/app
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/ludo
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis

  db:
    image: postgres:15-alpine
    environment:
      - POSTGRES_DB=ludo
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

**Production Configuration**:
```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  frontend:
    build:
      context: ./src/frontend
      dockerfile: Dockerfile.prod
    ports:
      - "80:80"
    environment:
      - VITE_API_URL=https://api.ludo-premium.com

  backend:
    build: ./src/backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - JWT_SECRET_KEY=${JWT_SECRET_KEY}
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/ssl/certs
    depends_on:
      - frontend
      - backend
```

### 8.3 CI/CD Pipeline

**GitHub Actions Workflow**:
```yaml
name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'npm'
          cache-dependency-path: src/frontend/package-lock.json

      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install frontend dependencies
        working-directory: src/frontend
        run: npm ci

      - name: Install backend dependencies
        working-directory: src/backend
        run: pip install -r requirements.txt

      - name: Run frontend tests
        working-directory: src/frontend
        run: npm run test:coverage

      - name: Run backend tests
        working-directory: src/backend
        run: pytest --cov=. --cov-report=xml

      - name: Upload coverage
        uses: codecov/codecov-action@v3

  deploy-staging:
    needs: test
    if: github.ref == 'refs/heads/develop'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Deploy to Vercel (staging)
        uses: amondnet/vercel-action@v25
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.VERCEL_ORG_ID }}
          vercel-project-id: ${{ secrets.VERCEL_PROJECT_ID }}
          working-directory: src/frontend

  deploy-production:
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Deploy to Vercel (production)
        uses: amondnet/vercel-action@v25
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.VERCEL_ORG_ID }}
          vercel-project-id: ${{ secrets.VERCEL_PROJECT_ID }}
          vercel-args: '--prod'
          working-directory: src/frontend
```

This implementation architecture provides a solid foundation for the Ludo Premium application with modern best practices, comprehensive testing strategies, and production-ready deployment configurations.