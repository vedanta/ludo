# Developer Guide

## Ludo Premium Digital Board Game
## Version: 1.0.0

Complete guide for developers working on Ludo Premium, covering setup, architecture, development workflows, and contribution guidelines.

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [Development Environment](#development-environment)
3. [Architecture Overview](#architecture-overview)
4. [Code Structure](#code-structure)
5. [Development Workflow](#development-workflow)
6. [Testing](#testing)
7. [Performance](#performance)
8. [Contributing](#contributing)
9. [Troubleshooting](#troubleshooting)

---

## Quick Start

### Prerequisites

**Required Software:**
```bash
# Core requirements
node --version    # >= 20.0.0
npm --version     # >= 10.0.0
python --version  # >= 3.11
git --version     # >= 2.30

# Docker (recommended)
docker --version         # >= 24.0.0
docker-compose --version # >= 2.0.0
```

**Development Tools:**
```bash
# Optional but recommended
code --version    # VS Code
gh --version      # GitHub CLI
```

### 5-Minute Setup

```bash
# 1. Clone repository
git clone https://github.com/yourorg/ludo-premium.git
cd ludo-premium

# 2. Setup environment variables
cp .env.example .env
# Edit .env with your preferences

# 3. Start development environment
docker-compose up

# 4. Open in browser
open http://localhost:3000
```

**That's it!** 🎉 You should see Ludo Premium running locally.

### Manual Setup (Alternative)

If you prefer not to use Docker:

```bash
# Frontend setup
cd src/frontend
npm install
npm run dev

# Backend setup (new terminal)
cd src/backend
pip install -r requirements.txt
uvicorn main:app --reload

# Database (optional - uses browser storage by default)
# See Database Setup section for PostgreSQL
```

---

## Development Environment

### Environment Variables

Create `.env` file in the project root:

```bash
# Database (optional for development)
DATABASE_URL=postgresql://postgres:password@localhost:5432/ludo_dev
REDIS_URL=redis://localhost:6379/0

# Backend configuration
JWT_SECRET_KEY=your-super-secret-development-key-here
SECRET_KEY=django-style-secret-key-for-development
ENVIRONMENT=development
DEBUG=true
PORT=8000

# Frontend configuration
VITE_API_URL=http://localhost:8000
VITE_ENABLE_SOUND=true
VITE_ENABLE_ANALYTICS=false

# Development features
VITE_SHOW_DEBUG_INFO=true
VITE_ENABLE_DEVTOOLS=true
```

### Docker Development Setup

**docker-compose.yml** provides a complete development environment:

```yaml
services:
  frontend:
    ports: ["3000:3000"]
    # Hot reload enabled
    # TypeScript compilation
    # ESLint and Prettier

  backend:
    ports: ["8000:8000"]
    # Auto-reload with uvicorn
    # Python debugging enabled
    # Database migrations

  db:
    ports: ["5432:5432"]
    # PostgreSQL 15
    # Development data

  redis:
    ports: ["6379:6379"]
    # Redis 7
    # Caching and sessions
```

**Development Commands:**
```bash
# Start all services
docker-compose up

# Start specific service
docker-compose up frontend

# View logs
docker-compose logs -f backend

# Execute commands in container
docker-compose exec backend python manage.py shell
docker-compose exec frontend npm test

# Rebuild containers
docker-compose build --no-cache
```

### IDE Configuration

**VS Code Settings:**
```json
{
  "typescript.preferences.importModuleSpecifier": "relative",
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.fixAll.eslint": true
  },
  "python.defaultInterpreterPath": "./src/backend/venv/bin/python",
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": false,
  "python.linting.flake8Enabled": true,
  "python.formatting.provider": "black"
}
```

**Recommended Extensions:**
- ES7+ React/Redux/React-Native snippets
- TypeScript Importer
- Auto Rename Tag
- Bracket Pair Colorizer
- Python
- Python Docstring Generator
- GitLens
- Thunder Client (API testing)
- Docker

---

## Architecture Overview

### Technology Stack

**Frontend:**
- **React 18**: Component framework with concurrent features
- **TypeScript**: Type-safe development
- **Vite**: Lightning-fast build tool and dev server
- **Tailwind CSS**: Utility-first styling
- **Framer Motion**: Production-ready animations
- **Zustand**: Lightweight state management
- **TanStack Query**: Server state management

**Backend:**
- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: Python SQL toolkit and ORM
- **Pydantic**: Data validation using Python type annotations
- **PostgreSQL**: Relational database (optional for development)
- **Redis**: Caching and session storage
- **JWT**: Stateless authentication

**Development Tools:**
- **Vitest**: Fast unit test runner
- **Playwright**: End-to-end testing
- **ESLint/Prettier**: Code quality and formatting
- **Black/Ruff**: Python code formatting and linting
- **Docker**: Containerization and development environment

### Core Principles

**Performance First:**
- Sub-2 second load times
- 60fps animations on all devices
- Optimized bundle sizes with code splitting
- Efficient state management and updates

**Accessibility by Design:**
- WCAG 2.1 AA compliance
- Keyboard navigation support
- Screen reader compatibility
- High contrast and reduced motion options

**Developer Experience:**
- TypeScript everywhere for type safety
- Hot reload for instant feedback
- Comprehensive testing
- Clear error messages and debugging tools

---

## Code Structure

### Project Organization

```
ludo/
├── src/
│   ├── frontend/           # React application
│   │   ├── src/
│   │   │   ├── components/ # React components
│   │   │   │   ├── ui/     # Base UI components
│   │   │   │   ├── game/   # Game-specific components
│   │   │   │   └── layout/ # Layout components
│   │   │   ├── hooks/      # Custom React hooks
│   │   │   ├── lib/        # Utility libraries
│   │   │   ├── stores/     # Zustand state stores
│   │   │   ├── types/      # TypeScript definitions
│   │   │   └── pages/      # Page components
│   │   ├── public/         # Static assets
│   │   └── tests/          # Frontend tests
│   │
│   ├── backend/            # FastAPI application
│   │   ├── api/            # API routes
│   │   ├── services/       # Business logic
│   │   ├── models/         # Database models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── utils/          # Utility functions
│   │   └── tests/          # Backend tests
│   │
│   └── database/           # Database schema and models
│       ├── schema/         # SQL schema definitions
│       ├── models/         # Shared TypeScript models
│       └── migrations/     # Database migrations
│
├── docs/                   # Documentation
├── scripts/                # Development and deployment scripts
└── tests/                  # End-to-end tests
```

### Naming Conventions

**Files and Directories:**
```
kebab-case/        # Directories and regular files
PascalCase.tsx     # React components
camelCase.ts       # TypeScript files
snake_case.py      # Python files
UPPERCASE.md       # Documentation
```

**Code:**
```typescript
// React components
const GameBoard: React.FC = () => {...}

// Functions and variables
const calculateValidMoves = (piece: Piece) => {...}
const isGameFinished = false

// Constants
const MAX_PLAYERS = 4
const BOARD_SIZE = 52

// Types
interface GameState {
  currentPlayer: number
  diceValue: number
}
```

**Python:**
```python
# Classes
class GameEngineService:
    pass

# Functions and variables
def calculate_valid_moves(piece: Piece) -> List[Position]:
    pass

is_game_finished = False

# Constants
MAX_PLAYERS = 4
BOARD_SIZE = 52
```

### Component Structure

**React Component Template:**
```typescript
// components/game/PlayerPanel.tsx
import React from 'react'
import { motion } from 'framer-motion'
import { Player } from '@/types/game'
import { Button } from '@/components/ui/Button'
import { useGameStore } from '@/stores/gameStore'

interface PlayerPanelProps {
  player: Player
  isCurrentPlayer: boolean
  onAction?: () => void
}

export const PlayerPanel: React.FC<PlayerPanelProps> = ({
  player,
  isCurrentPlayer,
  onAction
}) => {
  const { makeMove } = useGameStore()

  const handleMove = () => {
    // Component logic here
    onAction?.()
  }

  return (
    <motion.div
      className="player-panel"
      animate={{ scale: isCurrentPlayer ? 1.05 : 1 }}
      data-testid="player-panel"
    >
      <h3 className="text-lg font-semibold">{player.name}</h3>
      <div className="player-stats">
        {/* Player statistics */}
      </div>
      {isCurrentPlayer && (
        <Button onClick={handleMove} variant="primary">
          Roll Dice
        </Button>
      )}
    </motion.div>
  )
}

// Default export for lazy loading
export default PlayerPanel
```

### Backend Service Structure

**Service Pattern:**
```python
# services/game_engine.py
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from ..models.game import Game, Player, Move
from ..schemas.game import GameCreate, MoveCreate
from ..utils.game_logic import calculate_valid_moves

class GameEngineService:
    """Core game logic and rule enforcement service."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_game(self, game_data: GameCreate) -> Game:
        """Create a new game with initial setup."""
        # Validate input
        if not 2 <= game_data.player_count <= 4:
            raise ValueError("Game must have 2-4 players")

        # Create game instance
        game = Game(
            status="waiting",
            player_count=game_data.player_count,
            settings=game_data.settings.dict()
        )

        # Add players
        for i, player_name in enumerate(game_data.players):
            player = Player(
                name=player_name,
                color=self._get_player_color(i),
                position=i,
                game=game
            )
            game.players.append(player)

        # Save to database
        self.db.add(game)
        await self.db.commit()
        await self.db.refresh(game)

        return game

    async def make_move(self, game_id: str, move: MoveCreate) -> Move:
        """Execute a player move with validation."""
        # Load game state
        game = await self._get_game(game_id)

        # Validate move
        if not await self._is_valid_move(game, move):
            raise ValueError("Invalid move")

        # Execute move
        move_result = await self._execute_move(game, move)

        # Update game state
        await self._update_game_state(game, move_result)

        return move_result

    def _get_player_color(self, position: int) -> str:
        """Get player color by position."""
        colors = ["red", "blue", "green", "yellow"]
        return colors[position]

    # Private helper methods...
```

---

## Development Workflow

### Git Workflow

**Branch Strategy:**
```bash
main           # Production-ready code
├── develop    # Integration branch
├── feature/   # Feature development
├── bugfix/    # Bug fixes
└── hotfix/    # Emergency production fixes
```

**Branch Naming:**
```bash
feature/game-board-animations
feature/user-authentication
bugfix/dice-roll-validation
hotfix/critical-security-patch
```

**Commit Messages:**
Follow [Conventional Commits](https://www.conventionalcommits.org/):
```bash
feat: add dice roll animation with sound effects
fix: resolve piece movement validation bug
docs: update deployment guide with Docker instructions
test: add unit tests for game engine service
refactor: optimize board rendering performance
```

### Feature Development

**1. Start New Feature:**
```bash
# Create and switch to feature branch
git checkout -b feature/player-statistics
git push -u origin feature/player-statistics

# Set up development environment
docker-compose up
```

**2. Development Process:**
```bash
# Make changes
# Frontend: src/frontend/src/components/
# Backend: src/backend/services/

# Run tests continuously
npm run test:watch    # Frontend
pytest --watch        # Backend

# Check code quality
npm run lint          # Frontend linting
npm run type-check    # TypeScript checking
black .              # Python formatting
ruff check .         # Python linting
```

**3. Testing Your Changes:**
```bash
# Unit tests
npm test                    # Frontend
pytest                     # Backend

# Integration tests
npm run test:integration

# End-to-end tests
npm run test:e2e

# Manual testing
# 1. Create new game
# 2. Play through complete game
# 3. Test edge cases
# 4. Test on different devices
```

**4. Code Review Checklist:**
- [ ] Tests pass locally
- [ ] Code follows style guidelines
- [ ] TypeScript types are correct
- [ ] Accessibility features work
- [ ] Performance is not degraded
- [ ] Documentation is updated
- [ ] No console errors or warnings

**5. Submit Pull Request:**
```bash
# Push changes
git add .
git commit -m "feat: add player statistics dashboard"
git push

# Create PR via GitHub or CLI
gh pr create --title "feat: add player statistics dashboard" \
             --body "Implements comprehensive player statistics tracking including games played, win rate, and average game duration."
```

### Code Quality Standards

**TypeScript Configuration:**
```json
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitAny": true,
    "strictNullChecks": true,
    "exactOptionalPropertyTypes": true
  },
  "include": ["src/**/*"],
  "exclude": ["node_modules", "dist"]
}
```

**ESLint Configuration:**
```json
{
  "extends": [
    "@typescript-eslint/recommended",
    "react-hooks",
    "prettier"
  ],
  "rules": {
    "@typescript-eslint/no-unused-vars": "error",
    "@typescript-eslint/no-explicit-any": "error",
    "react-hooks/rules-of-hooks": "error",
    "react-hooks/exhaustive-deps": "warn"
  }
}
```

**Python Code Standards:**
```python
# Use type hints everywhere
def calculate_winner(players: List[Player]) -> Optional[Player]:
    """Calculate game winner based on finished pieces."""
    for player in players:
        if player.pieces_finished == 4:
            return player
    return None

# Use dataclasses for structured data
from dataclasses import dataclass

@dataclass
class MoveResult:
    success: bool
    new_position: int
    captures: List[str]
    extra_turn: bool
```

---

## Testing

### Frontend Testing

**Unit Tests with Vitest:**
```typescript
// tests/components/PlayerPanel.test.tsx
import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { PlayerPanel } from '@/components/game/PlayerPanel'
import { createMockPlayer } from '@/tests/mocks'

describe('PlayerPanel', () => {
  it('displays player information correctly', () => {
    const player = createMockPlayer({ name: 'Alice', color: 'red' })

    render(<PlayerPanel player={player} isCurrentPlayer={false} />)

    expect(screen.getByText('Alice')).toBeInTheDocument()
    expect(screen.getByTestId('player-panel')).toHaveClass('text-red-500')
  })

  it('shows roll button for current player', () => {
    const player = createMockPlayer()
    const onAction = vi.fn()

    render(
      <PlayerPanel
        player={player}
        isCurrentPlayer={true}
        onAction={onAction}
      />
    )

    const rollButton = screen.getByRole('button', { name: /roll dice/i })
    expect(rollButton).toBeVisible()

    fireEvent.click(rollButton)
    expect(onAction).toHaveBeenCalled()
  })

  it('highlights current player with animation', () => {
    const player = createMockPlayer()

    const { rerender } = render(
      <PlayerPanel player={player} isCurrentPlayer={false} />
    )

    expect(screen.getByTestId('player-panel')).not.toHaveClass('scale-105')

    rerender(<PlayerPanel player={player} isCurrentPlayer={true} />)

    expect(screen.getByTestId('player-panel')).toHaveClass('scale-105')
  })
})
```

**Store Testing:**
```typescript
// tests/stores/gameStore.test.ts
import { describe, it, expect, beforeEach } from 'vitest'
import { renderHook, act } from '@testing-library/react'
import { useGameStore } from '@/stores/gameStore'

describe('GameStore', () => {
  beforeEach(() => {
    // Reset store state
    useGameStore.getState().reset()
  })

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
    expect(result.current.game?.currentPlayer).toBe(0)
    expect(result.current.game?.status).toBe('playing')
  })

  it('handles dice roll correctly', async () => {
    const { result } = renderHook(() => useGameStore())

    // Setup game
    await act(async () => {
      await result.current.createGame({ playerCount: 2, players: ['A', 'B'] })
    })

    // Roll dice
    await act(async () => {
      await result.current.rollDice()
    })

    expect(result.current.diceValue).toBeGreaterThanOrEqual(1)
    expect(result.current.diceValue).toBeLessThanOrEqual(6)
    expect(result.current.canRoll).toBe(false)
    expect(result.current.canMove).toBe(true)
  })
})
```

### Backend Testing

**API Tests with pytest:**
```python
# tests/api/test_games.py
import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock

class TestGamesAPI:
    def test_create_game_success(self, client: TestClient):
        """Test successful game creation."""
        response = client.post("/api/v1/games", json={
            "player_count": 2,
            "players": ["Alice", "Bob"]
        })

        assert response.status_code == 201
        data = response.json()
        assert data["success"] is True
        assert data["data"]["status"] == "waiting"
        assert len(data["data"]["players"]) == 2

    def test_create_game_invalid_player_count(self, client: TestClient):
        """Test game creation with invalid player count."""
        response = client.post("/api/v1/games", json={
            "player_count": 1,  # Invalid
            "players": ["Alice"]
        })

        assert response.status_code == 400
        data = response.json()
        assert data["success"] is False
        assert "player_count" in data["error"]["details"]["field"]

    def test_make_move_valid(self, client: TestClient, game_fixture):
        """Test valid move execution."""
        game_id = game_fixture["id"]

        response = client.post(f"/api/v1/games/{game_id}/move", json={
            "piece_id": "piece-1",
            "to_position": 6
        })

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["move"]["to_position"] == 6
```

**Service Tests:**
```python
# tests/services/test_game_engine.py
import pytest
from unittest.mock import AsyncMock, Mock
from src.services.game_engine import GameEngineService
from src.models.game import Game, Player
from src.schemas.game import GameCreate

class TestGameEngineService:
    @pytest.fixture
    def mock_db(self):
        return AsyncMock()

    @pytest.fixture
    def game_service(self, mock_db):
        return GameEngineService(mock_db)

    async def test_create_game(self, game_service, mock_db):
        """Test game creation logic."""
        game_data = GameCreate(
            player_count=2,
            players=["Alice", "Bob"]
        )

        result = await game_service.create_game(game_data)

        assert result.player_count == 2
        assert len(result.players) == 2
        assert result.status == "waiting"
        mock_db.add.assert_called_once()
        mock_db.commit.assert_called_once()

    async def test_validate_move_success(self, game_service):
        """Test successful move validation."""
        game = Mock(spec=Game)
        game.current_player = 0
        game.dice_value = 6

        move = Mock()
        move.player_id = "player-0"
        move.piece_id = "piece-1"
        move.to_position = 6

        result = await game_service._is_valid_move(game, move)

        assert result is True
```

### End-to-End Testing

**Playwright E2E Tests:**
```typescript
// tests/e2e/game-flow.spec.ts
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

    // Verify game board is visible
    await expect(page.locator('.game-board')).toBeVisible()
    await expect(page.locator('.current-player')).toContainText('Alice')

    // Simulate game play
    let gameComplete = false
    let turnCount = 0
    const maxTurns = 200 // Prevent infinite loops

    while (!gameComplete && turnCount < maxTurns) {
      // Roll dice
      await page.click('.dice-button')
      await page.waitForSelector('.dice-result', { timeout: 2000 })

      // Check for moveable pieces
      const moveablePieces = page.locator('.piece-moveable')
      const count = await moveablePieces.count()

      if (count > 0) {
        // Move first available piece
        await moveablePieces.first().click()
        await page.waitForTimeout(1000) // Wait for animation
      }

      // Check if game is complete
      gameComplete = await page.locator('.game-winner').isVisible()
      turnCount++
    }

    // Verify game completion
    expect(gameComplete).toBe(true)
    await expect(page.locator('.game-winner')).toBeVisible()
    await expect(page.locator('button:text("Play Again")')).toBeVisible()
  })

  test('game state persists across page reloads', async ({ page }) => {
    // Start game
    await page.goto('/')
    await page.click('button:text("New Game")')
    await page.click('button:text("Start Game")')

    // Make some moves
    await page.click('.dice-button')
    await page.waitForTimeout(1000)

    const movesBefore = await page.locator('.move-history .move').count()

    // Reload page
    await page.reload()

    // Verify game state is restored
    await expect(page.locator('.game-board')).toBeVisible()
    const movesAfter = await page.locator('.move-history .move').count()
    expect(movesAfter).toBe(movesBefore)
  })

  test('accessibility: game is fully keyboard navigable', async ({ page }) => {
    await page.goto('/')

    // Navigate with keyboard only
    await page.press('body', 'Tab') // Focus new game button
    await page.press('body', 'Enter') // Activate new game

    // Navigate through setup
    await page.press('body', 'Tab') // Player 1 input
    await page.type('input:focus', 'Alice')
    await page.press('body', 'Tab') // Player 2 input
    await page.type('input:focus', 'Bob')
    await page.press('body', 'Tab') // Start button
    await page.press('body', 'Enter') // Start game

    // Navigate game board
    await expect(page.locator('.game-board')).toBeVisible()
    await page.press('body', 'Tab') // Focus dice
    await page.press('body', 'Enter') // Roll dice

    // Verify keyboard navigation works
    const focusedElement = page.locator(':focus')
    await expect(focusedElement).toBeVisible()
  })
})
```

### Test Utilities

**Mock Factories:**
```typescript
// tests/mocks/index.ts
import { Game, Player, Piece } from '@/types/game'

export const createMockGame = (overrides: Partial<Game> = {}): Game => ({
  id: 'mock-game-id',
  status: 'playing',
  currentPlayer: 0,
  players: [
    createMockPlayer({ name: 'Alice', color: 'red' }),
    createMockPlayer({ name: 'Bob', color: 'blue' })
  ],
  diceValue: null,
  createdAt: new Date().toISOString(),
  updatedAt: new Date().toISOString(),
  ...overrides
})

export const createMockPlayer = (overrides: Partial<Player> = {}): Player => ({
  id: 'mock-player-id',
  name: 'Test Player',
  color: 'red',
  position: 0,
  pieces: [
    createMockPiece(),
    createMockPiece(),
    createMockPiece(),
    createMockPiece()
  ],
  ...overrides
})

export const createMockPiece = (overrides: Partial<Piece> = {}): Piece => ({
  id: 'mock-piece-id',
  position: -1, // Home
  state: 'home',
  ...overrides
})
```

---

## Performance

### Frontend Performance

**Bundle Analysis:**
```bash
# Analyze bundle size
npm run build
npm run analyze

# Check for unnecessary dependencies
npx depcheck

# Audit performance
npm run lighthouse
```

**Performance Monitoring:**
```typescript
// Performance monitoring setup
import { getCLS, getFID, getFCP, getLCP, getTTFB } from 'web-vitals'

function sendToAnalytics(metric: any) {
  // Send to your analytics service
  console.log(metric)
}

getCLS(sendToAnalytics)
getFID(sendToAnalytics)
getFCP(sendToAnalytics)
getLCP(sendToAnalytics)
getTTFB(sendToAnalytics)
```

**Code Splitting:**
```typescript
// Lazy load non-critical components
const SettingsPage = lazy(() => import('@/pages/SettingsPage'))
const GameStatistics = lazy(() => import('@/components/GameStatistics'))

// Route-based splitting
const Router = () => (
  <Suspense fallback={<LoadingSpinner />}>
    <Routes>
      <Route path="/" element={<HomePage />} />
      <Route path="/game" element={<GamePage />} />
      <Route path="/settings" element={<SettingsPage />} />
    </Routes>
  </Suspense>
)
```

### Backend Performance

**Database Query Optimization:**
```python
# Use efficient queries with proper joins
async def get_game_with_players(game_id: str) -> Game:
    result = await db.execute(
        select(Game)
        .options(selectinload(Game.players))
        .where(Game.id == game_id)
    )
    return result.scalar_one_or_none()

# Use database indexes for common queries
# See database/schema/indexes.sql

# Cache frequent operations
from functools import lru_cache

@lru_cache(maxsize=128)
def calculate_board_positions(player_count: int) -> List[Position]:
    """Cache board position calculations."""
    return generate_positions(player_count)
```

**API Response Optimization:**
```python
# Use response models to control serialization
class GameResponse(BaseModel):
    id: str
    status: str
    current_player: int
    players: List[PlayerSummary]  # Minimal player data

    class Config:
        orm_mode = True

# Implement pagination for large datasets
class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    per_page: int
    has_next: bool
```

### Performance Targets

**Load Performance:**
- First Contentful Paint: < 1.5s
- Largest Contentful Paint: < 2.5s
- Time to Interactive: < 3s
- Cumulative Layout Shift: < 0.1

**Runtime Performance:**
- Animations: 60 FPS
- API Response: < 100ms p95
- Memory Usage: < 100MB peak
- Battery Impact: Minimal

---

## Contributing

### Getting Started

1. **Fork the Repository**
   - Click "Fork" on GitHub
   - Clone your fork locally
   - Add upstream remote

```bash
git clone https://github.com/yourusername/ludo-premium.git
cd ludo-premium
git remote add upstream https://github.com/originalorg/ludo-premium.git
```

2. **Set Up Development Environment**
   - Follow Quick Start guide above
   - Install recommended VS Code extensions
   - Run tests to ensure everything works

3. **Find an Issue**
   - Check GitHub issues for "good first issue" label
   - Ask questions in issue comments
   - Claim issue by commenting

### Development Guidelines

**Code Style:**
- Use TypeScript for all new frontend code
- Follow existing patterns and conventions
- Add JSDoc comments for complex functions
- Use meaningful variable and function names

**Testing Requirements:**
- Add tests for all new features
- Maintain or improve test coverage
- Include both unit and integration tests
- Test accessibility features

**Documentation:**
- Update relevant documentation
- Add inline comments for complex logic
- Include examples in API documentation
- Update changelog for breaking changes

### Pull Request Process

1. **Before Creating PR:**
```bash
# Sync with upstream
git fetch upstream
git checkout main
git merge upstream/main

# Rebase feature branch
git checkout feature/my-feature
git rebase main

# Run full test suite
npm run test:all
npm run type-check
npm run lint
```

2. **PR Description Template:**
```markdown
## Description
Brief description of changes made.

## Type of Change
- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## How Has This Been Tested?
- [ ] Unit tests
- [ ] Integration tests
- [ ] Manual testing
- [ ] Accessibility testing

## Screenshots (if applicable)
Include screenshots or GIFs for UI changes.

## Checklist
- [ ] My code follows the style guidelines
- [ ] I have performed a self-review of my own code
- [ ] I have commented my code, particularly in hard-to-understand areas
- [ ] I have made corresponding changes to the documentation
- [ ] My changes generate no new warnings
- [ ] I have added tests that prove my fix is effective or that my feature works
- [ ] New and existing unit tests pass locally with my changes
```

3. **Review Process:**
   - Code review by maintainer
   - Automated checks (tests, linting, build)
   - Manual testing if needed
   - Documentation review

### Community Guidelines

**Be Respectful:**
- Use welcoming and inclusive language
- Be respectful of differing viewpoints
- Accept constructive criticism gracefully
- Focus on what is best for the community

**Communication:**
- Use GitHub issues for bug reports and feature requests
- Use discussions for questions and general chat
- Tag maintainers only when necessary
- Provide detailed information in issues

---

## Troubleshooting

### Common Development Issues

**Frontend Issues:**

```bash
# Node.js version conflicts
nvm use 20
npm install

# TypeScript compilation errors
npm run type-check
# Fix type errors before continuing

# Build failures
rm -rf node_modules package-lock.json
npm install
npm run build

# Hot reload not working
# Check if using correct port (3000)
# Restart Vite dev server
npm run dev
```

**Backend Issues:**

```bash
# Python import errors
pip install -r requirements.txt
# Check PYTHONPATH

# Database connection issues
# Verify DATABASE_URL in .env
psql $DATABASE_URL -c "SELECT 1;"

# FastAPI not starting
uvicorn main:app --reload --log-level debug
# Check for syntax errors in Python code

# Migration issues
# Check database schema
psql $DATABASE_URL -c "\dt"
```

**Docker Issues:**

```bash
# Container startup failures
docker-compose logs backend
docker-compose logs frontend

# Port conflicts
# Check if ports 3000, 8000, 5432, 6379 are available
lsof -i :3000
docker-compose down

# Volume issues
docker-compose down -v
docker-compose build --no-cache
docker-compose up
```

### Debugging Tools

**Frontend Debugging:**
```typescript
// React DevTools
// Install React DevTools browser extension

// Zustand DevTools
import { devtools } from 'zustand/middleware'

const useGameStore = create<GameStore>()(
  devtools(
    (set, get) => ({
      // Store implementation
    }),
    { name: 'game-store' }
  )
)

// Performance debugging
import { Profiler } from 'react'

function onRenderCallback(id, phase, actualDuration) {
  console.log({ id, phase, actualDuration })
}

<Profiler id="GameBoard" onRender={onRenderCallback}>
  <GameBoard />
</Profiler>
```

**Backend Debugging:**
```python
# FastAPI debugging
import logging
logging.basicConfig(level=logging.DEBUG)

# Database query debugging
# Set echo=True in SQLAlchemy engine
engine = create_async_engine(DATABASE_URL, echo=True)

# Async debugging
import asyncio
import traceback

async def debug_async_function():
    try:
        result = await some_async_operation()
        return result
    except Exception as e:
        traceback.print_exc()
        raise
```

### Performance Debugging

**Frontend Performance:**
```bash
# Lighthouse audit
npm run lighthouse

# Bundle analyzer
npm run build
npm run analyze

# Memory profiling
# Use Chrome DevTools Memory tab

# React profiling
# Use React DevTools Profiler
```

**Backend Performance:**
```bash
# Python profiling
pip install py-spy
py-spy top --pid $(pgrep -f uvicorn)

# Database query analysis
EXPLAIN ANALYZE SELECT * FROM games WHERE status = 'playing';

# Memory monitoring
free -h
ps aux --sort=-%mem | head
```

---

This developer guide provides comprehensive information for contributing to Ludo Premium. For additional questions, check the documentation or create an issue on GitHub.

**Happy coding!** 🚀