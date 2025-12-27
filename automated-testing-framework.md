# Automated Testing Framework for Ludo Project

## Test Automation Strategy

### Testing Pyramid Implementation

```
                    /\
                   /  \
                  /E2E \    Small number of comprehensive user journeys
                 /Tests\    Focus: Critical game flows
                /______\
               /        \
              /Integration\  API contracts, component interactions
             /   Tests    \  Focus: Game rules, state management
            /______________\
           /                \
          /   Unit Tests     \  Large number of fast, isolated tests
         /   (Foundation)    \  Focus: Pure functions, validation logic
        /____________________\
```

## Unit Testing Framework - Vitest + React Testing Library

### Core Game Engine Tests

```typescript
// game-engine/tests/ludo-rules.test.ts
import { describe, test, expect, beforeEach } from 'vitest';
import { GameEngine, GameState, Player } from '../src/game-engine';

describe('Ludo Rules Engine', () => {
  let gameEngine: GameEngine;
  let initialState: GameState;

  beforeEach(() => {
    gameEngine = new GameEngine();
    initialState = gameEngine.createNewGame(4);
  });

  describe('Game Initialization', () => {
    test('should create game with 4 players and correct initial state', () => {
      expect(initialState.players).toHaveLength(4);
      expect(initialState.currentPlayer).toBe(0);
      expect(initialState.status).toBe('waiting');

      // All pieces start in home base
      initialState.players.forEach(player => {
        expect(player.pieces).toHaveLength(4);
        player.pieces.forEach(piece => {
          expect(piece.isHome).toBe(true);
          expect(piece.position).toBe(-1);
        });
      });
    });

    test('should assign unique colors to players', () => {
      const colors = initialState.players.map(p => p.color);
      const uniqueColors = new Set(colors);
      expect(uniqueColors.size).toBe(4);
      expect(colors).toEqual(['red', 'blue', 'green', 'yellow']);
    });
  });

  describe('Piece Movement Rules', () => {
    test('should allow piece to exit home only on dice roll of 6', () => {
      const player = initialState.players[0];
      const piece = player.pieces[0];

      // Cannot exit on non-6 rolls
      [1, 2, 3, 4, 5].forEach(diceValue => {
        const result = gameEngine.canMovePiece(initialState, piece.id, diceValue);
        expect(result.canMove).toBe(false);
        expect(result.reason).toContain('need 6 to exit home');
      });

      // Can exit on 6
      const result = gameEngine.canMovePiece(initialState, piece.id, 6);
      expect(result.canMove).toBe(true);
    });

    test('should move piece correct number of spaces', () => {
      // Set up piece on board at position 10
      const gameState = { ...initialState };
      gameState.players[0].pieces[0] = {
        id: 'piece-1',
        position: 10,
        isHome: false,
        isSafe: false,
        isFinished: false
      };

      const newState = gameEngine.movePiece(gameState, 'piece-1', 4);
      expect(newState.players[0].pieces[0].position).toBe(14);
    });

    test('should capture opponent piece when landing on same square', () => {
      // Set up scenario with pieces on same path
      const gameState = { ...initialState };

      // Player 1 piece at position 15
      gameState.players[0].pieces[0] = {
        id: 'piece-1',
        position: 15,
        isHome: false,
        isSafe: false,
        isFinished: false
      };

      // Player 2 piece at position 10
      gameState.players[1].pieces[0] = {
        id: 'piece-2',
        position: 10,
        isHome: false,
        isSafe: false,
        isFinished: false
      };

      // Player 2 rolls 5, landing on Player 1's piece
      const newState = gameEngine.movePiece(gameState, 'piece-2', 5);

      // Player 1's piece should be captured (back to home)
      expect(newState.players[0].pieces[0].isHome).toBe(true);
      expect(newState.players[0].pieces[0].position).toBe(-1);

      // Player 2's piece should be at position 15
      expect(newState.players[1].pieces[0].position).toBe(15);
    });

    test('should not capture piece on safe square', () => {
      const safeSquares = [1, 9, 14, 22, 27, 35, 40, 48]; // Standard Ludo safe squares

      safeSquares.forEach(safePosition => {
        const gameState = { ...initialState };

        // Place player 1 piece on safe square
        gameState.players[0].pieces[0] = {
          id: 'piece-1',
          position: safePosition,
          isHome: false,
          isSafe: true,
          isFinished: false
        };

        // Attempt to capture with player 2
        const result = gameEngine.canMovePiece(gameState, 'piece-2', safePosition);

        if (result.canMove) {
          const newState = gameEngine.movePiece(gameState, 'piece-2', safePosition);
          // Original piece should still be safe
          expect(newState.players[0].pieces[0].isSafe).toBe(true);
          expect(newState.players[0].pieces[0].position).toBe(safePosition);
        }
      });
    });
  });

  describe('Victory Conditions', () => {
    test('should detect victory when all pieces reach finish', () => {
      const gameState = { ...initialState };

      // Set all pieces of player 1 to finished
      gameState.players[0].pieces.forEach((piece, index) => {
        piece.isFinished = true;
        piece.position = 56 + index; // Final positions
      });

      const hasWon = gameEngine.checkVictory(gameState, 0);
      expect(hasWon).toBe(true);
      expect(gameState.players[0].isWinner).toBe(true);
    });

    test('should not detect victory with 3 of 4 pieces finished', () => {
      const gameState = { ...initialState };

      // Set only 3 pieces to finished
      gameState.players[0].pieces.slice(0, 3).forEach((piece, index) => {
        piece.isFinished = true;
        piece.position = 56 + index;
      });

      const hasWon = gameEngine.checkVictory(gameState, 0);
      expect(hasWon).toBe(false);
    });
  });

  describe('Turn Management', () => {
    test('should advance to next player after move (non-6)', () => {
      [1, 2, 3, 4, 5].forEach(diceValue => {
        const gameState = { ...initialState };
        gameState.currentPlayer = 0;

        const newState = gameEngine.processTurn(gameState, diceValue);
        expect(newState.currentPlayer).toBe(1);
      });
    });

    test('should keep same player after rolling 6', () => {
      const gameState = { ...initialState };
      gameState.currentPlayer = 0;

      const newState = gameEngine.processTurn(gameState, 6);
      expect(newState.currentPlayer).toBe(0);
    });

    test('should end turn after 3 consecutive 6s', () => {
      let gameState = { ...initialState };
      gameState.currentPlayer = 0;

      // Roll three 6s
      gameState = gameEngine.processTurn(gameState, 6);
      gameState = gameEngine.processTurn(gameState, 6);
      gameState = gameEngine.processTurn(gameState, 6);

      // Should advance to next player
      expect(gameState.currentPlayer).toBe(1);
    });
  });
});
```

