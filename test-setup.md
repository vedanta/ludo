# Ludo Project Test Environment Setup

## Test Framework Configuration

### Unit Testing - Vitest + React Testing Library
```bash
npm install -D vitest @testing-library/react @testing-library/jest-dom @testing-library/user-event
```

### E2E Testing - Playwright
```bash
npm install -D @playwright/test
```

### Accessibility Testing - axe-core
```bash
npm install -D @axe-core/react @axe-core/playwright
```

### Performance Testing
```bash
npm install -D lighthouse @lighthouse-config/default
```

## Test Environment Targets

### Browser Matrix
| Browser | Version | Priority | Notes |
|---------|---------|----------|-------|
| Chrome | Latest | P0 | Primary development browser |
| Safari | Latest | P0 | iOS primary browser |
| Firefox | Latest | P1 | Desktop alternative |
| Edge | Latest | P1 | Windows default |
| Safari iOS | 14+ | P0 | Mobile primary |
| Chrome Android | Latest | P0 | Android primary |

### Device Matrix
| Device Type | Screen Size | Priority | Test Focus |
|-------------|-------------|----------|------------|
| iPhone 11 | 414x896 | P0 | Touch interactions, performance |
| iPad Air | 820x1180 | P0 | Tablet layout, larger touch targets |
| Desktop | 1920x1080 | P0 | Mouse interactions, full features |
| Small Mobile | 320x568 | P1 | Minimum viable layout |
| Large Desktop | 2560x1440 | P1 | High-resolution scaling |

### Performance Test Targets
| Metric | Target | Measurement |
|--------|--------|-------------|
| Initial Load | <3s | Lighthouse |
| Animation FPS | 60fps | Chrome DevTools |
| Memory Usage | <100MB | DevTools Memory tab |
| Bundle Size | <1MB | Webpack Bundle Analyzer |

## Test Data Setup

### Game State Test Data
```typescript
export const testGameStates = {
  initialGame: {
    id: 'test-game-1',
    status: 'waiting',
    players: [
      { id: 1, name: 'Player 1', color: 'red', pieces: [...] },
      { id: 2, name: 'Player 2', color: 'blue', pieces: [...] }
    ]
  },
  midGame: {
    // Game in progress with pieces on board
  },
  nearWin: {
    // Player close to victory
  },
  gameComplete: {
    // Finished game state
  }
};
```

### Test Users
```typescript
export const testUsers = {
  family: { players: 4, names: ['Mom', 'Dad', 'Alice', 'Bob'] },
  friends: { players: 3, names: ['Alex', 'Jordan', 'Casey'] },
  couple: { players: 2, names: ['Player 1', 'Player 2'] }
};
```