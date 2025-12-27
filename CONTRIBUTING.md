# Contributing to Ludo Premium

Thank you for your interest in contributing to Ludo Premium! We welcome contributions from developers of all skill levels and backgrounds. This guide will help you understand our contribution process and set you up for success.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Contribution Workflow](#contribution-workflow)
- [Coding Standards](#coding-standards)
- [Testing Requirements](#testing-requirements)
- [Pull Request Process](#pull-request-process)
- [Issue Guidelines](#issue-guidelines)
- [Community](#community)

---

## Code of Conduct

### Our Pledge

We are committed to making participation in our project a harassment-free experience for everyone, regardless of age, body size, disability, ethnicity, sex characteristics, gender identity and expression, level of experience, education, socio-economic status, nationality, personal appearance, race, religion, or sexual identity and orientation.

### Our Standards

**Positive behavior includes:**
- Using welcoming and inclusive language
- Being respectful of differing viewpoints and experiences
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards other community members

**Unacceptable behavior includes:**
- Harassment, trolling, or derogatory comments
- Personal or political attacks
- Public or private harassment
- Publishing others' private information without permission
- Other conduct inappropriate for a professional setting

### Enforcement

Instances of abusive, harassing, or otherwise unacceptable behavior may be reported to the project maintainers at conduct@ludo-premium.com. All complaints will be reviewed and investigated promptly and fairly.

---

## Getting Started

### Prerequisites

Before contributing, ensure you have:

```bash
# Required software
node >= 20.0.0
python >= 3.11
git >= 2.30
docker >= 24.0.0

# Recommended tools
gh (GitHub CLI)
code (VS Code)
```

### Finding Ways to Contribute

1. **Browse Issues**: Check our [GitHub Issues](https://github.com/yourorg/ludo-premium/issues)
2. **Good First Issues**: Look for issues labeled [`good first issue`](https://github.com/yourorg/ludo-premium/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)
3. **Documentation**: Help improve our guides and API docs
4. **Testing**: Add tests or improve existing test coverage
5. **Performance**: Identify and fix performance bottlenecks
6. **Accessibility**: Enhance accessibility features

### Types of Contributions

We welcome various types of contributions:

**🐛 Bug Fixes**
- Fix gameplay issues
- Resolve UI/UX problems
- Address performance issues
- Security vulnerability patches

**✨ Features**
- New game features
- UI improvements
- Performance enhancements
- Developer experience improvements

**📚 Documentation**
- Fix typos and grammar
- Add missing documentation
- Improve code examples
- Create tutorials

**🧪 Testing**
- Add unit tests
- Improve test coverage
- Add integration tests
- Create E2E test scenarios

---

## Development Setup

### 1. Fork and Clone

```bash
# Fork the repository on GitHub
# Then clone your fork
git clone https://github.com/yourusername/ludo-premium.git
cd ludo-premium

# Add upstream remote
git remote add upstream https://github.com/yourorg/ludo-premium.git
```

### 2. Environment Setup

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your preferences
# Set development values:
# - DATABASE_URL (optional - uses browser storage by default)
# - JWT_SECRET_KEY (any value for development)
# - VITE_API_URL=http://localhost:8000
```

### 3. Start Development Environment

**Option A: Docker (Recommended)**
```bash
# Start all services
docker-compose up

# The application will be available at:
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/api/docs
```

**Option B: Manual Setup**
```bash
# Terminal 1: Frontend
cd src/frontend
npm install
npm run dev

# Terminal 2: Backend
cd src/backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### 4. Verify Setup

```bash
# Check frontend
curl http://localhost:3000

# Check backend
curl http://localhost:8000/health

# Run tests
npm test                    # Frontend tests
cd src/backend && pytest   # Backend tests
```

---

## Contribution Workflow

### 1. Create a Branch

```bash
# Sync with upstream
git fetch upstream
git checkout main
git merge upstream/main

# Create feature branch
git checkout -b feature/your-feature-name

# Examples:
# feature/online-multiplayer
# bugfix/dice-animation-timing
# docs/api-reference-update
```

### 2. Make Your Changes

Follow our [coding standards](#coding-standards) while making changes:

**Frontend Development:**
```bash
cd src/frontend

# Start development server
npm run dev

# Run tests in watch mode
npm run test:watch

# Type checking
npm run type-check

# Linting
npm run lint
```

**Backend Development:**
```bash
cd src/backend

# Start development server
uvicorn main:app --reload

# Run tests
pytest --watch

# Code formatting
black .
ruff check .
```

### 3. Test Your Changes

**Automated Testing:**
```bash
# Frontend tests
npm test
npm run test:coverage

# Backend tests
pytest
pytest --cov=. --cov-report=html

# E2E tests
npm run test:e2e
```

**Manual Testing:**
- Test the complete user flow
- Verify accessibility with keyboard navigation
- Check responsive design on different screen sizes
- Test performance with browser dev tools

### 4. Commit Your Changes

We use [Conventional Commits](https://www.conventionalcommits.org/) for consistent commit messages:

```bash
# Commit format
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only changes
- `style`: Formatting, missing semicolons, etc.
- `refactor`: Code change that neither fixes a bug nor adds a feature
- `perf`: Performance improvement
- `test`: Adding missing tests
- `chore`: Changes to build process or auxiliary tools

**Examples:**
```bash
git add .
git commit -m "feat: add online multiplayer support with WebSocket"
git commit -m "fix: resolve dice animation timing issue on mobile"
git commit -m "docs: update API reference with authentication examples"
git commit -m "test: add unit tests for game state management"
```

### 5. Push and Create Pull Request

```bash
# Push to your fork
git push origin feature/your-feature-name

# Create PR using GitHub CLI (optional)
gh pr create --title "feat: add online multiplayer support" \
             --body "Implements real-time multiplayer gaming using WebSocket connections. Includes player matchmaking, game state synchronization, and reconnection handling."
```

---

## Coding Standards

### TypeScript/JavaScript Standards

**Code Style:**
```typescript
// Use TypeScript for all new code
interface GameState {
  currentPlayer: number
  diceValue: number | null
  players: Player[]
}

// Prefer explicit types over 'any'
const createGame = (settings: GameSettings): Promise<Game> => {
  // Implementation
}

// Use meaningful variable names
const isValidMove = (piece: Piece, targetPosition: number): boolean => {
  return piece.canMoveTo(targetPosition)
}

// Prefer functional programming patterns
const activePieces = player.pieces.filter(piece => piece.isInPlay())
const nextPlayer = players.find(p => p.id === nextPlayerId)
```

**Component Structure:**
```typescript
// React component template
import React from 'react'
import { motion } from 'framer-motion'

interface ComponentProps {
  // Props with clear types
  player: Player
  isActive: boolean
  onAction?: (action: string) => void
}

export const ComponentName: React.FC<ComponentProps> = ({
  player,
  isActive,
  onAction
}) => {
  // Hooks at the top
  const [localState, setLocalState] = useState(false)

  // Event handlers
  const handleClick = () => {
    onAction?.('clicked')
  }

  // Render
  return (
    <motion.div
      className="component-name"
      data-testid="component-name"
      onClick={handleClick}
    >
      {/* Component content */}
    </motion.div>
  )
}

export default ComponentName
```

### Python Standards

**Code Style:**
```python
# Use type hints for all functions
def calculate_valid_moves(
    piece: Piece,
    dice_value: int,
    board_state: BoardState
) -> List[Position]:
    """Calculate valid moves for a piece.

    Args:
        piece: The piece to move
        dice_value: Value rolled on dice
        board_state: Current board state

    Returns:
        List of valid positions the piece can move to

    Raises:
        ValueError: If piece is not on the board
    """
    if not piece.is_on_board():
        raise ValueError("Piece must be on board to calculate moves")

    valid_positions = []
    target_position = piece.position + dice_value

    if board_state.is_valid_position(target_position):
        valid_positions.append(Position(target_position))

    return valid_positions

# Use dataclasses for structured data
from dataclasses import dataclass
from typing import Optional

@dataclass
class MoveResult:
    success: bool
    new_position: int
    captured_pieces: List[str]
    extra_turn: bool
    message: Optional[str] = None
```

**API Development:**
```python
# FastAPI endpoint template
from fastapi import APIRouter, Depends, HTTPException
from typing import List

router = APIRouter()

@router.post("/games", response_model=GameResponse)
async def create_game(
    game_data: GameCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> GameResponse:
    """Create a new game.

    Creates a new Ludo game with the specified settings and players.
    The game will be in 'waiting' state until explicitly started.
    """
    try:
        # Validate input
        if not 2 <= game_data.player_count <= 4:
            raise HTTPException(
                status_code=400,
                detail="Player count must be between 2 and 4"
            )

        # Business logic
        game_service = GameEngineService(db)
        game = await game_service.create_game(game_data)

        return GameResponse.from_orm(game)

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
```

### CSS/Styling Standards

**Tailwind CSS Usage:**
```typescript
// Prefer Tailwind utility classes
<div className="flex items-center justify-between p-4 bg-white rounded-lg shadow-md">
  <h2 className="text-xl font-semibold text-gray-800">Game Board</h2>
  <button className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition-colors">
    Roll Dice
  </button>
</div>

// Use CSS custom properties for dynamic values
<div
  className="absolute transition-all duration-300"
  style={{
    '--piece-color': player.color,
    transform: `translate(${position.x}px, ${position.y}px)`
  }}
>
```

### Accessibility Standards

**WCAG 2.1 AA Compliance:**
```typescript
// Proper semantic HTML
<button
  aria-label={`Roll dice for ${player.name}`}
  aria-disabled={!canRoll}
  onClick={handleRollDice}
  className="dice-button"
>
  🎲 Roll Dice
</button>

// Keyboard navigation
<div
  role="button"
  tabIndex={isInteractive ? 0 : -1}
  onKeyDown={handleKeyDown}
  aria-pressed={isSelected}
>
  Game Piece
</div>

// Screen reader support
<div aria-live="polite" className="sr-only">
  {gameStateAnnouncement}
</div>
```

---

## Testing Requirements

### Frontend Testing

**Unit Tests (Required):**
```typescript
// Component testing
import { render, screen, fireEvent } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'

describe('PlayerPanel', () => {
  it('displays player information correctly', () => {
    const player = createMockPlayer({ name: 'Alice' })

    render(<PlayerPanel player={player} />)

    expect(screen.getByText('Alice')).toBeInTheDocument()
  })

  it('calls onRollDice when dice button is clicked', () => {
    const onRollDice = vi.fn()
    const player = createMockPlayer()

    render(<PlayerPanel player={player} onRollDice={onRollDice} />)

    fireEvent.click(screen.getByRole('button', { name: /roll dice/i }))
    expect(onRollDice).toHaveBeenCalled()
  })
})

// Store testing
import { renderHook, act } from '@testing-library/react'

describe('useGameStore', () => {
  it('creates game with correct initial state', async () => {
    const { result } = renderHook(() => useGameStore())

    await act(async () => {
      await result.current.createGame({ players: ['A', 'B'] })
    })

    expect(result.current.game).toBeDefined()
    expect(result.current.game?.status).toBe('playing')
  })
})
```

**Coverage Requirements:**
- Unit test coverage: 95%+
- Component coverage: All public components
- Store coverage: All actions and state changes
- Utility coverage: All public functions

### Backend Testing

**API Tests (Required):**
```python
import pytest
from fastapi.testclient import TestClient

class TestGameAPI:
    def test_create_game_success(self, client: TestClient):
        """Test successful game creation."""
        response = client.post("/api/v1/games", json={
            "player_count": 2,
            "players": ["Alice", "Bob"]
        })

        assert response.status_code == 201
        data = response.json()
        assert data["success"] is True
        assert len(data["data"]["players"]) == 2

    def test_make_move_invalid_turn(self, client: TestClient, game_fixture):
        """Test move rejection when not player's turn."""
        response = client.post(
            f"/api/v1/games/{game_fixture['id']}/move",
            json={"piece_id": "piece-1", "to_position": 6},
            headers={"Authorization": f"Bearer {wrong_player_token}"}
        )

        assert response.status_code == 400
        assert "not your turn" in response.json()["error"]["message"]

# Service layer testing
class TestGameEngineService:
    async def test_validate_move_success(self, game_service):
        """Test successful move validation."""
        game = create_mock_game()
        move = create_mock_move(piece_id="piece-1", to_position=6)

        result = await game_service.validate_move(game, move)

        assert result is True
```

### End-to-End Testing

**Critical User Flows (Required):**
```typescript
// Complete game flow test
import { test, expect } from '@playwright/test'

test('complete game flow', async ({ page }) => {
  await page.goto('/')

  // Start new game
  await page.click('text="New Game"')
  await page.fill('input[name="player1"]', 'Alice')
  await page.fill('input[name="player2"]', 'Bob')
  await page.click('text="Start Game"')

  // Verify game board
  await expect(page.locator('.game-board')).toBeVisible()

  // Play until completion
  while (!(await page.locator('.game-winner').isVisible())) {
    await page.click('.dice-button')
    await page.waitForTimeout(500)

    const moveablePieces = page.locator('.piece-moveable')
    if (await moveablePieces.count() > 0) {
      await moveablePieces.first().click()
      await page.waitForTimeout(1000)
    }
  }

  // Verify completion
  await expect(page.locator('.game-winner')).toBeVisible()
})

// Accessibility test
test('keyboard navigation works', async ({ page }) => {
  await page.goto('/')

  // Navigate with Tab key only
  await page.press('body', 'Tab')
  await page.press('body', 'Enter')  // Start new game

  await page.press('body', 'Tab')
  await page.type(':focus', 'Alice')  // Enter player name

  // Continue keyboard navigation...
  await expect(page.locator(':focus')).toBeVisible()
})
```

---

## Pull Request Process

### Before Submitting

**Pre-submission Checklist:**
- [ ] Code follows our style guidelines
- [ ] All tests pass locally
- [ ] Test coverage meets requirements
- [ ] Documentation is updated (if applicable)
- [ ] No new TypeScript or linting errors
- [ ] Accessibility features tested
- [ ] Performance impact assessed

**Commands to Run:**
```bash
# Type checking
npm run type-check

# Linting
npm run lint
npm run lint:fix  # Auto-fix issues

# Testing
npm test
npm run test:coverage
npm run test:e2e

# Build verification
npm run build
```

### PR Description Template

Use this template for your pull request:

```markdown
## Description
Brief description of the changes and their purpose.

## Type of Change
- [ ] Bug fix (non-breaking change fixing an issue)
- [ ] New feature (non-breaking change adding functionality)
- [ ] Breaking change (fix or feature breaking existing functionality)
- [ ] Documentation update
- [ ] Performance improvement
- [ ] Code refactoring

## Related Issues
Fixes #issue_number
Related to #issue_number

## Changes Made
- List specific changes
- Include any new dependencies
- Mention configuration changes

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] E2E tests added/updated
- [ ] Manual testing completed
- [ ] Accessibility testing done

## Screenshots/GIFs
Include for UI changes or new features.

## Performance Impact
Describe any performance implications:
- Bundle size change
- Memory usage impact
- API response time changes

## Accessibility Considerations
- [ ] Keyboard navigation tested
- [ ] Screen reader compatibility verified
- [ ] Color contrast meets WCAG standards
- [ ] Focus management implemented

## Checklist
- [ ] Self-review completed
- [ ] Code follows project conventions
- [ ] Tests cover new functionality
- [ ] Documentation updated
- [ ] No console errors or warnings
```

### Review Process

**What We Look For:**

1. **Code Quality**
   - Clear, readable code
   - Proper error handling
   - Appropriate abstraction levels
   - Following established patterns

2. **Testing**
   - Adequate test coverage
   - Tests actually validate functionality
   - Edge cases considered
   - No flaky tests

3. **Performance**
   - No performance regressions
   - Efficient algorithms
   - Proper resource management
   - Bundle size considerations

4. **Accessibility**
   - WCAG 2.1 AA compliance
   - Keyboard navigation
   - Screen reader support
   - Semantic HTML

5. **Documentation**
   - Code is self-documenting
   - Complex logic has comments
   - API changes documented
   - User-facing changes noted

**Review Timeline:**
- Initial review: Within 2-3 business days
- Follow-up reviews: Within 1-2 business days
- Emergency fixes: Same day when possible

---

## Issue Guidelines

### Reporting Bugs

**Bug Report Template:**
```markdown
## Bug Description
Clear description of what the bug is.

## Steps to Reproduce
1. Go to '...'
2. Click on '....'
3. Scroll down to '....'
4. See error

## Expected Behavior
What you expected to happen.

## Actual Behavior
What actually happened.

## Screenshots
Add screenshots to help explain the problem.

## Environment
- OS: [e.g. iOS, Windows, macOS, Android]
- Browser: [e.g. chrome, safari, firefox]
- Version: [e.g. 22]
- Device: [e.g. iPhone12, Desktop]

## Additional Context
Any other context about the problem.

## Possible Solution
If you have ideas for fixing the issue.
```

### Feature Requests

**Feature Request Template:**
```markdown
## Feature Summary
Clear, concise description of the feature.

## Problem Statement
What problem does this feature solve?

## Proposed Solution
Detailed description of the proposed feature.

## Alternative Solutions
Any alternative approaches you considered.

## User Stories
- As a player, I want...
- As a developer, I need...

## Acceptance Criteria
- [ ] Criteria 1
- [ ] Criteria 2
- [ ] Criteria 3

## Implementation Notes
Technical considerations or constraints.

## Priority/Impact
How important is this feature and why?
```

### Security Issues

**Do NOT create public issues for security vulnerabilities.**

Instead:
1. Email security@ludo-premium.com
2. Include detailed description
3. Provide proof of concept (if applicable)
4. Wait for acknowledgment before disclosure

We follow responsible disclosure and will:
- Acknowledge receipt within 24 hours
- Provide timeline for fix
- Credit you (if desired) in release notes
- Notify you when fix is deployed

---

## Community

### Communication Channels

**GitHub Discussions:**
- [General](https://github.com/yourorg/ludo-premium/discussions/categories/general) - General project discussion
- [Ideas](https://github.com/yourorg/ludo-premium/discussions/categories/ideas) - Feature ideas and suggestions
- [Q&A](https://github.com/yourorg/ludo-premium/discussions/categories/q-a) - Questions and help
- [Show and Tell](https://github.com/yourorg/ludo-premium/discussions/categories/show-and-tell) - Share your projects

**Discord Server:**
Join our [Discord community](https://discord.gg/ludo-premium) for:
- Real-time chat with other contributors
- Weekly developer office hours
- Game testing sessions
- Technical discussions

**Social Media:**
- Twitter: [@LudoPremium](https://twitter.com/ludopremium)
- Blog: [blog.ludo-premium.com](https://blog.ludo-premium.com)

### Recognition

We believe in recognizing our contributors:

**Contributor Levels:**
- **Contributor**: Made at least one merged PR
- **Regular Contributor**: 5+ merged PRs
- **Core Contributor**: Significant ongoing contributions
- **Maintainer**: Trusted with project oversight

**Recognition:**
- Contributors list in README
- Release note credits
- Contributor badges
- Annual contributor appreciation
- Conference speaking opportunities

### Getting Help

**Development Questions:**
- Check existing [GitHub Discussions](https://github.com/yourorg/ludo-premium/discussions)
- Ask in our Discord #development channel
- Tag maintainers in issues (sparingly)

**Maintainer Contact:**
- Technical questions: tech@ludo-premium.com
- Project direction: product@ludo-premium.com
- Community issues: community@ludo-premium.com

---

## Thank You!

Your contributions make Ludo Premium better for everyone. Whether you're fixing a typo, implementing a major feature, or helping other contributors, every contribution matters.

We're excited to work with you and help you succeed as a contributor to our project!

---

**Happy Contributing!** 🎲✨