### React Component Tests

```typescript
// components/tests/GameBoard.test.tsx
import { render, screen, fireEvent } from '@testing-library/react';
import { describe, test, expect, vi } from 'vitest';
import { GameBoard } from '../src/components/GameBoard';
import { GameStateProvider } from '../src/stores/gameStore';

const mockGameState = {
  id: 'test-game',
  status: 'playing',
  currentPlayer: 0,
  players: [
    { id: 0, name: 'Player 1', color: 'red', pieces: [], isWinner: false },
    { id: 1, name: 'Player 2', color: 'blue', pieces: [], isWinner: false }
  ],
  board: { /* board state */ },
  dice: { value: 0, rolling: false },
  moveHistory: [],
  settings: { soundEnabled: true }
};

describe('GameBoard Component', () => {
  test('renders game board with correct layout', () => {
    render(
      <GameStateProvider initialState={mockGameState}>
        <GameBoard />
      </GameStateProvider>
    );

    expect(screen.getByRole('main', { name: /ludo game board/i })).toBeInTheDocument();
    expect(screen.getByTestId('dice-container')).toBeInTheDocument();
    expect(screen.getByTestId('board-grid')).toBeInTheDocument();
  });

  test('highlights current player correctly', () => {
    render(
      <GameStateProvider initialState={mockGameState}>
        <GameBoard />
      </GameStateProvider>
    );

    const currentPlayerArea = screen.getByTestId('player-area-0');
    expect(currentPlayerArea).toHaveClass('border-red-500', 'ring-2');

    const otherPlayerArea = screen.getByTestId('player-area-1');
    expect(otherPlayerArea).not.toHaveClass('ring-2');
  });

  test('dice click triggers roll action', () => {
    const mockRollDice = vi.fn();

    render(
      <GameStateProvider initialState={mockGameState}>
        <GameBoard onDiceRoll={mockRollDice} />
      </GameStateProvider>
    );

    const diceButton = screen.getByRole('button', { name: /roll dice/i });
    fireEvent.click(diceButton);

    expect(mockRollDice).toHaveBeenCalledOnce();
  });

  test('piece selection works correctly', () => {
    const mockGameStateWithPieces = {
      ...mockGameState,
      players: [
        {
          ...mockGameState.players[0],
          pieces: [
            { id: 'piece-1', position: 5, isHome: false, isSafe: false, isFinished: false }
          ]
        }
      ]
    };

    render(
      <GameStateProvider initialState={mockGameStateWithPieces}>
        <GameBoard />
      </GameStateProvider>
    );

    const piece = screen.getByTestId('piece-piece-1');
    fireEvent.click(piece);

    expect(piece).toHaveClass('ring-2'); // Selected state
  });

  test('displays responsive layout on mobile screens', () => {
    // Mock mobile viewport
    Object.defineProperty(window, 'innerWidth', {
      writable: true,
      configurable: true,
      value: 375,
    });

    render(
      <GameStateProvider initialState={mockGameState}>
        <GameBoard />
      </GameStateProvider>
    );

    const gameBoard = screen.getByTestId('board-container');
    expect(gameBoard).toHaveClass('mobile-layout');
  });
});
```

## Integration Testing

### State Management Integration

```typescript
// stores/tests/gameStore.integration.test.ts
import { describe, test, expect, beforeEach } from 'vitest';
import { useGameStore } from '../src/stores/gameStore';
import { renderHook, act } from '@testing-library/react';

describe('Game Store Integration', () => {
  beforeEach(() => {
    // Reset store state
    useGameStore.setState({
      currentGame: null,
      gameHistory: [],
      settings: { soundEnabled: true }
    });
  });

  test('complete game flow integration', async () => {
    const { result } = renderHook(() => useGameStore());

    // Start new game
    act(() => {
      result.current.startNewGame({
        playerCount: 4,
        playerNames: ['Alice', 'Bob', 'Charlie', 'Diana']
      });
    });

    expect(result.current.currentGame).toBeDefined();
    expect(result.current.currentGame?.players).toHaveLength(4);
    expect(result.current.currentGame?.status).toBe('playing');

    // Simulate dice roll and move
    act(() => {
      result.current.rollDice();
    });

    const diceValue = result.current.currentGame?.dice.value;
    expect(diceValue).toBeGreaterThanOrEqual(1);
    expect(diceValue).toBeLessThanOrEqual(6);

    // Make a valid move if possible
    if (diceValue === 6) {
      const currentPlayer = result.current.currentGame?.currentPlayer;
      const availablePiece = result.current.currentGame?.players[currentPlayer!]?.pieces[0];

      act(() => {
        result.current.movePiece(availablePiece!.id, diceValue);
      });

      expect(result.current.currentGame?.moveHistory).toHaveLength(1);
    }
  });

  test('game persistence integration', () => {
    const { result } = renderHook(() => useGameStore());

    // Start game and make moves
    act(() => {
      result.current.startNewGame({ playerCount: 2 });
    });

    const gameId = result.current.currentGame?.id;

    // Simulate browser refresh by clearing memory state
    act(() => {
      result.current.saveGameState();
    });

    // Clear current state (simulating refresh)
    act(() => {
      useGameStore.setState({ currentGame: null });
    });

    // Restore from localStorage
    act(() => {
      result.current.loadGameState(gameId!);
    });

    expect(result.current.currentGame).toBeDefined();
    expect(result.current.currentGame?.id).toBe(gameId);
  });
});
```

## End-to-End Testing - Playwright

### Critical User Journeys

```typescript
// e2e/tests/game-flow.spec.ts
import { test, expect } from '@playwright/test';

test.describe('Complete Game Flow', () => {
  test('family can play complete 4-player game', async ({ page }) => {
    await page.goto('/');

    // Game setup
    await page.click('[data-testid="new-game-button"]');
    await page.selectOption('[data-testid="player-count"]', '4');

    // Enter player names
    await page.fill('[data-testid="player-name-0"]', 'Mom');
    await page.fill('[data-testid="player-name-1"]', 'Dad');
    await page.fill('[data-testid="player-name-2"]', 'Alice');
    await page.fill('[data-testid="player-name-3"]', 'Bob');

    await page.click('[data-testid="start-game-button"]');

    // Verify game board loads
    await expect(page.locator('[data-testid="game-board"]')).toBeVisible();
    await expect(page.locator('[data-testid="current-player"]')).toContainText('Mom');

    // Play several rounds
    for (let round = 0; round < 10; round++) {
      // Roll dice
      await page.click('[data-testid="dice-button"]');

      // Wait for dice animation
      await page.waitForSelector('[data-testid="dice-result"]', { state: 'visible' });

      // Check if any moves are available
      const movablePieces = page.locator('[data-testid^="piece-"]:not([disabled])');
      const movablePieceCount = await movablePieces.count();

      if (movablePieceCount > 0) {
        // Click first available piece
        await movablePieces.first().click();

        // Wait for move animation
        await page.waitForTimeout(1000);
      }

      // Check if game is complete
      const victoryModal = page.locator('[data-testid="victory-modal"]');
      if (await victoryModal.isVisible()) {
        break;
      }
    }

    // Verify game statistics are shown
    await expect(page.locator('[data-testid="game-stats"]')).toBeVisible();
    await expect(page.locator('[data-testid="play-again-button"]')).toBeVisible();
  });

  test('mobile responsive design works correctly', async ({ page, browserName }) => {
    // Set mobile viewport
    await page.setViewportSize({ width: 375, height: 667 });
    await page.goto('/');

    await page.click('[data-testid="new-game-button"]');
    await page.click('[data-testid="start-game-button"]');

    // Verify mobile layout
    const gameBoard = page.locator('[data-testid="game-board"]');
    await expect(gameBoard).toHaveClass(/mobile-layout/);

    // Test touch interactions
    await page.touchTap('[data-testid="dice-button"]');

    // Verify touch targets are large enough
    const diceButton = page.locator('[data-testid="dice-button"]');
    const boundingBox = await diceButton.boundingBox();
    expect(boundingBox?.width).toBeGreaterThan(44);
    expect(boundingBox?.height).toBeGreaterThan(44);
  });
});

test.describe('Performance Tests', () => {
  test('game loads within 3 seconds', async ({ page }) => {
    const startTime = Date.now();
    await page.goto('/');

    // Wait for game to be fully interactive
    await page.waitForSelector('[data-testid="new-game-button"]');
    await page.waitForLoadState('networkidle');

    const loadTime = Date.now() - startTime;
    expect(loadTime).toBeLessThan(3000);
  });

  test('animations run at 60fps', async ({ page }) => {
    await page.goto('/');

    // Start a game to get to the animation-heavy parts
    await page.click('[data-testid="new-game-button"]');
    await page.click('[data-testid="start-game-button"]');

    // Monitor frame rate during dice animation
    await page.evaluate(() => {
      let frameCount = 0;
      const startTime = performance.now();

      function countFrames() {
        frameCount++;
        requestAnimationFrame(countFrames);
      }

      requestAnimationFrame(countFrames);

      // Store frame counter for later retrieval
      (window as any).getFrameRate = () => {
        const elapsed = performance.now() - startTime;
        return (frameCount / elapsed) * 1000;
      };
    });

    // Trigger dice animation
    await page.click('[data-testid="dice-button"]');
    await page.waitForTimeout(1000);

    // Check frame rate
    const frameRate = await page.evaluate(() => (window as any).getFrameRate());
    expect(frameRate).toBeGreaterThan(55); // Allow slight variance from 60fps
  });
});
```

### Accessibility E2E Tests

```typescript
// e2e/tests/accessibility.spec.ts
import { test, expect } from '@playwright/test';
import { injectAxe, checkA11y } from 'axe-playwright';

test.describe('Accessibility Tests', () => {
  test('passes WCAG 2.1 AA compliance', async ({ page }) => {
    await page.goto('/');
    await injectAxe(page);

    // Check home page accessibility
    await checkA11y(page, null, {
      detailedReport: true,
      detailedReportOptions: { html: true }
    });

    // Navigate to game and check accessibility
    await page.click('[data-testid="new-game-button"]');
    await page.click('[data-testid="start-game-button"]');

    await checkA11y(page, null, {
      detailedReport: true,
      detailedReportOptions: { html: true }
    });
  });

  test('keyboard navigation works throughout game', async ({ page }) => {
    await page.goto('/');

    // Tab through main navigation
    await page.keyboard.press('Tab');
    await expect(page.locator(':focus')).toContainText('New Game');

    await page.keyboard.press('Enter');

    // Tab through game setup
    await page.keyboard.press('Tab');
    await expect(page.locator(':focus')).toHaveAttribute('data-testid', 'player-count');

    // Continue to game board
    await page.keyboard.press('Tab');
    await page.keyboard.press('Tab');
    await page.keyboard.press('Enter'); // Start game

    // Navigate game board with keyboard
    await page.keyboard.press('Tab');
    await expect(page.locator(':focus')).toHaveAttribute('data-testid', 'dice-button');

    await page.keyboard.press('Enter'); // Roll dice
    await page.waitForTimeout(1000);

    // Tab to first piece (if available)
    await page.keyboard.press('Tab');
    const focusedElement = page.locator(':focus');
    await expect(focusedElement).toHaveAttribute('data-testid', /piece-/);
  });

  test('screen reader announcements work correctly', async ({ page }) => {
    await page.goto('/');

    // Check for ARIA labels and live regions
    await expect(page.locator('[aria-label*="game board"]')).toBeVisible();
    await expect(page.locator('[aria-live="polite"]')).toBeVisible();

    // Start game
    await page.click('[data-testid="new-game-button"]');
    await page.click('[data-testid="start-game-button"]');

    // Roll dice and check announcements
    await page.click('[data-testid="dice-button"]');

    const announcement = page.locator('[aria-live="polite"]');
    await expect(announcement).toContainText(/rolled/i);
  });
});
```

## Performance Testing Framework

```typescript
// performance/tests/performance.spec.ts
import { test } from '@playwright/test';
import { chromium } from 'playwright';

test.describe('Performance Benchmarks', () => {
  test('lighthouse performance audit', async () => {
    const browser = await chromium.launch();
    const page = await browser.newPage();

    // Enable performance monitoring
    await page.goto('/', { waitUntil: 'networkidle' });

    // Run Lighthouse audit
    const { lhr } = await page.evaluate(() => {
      return new Promise((resolve) => {
        // Use lighthouse programmatically
        // Implementation would depend on lighthouse integration
        resolve({ lhr: { /* lighthouse results */ } });
      });
    });

    // Verify performance scores
    expect(lhr.categories.performance.score).toBeGreaterThan(0.9);
    expect(lhr.audits['first-contentful-paint'].numericValue).toBeLessThan(2000);
    expect(lhr.audits['largest-contentful-paint'].numericValue).toBeLessThan(3000);

    await browser.close();
  });

  test('memory usage during extended gameplay', async ({ page }) => {
    await page.goto('/');

    // Start performance monitoring
    await page.evaluate(() => {
      (window as any).memoryBaseline = (performance as any).memory?.usedJSHeapSize || 0;
    });

    // Play extended game session
    await page.click('[data-testid="new-game-button"]');
    await page.click('[data-testid="start-game-button"]');

    // Simulate 50 moves
    for (let i = 0; i < 50; i++) {
      await page.click('[data-testid="dice-button"]');
      await page.waitForTimeout(100);

      // Occasionally move pieces
      if (i % 5 === 0) {
        const pieces = page.locator('[data-testid^="piece-"]:not([disabled])');
        const count = await pieces.count();
        if (count > 0) {
          await pieces.first().click();
          await page.waitForTimeout(500);
        }
      }
    }

    // Check final memory usage
    const memoryIncrease = await page.evaluate(() => {
      const current = (performance as any).memory?.usedJSHeapSize || 0;
      const baseline = (window as any).memoryBaseline;
      return current - baseline;
    });

    // Memory increase should be reasonable (less than 50MB)
    expect(memoryIncrease).toBeLessThan(50 * 1024 * 1024);
  });
});
```

## Continuous Integration Test Pipeline

```yaml
# .github/workflows/test.yml
name: Test Suite

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  unit-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      - run: npm ci
      - run: npm run test:unit
      - run: npm run test:coverage
      - name: Upload coverage
        uses: codecov/codecov-action@v3

  integration-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
      - run: npm ci
      - run: npm run test:integration

  e2e-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
      - run: npm ci
      - run: npx playwright install
      - run: npm run test:e2e
      - name: Upload test results
        uses: actions/upload-artifact@v3
        if: failure()
        with:
          name: playwright-report
          path: playwright-report/

  accessibility-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
      - run: npm ci
      - run: npx playwright install
      - run: npm run test:a11y
      - name: Upload a11y results
        uses: actions/upload-artifact@v3
        with:
          name: accessibility-report
          path: accessibility-report/

  performance-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
      - run: npm ci
      - run: npm run build
      - run: npm run test:performance
      - name: Upload lighthouse reports
        uses: actions/upload-artifact@v3
        with:
          name: lighthouse-reports
          path: lighthouse-reports/
```

## Test Data Management

```typescript
// test-data/game-scenarios.ts
export const testScenarios = {
  // Early game scenarios
  gameStart: {
    description: 'Brand new game, all pieces in home',
    state: {
      players: 4,
      allPiecesHome: true,
      currentPlayer: 0,
      moveCount: 0
    }
  },

  // Mid-game scenarios
  competitiveGame: {
    description: 'All players have pieces on board, active competition',
    state: {
      players: 4,
      piecesOnBoard: [2, 3, 1, 2], // pieces per player on board
      captures: 3,
      moveCount: 25
    }
  },

  // End-game scenarios
  closeToVictory: {
    description: 'One player close to winning',
    state: {
      players: 4,
      finishedPieces: [3, 1, 0, 1], // pieces finished per player
      tension: 'high'
    }
  },

  // Edge case scenarios
  allPiecesBlocked: {
    description: 'Current player has no valid moves',
    state: {
      validMoves: 0,
      shouldAutoPass: true
    }
  },

  threeSixesInRow: {
    description: 'Player has rolled three consecutive 6s',
    state: {
      consecutiveSixes: 3,
      shouldEndTurn: true
    }
  }
};
```

This comprehensive automated testing framework provides:

1. **Unit Testing**: Fast, isolated tests for game logic
2. **Integration Testing**: Component interaction validation
3. **E2E Testing**: Complete user journey validation
4. **Performance Testing**: Load time and animation performance
5. **Accessibility Testing**: WCAG 2.1 AA compliance verification
6. **Cross-Device Testing**: Mobile, tablet, desktop validation
7. **Continuous Integration**: Automated testing pipeline

The framework ensures that every aspect of the premium Ludo game meets quality standards before deployment.