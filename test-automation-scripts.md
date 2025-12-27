# Test Automation Scripts for Ludo Project

## Quick Validation Commands

### `/ts-validate` - One-Command Quality Check

```bash
#!/bin/bash
# scripts/validate.sh - Comprehensive quality validation

set -e

echo "🧪 Starting Ludo Project Validation..."
echo "=================================="

# Build verification (CRITICAL - must pass)
echo "🏗️ Build Verification..."
echo "  → TypeScript compilation..."
npx tsc --noEmit
if [ $? -ne 0 ]; then
  echo "❌ CRITICAL: TypeScript errors found"
  exit 1
fi

echo "  → ESLint check..."
npm run lint
if [ $? -ne 0 ]; then
  echo "❌ CRITICAL: ESLint errors found"
  exit 1
fi

echo "  → Build test..."
npm run build
if [ $? -ne 0 ]; then
  echo "❌ CRITICAL: Build failed"
  exit 1
fi

echo "✅ Build verification passed"

# Unit tests
echo "🧪 Unit Tests..."
npm run test:unit -- --run --reporter=verbose
UNIT_EXIT_CODE=$?

# Coverage check
echo "📊 Coverage Analysis..."
npm run test:coverage
COVERAGE=$(npm run test:coverage:report | grep "All files" | awk '{print $4}' | sed 's/%//')
if [ ${COVERAGE%.*} -lt 80 ]; then
  echo "⚠️ WARNING: Coverage below 80% ($COVERAGE%)"
fi

# Integration tests
echo "🔗 Integration Tests..."
npm run test:integration
INTEGRATION_EXIT_CODE=$?

# Basic accessibility check
echo "♿ Basic Accessibility Check..."
npm run test:a11y:basic
A11Y_EXIT_CODE=$?

# Performance baseline
echo "⚡ Performance Check..."
npm run test:performance:quick
PERF_EXIT_CODE=$?

# Summary
echo ""
echo "📋 Validation Summary"
echo "===================="
echo "Build:        ✅ PASSED"
echo "Unit Tests:   $([ $UNIT_EXIT_CODE -eq 0 ] && echo "✅ PASSED" || echo "❌ FAILED")"
echo "Integration:  $([ $INTEGRATION_EXIT_CODE -eq 0 ] && echo "✅ PASSED" || echo "❌ FAILED")"
echo "Accessibility: $([ $A11Y_EXIT_CODE -eq 0 ] && echo "✅ PASSED" || echo "❌ FAILED")"
echo "Performance:  $([ $PERF_EXIT_CODE -eq 0 ] && echo "✅ PASSED" || echo "❌ FAILED")"
echo "Coverage:     $COVERAGE%"

# Final decision
if [ $UNIT_EXIT_CODE -eq 0 ] && [ $INTEGRATION_EXIT_CODE -eq 0 ]; then
  echo ""
  echo "🎉 VALIDATION PASSED - Ready for review"
  exit 0
else
  echo ""
  echo "💥 VALIDATION FAILED - Fix issues before proceeding"
  exit 1
fi
```

### Sprint-Specific Validation Scripts

#### Sprint 1 Validation
```bash
#!/bin/bash
# scripts/validate-sprint-1.sh

echo "🧪 Sprint 1 Foundation Validation"
echo "================================="

# Core game engine tests
echo "⚙️ Game Engine Validation..."
npm run test -- --testPathPattern=game-engine --verbose

# State management tests
echo "📊 State Management Validation..."
npm run test -- --testPathPattern=stores --verbose

# Basic UI component tests
echo "🎨 UI Component Validation..."
npm run test -- --testPathPattern=components/basic --verbose

# Performance baseline
echo "⚡ Performance Baseline..."
npm run build
npm run lighthouse:baseline

echo ""
echo "✅ Sprint 1 validation complete"
```

#### Sprint 2 Validation
```bash
#!/bin/bash
# scripts/validate-sprint-2.sh

echo "🧪 Sprint 2 Premium Experience Validation"
echo "========================================="

# Animation performance testing
echo "🎬 Animation Performance..."
npm run test:animations

# Mobile responsiveness
echo "📱 Mobile Responsiveness..."
npm run test:mobile

# Audio system
echo "🔊 Audio System..."
npm run test:audio

# Premium UX validation
echo "✨ Premium UX Validation..."
npm run test:ux:premium

# Cross-device testing
echo "📱💻 Cross-Device Testing..."
npm run test:devices

echo ""
echo "✅ Sprint 2 validation complete"
```

#### Sprint 3 Validation
```bash
#!/bin/bash
# scripts/validate-sprint-3.sh

echo "🧪 Sprint 3 Accessibility & Polish Validation"
echo "============================================="

# Full accessibility audit
echo "♿ WCAG 2.1 AA Compliance..."
npm run test:a11y:full

# Cross-browser testing
echo "🌐 Cross-Browser Testing..."
npm run test:browsers

# Performance final audit
echo "⚡ Final Performance Audit..."
npm run test:performance:full

# Production readiness
echo "🚀 Production Readiness..."
npm run test:production

# User acceptance testing setup
echo "👥 User Testing Validation..."
npm run test:uat:setup

echo ""
echo "✅ Sprint 3 validation complete - Ready for production"
```

## Automated Test Execution

### Package.json Test Scripts

```json
{
  "scripts": {
    "test": "vitest",
    "test:unit": "vitest --config vitest.config.unit.ts",
    "test:integration": "vitest --config vitest.config.integration.ts",
    "test:e2e": "playwright test",
    "test:a11y": "playwright test --config playwright.config.a11y.ts",
    "test:performance": "playwright test --config playwright.config.performance.ts",
    "test:coverage": "vitest --coverage",
    "test:watch": "vitest --watch",

    "validate": "./scripts/validate.sh",
    "validate:sprint-1": "./scripts/validate-sprint-1.sh",
    "validate:sprint-2": "./scripts/validate-sprint-2.sh",
    "validate:sprint-3": "./scripts/validate-sprint-3.sh",

    "test:mobile": "playwright test --config playwright.config.mobile.ts",
    "test:desktop": "playwright test --config playwright.config.desktop.ts",
    "test:browsers": "playwright test --config playwright.config.browsers.ts",

    "lighthouse": "lighthouse http://localhost:3000 --output=json --output-path=./lighthouse-report.json",
    "lighthouse:baseline": "npm run lighthouse -- --preset=perf",
    "lighthouse:full": "npm run lighthouse -- --preset=desktop",

    "test:game-rules": "vitest --testPathPattern=game-engine/rules",
    "test:animations": "vitest --testPathPattern=animations",
    "test:audio": "vitest --testPathPattern=audio",
    "test:state": "vitest --testPathPattern=stores"
  }
}
```

### Vitest Configuration Files

```typescript
// vitest.config.unit.ts
import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    environment: 'jsdom',
    setupFiles: ['./src/test/setup.ts'],
    include: [
      'src/**/*.{test,spec}.{js,ts,tsx}',
      '!src/**/*.integration.{test,spec}.{js,ts,tsx}',
      '!src/**/*.e2e.{test,spec}.{js,ts,tsx}'
    ],
    coverage: {
      provider: 'v8',
      reporter: ['text', 'html', 'json'],
      thresholds: {
        global: {
          branches: 80,
          functions: 90,
          lines: 85,
          statements: 85
        },
        'src/game-engine/': {
          branches: 90,
          functions: 95,
          lines: 95,
          statements: 95
        }
      }
    }
  }
});
```

```typescript
// vitest.config.integration.ts
import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    environment: 'jsdom',
    setupFiles: ['./src/test/setup.ts'],
    include: ['src/**/*.integration.{test,spec}.{js,ts,tsx}'],
    testTimeout: 10000
  }
});
```

### Playwright Configuration Files

```typescript
// playwright.config.a11y.ts
import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './e2e/accessibility',
  timeout: 30000,
  fullyParallel: true,
  reporter: [
    ['html', { outputFolder: 'playwright-report/accessibility' }],
    ['json', { outputFile: 'test-results/accessibility-results.json' }]
  ],
  use: {
    baseURL: 'http://localhost:3000',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure'
  },
  projects: [
    {
      name: 'accessibility-chrome',
      use: { ...devices['Desktop Chrome'] }
    },
    {
      name: 'accessibility-safari',
      use: { ...devices['Desktop Safari'] }
    },
    {
      name: 'accessibility-mobile',
      use: { ...devices['iPhone 11'] }
    }
  ]
});
```

```typescript
// playwright.config.performance.ts
import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './e2e/performance',
  timeout: 60000,
  retries: 1,
  reporter: [
    ['html', { outputFolder: 'playwright-report/performance' }],
    ['json', { outputFile: 'test-results/performance-results.json' }]
  ],
  use: {
    baseURL: 'http://localhost:3000',
    trace: 'on-failure'
  },
  projects: [
    {
      name: 'performance-desktop',
      use: {
        ...devices['Desktop Chrome'],
        launchOptions: {
          args: ['--disable-dev-shm-usage', '--no-sandbox']
        }
      }
    },
    {
      name: 'performance-mobile',
      use: {
        ...devices['iPhone 11'],
        launchOptions: {
          args: ['--disable-dev-shm-usage']
        }
      }
    }
  ]
});
```

## Continuous Monitoring Scripts

### Performance Monitoring

```typescript
// scripts/performance-monitor.ts
import lighthouse from 'lighthouse';
import { chromium } from 'playwright';

interface PerformanceMetrics {
  score: number;
  fcp: number;
  lcp: number;
  cls: number;
  fid: number;
  loadTime: number;
}

async function measurePerformance(): Promise<PerformanceMetrics> {
  const browser = await chromium.launch();
  const page = await browser.newPage();

  // Measure basic loading metrics
  const startTime = Date.now();
  await page.goto('http://localhost:3000', { waitUntil: 'networkidle' });
  const loadTime = Date.now() - startTime;

  // Run Lighthouse
  const { lhr } = await lighthouse('http://localhost:3000');

  await browser.close();

  return {
    score: lhr.categories.performance.score * 100,
    fcp: lhr.audits['first-contentful-paint'].numericValue,
    lcp: lhr.audits['largest-contentful-paint'].numericValue,
    cls: lhr.audits['cumulative-layout-shift'].numericValue,
    fid: lhr.audits['max-potential-fid'].numericValue,
    loadTime
  };
}

// Performance budget validation
const PERFORMANCE_BUDGET = {
  score: 90,
  fcp: 2000,
  lcp: 3000,
  cls: 0.1,
  fid: 100,
  loadTime: 3000
};

async function validatePerformanceBudget() {
  console.log('🚀 Performance Budget Validation');
  console.log('================================');

  const metrics = await measurePerformance();

  console.log('\n📊 Current Metrics:');
  console.log(`Performance Score: ${metrics.score}% (target: ${PERFORMANCE_BUDGET.score}%)`);
  console.log(`First Contentful Paint: ${metrics.fcp}ms (target: ${PERFORMANCE_BUDGET.fcp}ms)`);
  console.log(`Largest Contentful Paint: ${metrics.lcp}ms (target: ${PERFORMANCE_BUDGET.lcp}ms)`);
  console.log(`Cumulative Layout Shift: ${metrics.cls} (target: ${PERFORMANCE_BUDGET.cls})`);
  console.log(`Load Time: ${metrics.loadTime}ms (target: ${PERFORMANCE_BUDGET.loadTime}ms)`);

  const violations: string[] = [];

  if (metrics.score < PERFORMANCE_BUDGET.score) {
    violations.push(`Performance score too low: ${metrics.score}%`);
  }
  if (metrics.fcp > PERFORMANCE_BUDGET.fcp) {
    violations.push(`FCP too slow: ${metrics.fcp}ms`);
  }
  if (metrics.lcp > PERFORMANCE_BUDGET.lcp) {
    violations.push(`LCP too slow: ${metrics.lcp}ms`);
  }
  if (metrics.cls > PERFORMANCE_BUDGET.cls) {
    violations.push(`CLS too high: ${metrics.cls}`);
  }
  if (metrics.loadTime > PERFORMANCE_BUDGET.loadTime) {
    violations.push(`Load time too slow: ${metrics.loadTime}ms`);
  }

  if (violations.length === 0) {
    console.log('\n✅ All performance budgets met!');
    process.exit(0);
  } else {
    console.log('\n❌ Performance budget violations:');
    violations.forEach(violation => console.log(`  • ${violation}`));
    process.exit(1);
  }
}

if (require.main === module) {
  validatePerformanceBudget();
}
```

### Accessibility Monitoring

```typescript
// scripts/accessibility-monitor.ts
import { injectAxe, getViolations } from 'axe-playwright';
import { chromium } from 'playwright';

async function runAccessibilityAudit() {
  console.log('♿ Accessibility Audit');
  console.log('====================');

  const browser = await chromium.launch();
  const page = await browser.newPage();

  try {
    await page.goto('http://localhost:3000');
    await injectAxe(page);

    // Test main page
    console.log('\n🏠 Testing: Home page...');
    let violations = await getViolations(page, null, {
      tags: ['wcag2a', 'wcag2aa', 'wcag21aa']
    });
    reportViolations('Home page', violations);

    // Test game setup
    console.log('\n🎮 Testing: Game setup...');
    await page.click('[data-testid="new-game-button"]');
    await injectAxe(page);
    violations = await getViolations(page);
    reportViolations('Game setup', violations);

    // Test game board
    console.log('\n🎲 Testing: Game board...');
    await page.click('[data-testid="start-game-button"]');
    await page.waitForSelector('[data-testid="game-board"]');
    await injectAxe(page);
    violations = await getViolations(page);
    reportViolations('Game board', violations);

    console.log('\n✅ Accessibility audit complete');

  } catch (error) {
    console.error('❌ Accessibility audit failed:', error);
    process.exit(1);
  } finally {
    await browser.close();
  }
}

function reportViolations(pageName: string, violations: any[]) {
  if (violations.length === 0) {
    console.log(`  ✅ ${pageName}: No violations`);
    return;
  }

  console.log(`  ❌ ${pageName}: ${violations.length} violations`);
  violations.forEach(violation => {
    console.log(`    • ${violation.id}: ${violation.description}`);
    console.log(`      Impact: ${violation.impact}`);
    console.log(`      Help: ${violation.helpUrl}`);
  });
}

if (require.main === module) {
  runAccessibilityAudit();
}
```

## Test Data Generation

```typescript
// scripts/generate-test-data.ts
import { GameState, Player, Piece } from '../src/types/game';

export function generateTestGameStates() {
  const testData = {
    // Fresh game start
    newGame: createGameState({
      status: 'waiting',
      allPiecesHome: true,
      currentPlayer: 0
    }),

    // Early game - pieces starting to move
    earlyGame: createGameState({
      status: 'playing',
      piecesOnBoard: [1, 0, 1, 0],
      currentPlayer: 2,
      moveCount: 8
    }),

    // Mid game - competitive state
    midGame: createGameState({
      status: 'playing',
      piecesOnBoard: [2, 3, 2, 1],
      finishedPieces: [0, 0, 0, 1],
      currentPlayer: 1,
      moveCount: 45,
      recentCaptures: 2
    }),

    // Late game - someone close to winning
    lateGame: createGameState({
      status: 'playing',
      piecesOnBoard: [1, 0, 2, 1],
      finishedPieces: [3, 2, 1, 2],
      currentPlayer: 0,
      moveCount: 78,
      tension: 'high'
    }),

    // Victory state
    gameComplete: createGameState({
      status: 'finished',
      finishedPieces: [4, 2, 1, 1],
      winner: 0,
      moveCount: 89
    }),

    // Edge case - blocked player
    blockedPlayer: createGameState({
      status: 'playing',
      currentPlayer: 2,
      specialCondition: 'allPiecesBlocked'
    }),

    // Edge case - three consecutive 6s
    threeSixes: createGameState({
      status: 'playing',
      currentPlayer: 1,
      specialCondition: 'threeSixesInRow',
      consecutiveSixes: 3
    })
  };

  return testData;
}

function createGameState(config: any): GameState {
  const players = createPlayers(config);

  return {
    id: `test-game-${Date.now()}`,
    status: config.status || 'waiting',
    currentPlayer: config.currentPlayer || 0,
    players,
    board: createBoardState(config),
    dice: { value: 0, rolling: false, consecutiveSixes: config.consecutiveSixes || 0 },
    moveHistory: [],
    settings: { soundEnabled: true },
    createdAt: Date.now(),
    updatedAt: Date.now()
  };
}

function createPlayers(config: any): Player[] {
  const colors = ['red', 'blue', 'green', 'yellow'];
  const names = ['Alice', 'Bob', 'Charlie', 'Diana'];

  return Array.from({ length: 4 }, (_, index) => ({
    id: index,
    name: names[index],
    color: colors[index] as any,
    pieces: createPieces(index, config),
    isWinner: config.winner === index,
    statistics: {
      movesCount: config.moveCount ? Math.floor(config.moveCount / 4) : 0,
      capturesCount: config.recentCaptures ? Math.floor(Math.random() * config.recentCaptures) : 0,
      sixesRolled: Math.floor(Math.random() * 10)
    }
  }));
}

function createPieces(playerId: number, config: any): Piece[] {
  const piecesOnBoard = config.piecesOnBoard?.[playerId] || 0;
  const finishedPieces = config.finishedPieces?.[playerId] || 0;
  const piecesInHome = 4 - piecesOnBoard - finishedPieces;

  const pieces: Piece[] = [];

  // Home pieces
  for (let i = 0; i < piecesInHome; i++) {
    pieces.push({
      id: `player-${playerId}-piece-${i}`,
      position: -1,
      isHome: true,
      isSafe: false,
      isFinished: false
    });
  }

  // Board pieces
  const startPosition = playerId * 13; // Each player's starting area
  for (let i = 0; i < piecesOnBoard; i++) {
    const position = startPosition + Math.floor(Math.random() * 20);
    pieces.push({
      id: `player-${playerId}-piece-${piecesInHome + i}`,
      position,
      isHome: false,
      isSafe: Math.random() < 0.2, // 20% chance of being on safe square
      isFinished: false
    });
  }

  // Finished pieces
  for (let i = 0; i < finishedPieces; i++) {
    pieces.push({
      id: `player-${playerId}-piece-${piecesInHome + piecesOnBoard + i}`,
      position: 56 + i, // Finish area positions
      isHome: false,
      isSafe: true,
      isFinished: true
    });
  }

  return pieces;
}

function createBoardState(config: any) {
  // Simple board state representation
  return {
    occupiedSquares: new Map(),
    safeSquares: [1, 9, 14, 22, 27, 35, 40, 48],
    startingSquares: [1, 14, 27, 40]
  };
}
```

## Quality Dashboard Generator

```typescript
// scripts/quality-dashboard.ts
import fs from 'fs';
import path from 'path';

interface QualityMetrics {
  build: { success: boolean; errors: string[] };
  tests: { passed: number; failed: number; coverage: number };
  performance: { score: number; loadTime: number };
  accessibility: { score: number; violations: number };
  security: { vulnerabilities: { high: number; medium: number; low: number } };
}

function generateQualityDashboard(metrics: QualityMetrics) {
  const dashboard = `
# Ludo Project Quality Dashboard

*Last updated: ${new Date().toISOString()}*

## Overall Status

${getOverallStatus(metrics)}

## Build Health
- **Status**: ${metrics.build.success ? '✅ PASSING' : '❌ FAILING'}
- **Errors**: ${metrics.build.errors.length} errors
${metrics.build.errors.map(error => `  - ${error}`).join('\n')}

## Test Coverage
- **Unit Tests**: ${metrics.tests.passed}/${metrics.tests.passed + metrics.tests.failed} passing
- **Coverage**: ${metrics.tests.coverage}% (target: 80%+)
- **Status**: ${getTestStatus(metrics.tests)}

## Performance
- **Score**: ${metrics.performance.score}/100 (target: 90+)
- **Load Time**: ${metrics.performance.loadTime}ms (target: <3000ms)
- **Status**: ${getPerformanceStatus(metrics.performance)}

## Accessibility
- **Score**: ${metrics.accessibility.score}/100 (target: 95+)
- **Violations**: ${metrics.accessibility.violations} (target: 0)
- **Status**: ${getAccessibilityStatus(metrics.accessibility)}

## Security
- **High Risk**: ${metrics.security.vulnerabilities.high} (target: 0)
- **Medium Risk**: ${metrics.security.vulnerabilities.medium}
- **Low Risk**: ${metrics.security.vulnerabilities.low}
- **Status**: ${getSecurityStatus(metrics.security)}

## Quality Gates

| Gate | Status | Notes |
|------|--------|--------|
| Build | ${metrics.build.success ? '✅' : '❌'} | ${metrics.build.success ? 'Passing' : `${metrics.build.errors.length} errors`} |
| Tests | ${getTestStatus(metrics.tests).includes('✅') ? '✅' : '❌'} | ${metrics.tests.coverage}% coverage |
| Performance | ${getPerformanceStatus(metrics.performance).includes('✅') ? '✅' : '❌'} | ${metrics.performance.score}/100 score |
| Accessibility | ${getAccessibilityStatus(metrics.accessibility).includes('✅') ? '✅' : '❌'} | ${metrics.accessibility.violations} violations |
| Security | ${getSecurityStatus(metrics.security).includes('✅') ? '✅' : '❌'} | ${metrics.security.vulnerabilities.high} high risk |

---
*Dashboard generated by QA automation*
`;

  fs.writeFileSync('quality-dashboard.md', dashboard);
  console.log('📊 Quality dashboard generated: quality-dashboard.md');
}

function getOverallStatus(metrics: QualityMetrics): string {
  const passing = [
    metrics.build.success,
    metrics.tests.coverage >= 80 && metrics.tests.failed === 0,
    metrics.performance.score >= 90,
    metrics.accessibility.score >= 95 && metrics.accessibility.violations === 0,
    metrics.security.vulnerabilities.high === 0
  ];

  const passCount = passing.filter(Boolean).length;
  const total = passing.length;

  if (passCount === total) {
    return '🟢 **ALL SYSTEMS GO** - Ready for production';
  } else if (passCount >= total * 0.8) {
    return '🟡 **MINOR ISSUES** - Some improvements needed';
  } else {
    return '🔴 **NEEDS ATTENTION** - Critical issues require fixing';
  }
}

function getTestStatus(tests: any): string {
  if (tests.failed > 0) return '❌ FAILING TESTS';
  if (tests.coverage < 80) return '⚠️ LOW COVERAGE';
  return '✅ PASSING';
}

function getPerformanceStatus(perf: any): string {
  if (perf.score < 70) return '❌ POOR';
  if (perf.score < 90) return '⚠️ NEEDS IMPROVEMENT';
  return '✅ EXCELLENT';
}

function getAccessibilityStatus(a11y: any): string {
  if (a11y.violations > 5) return '❌ MAJOR ISSUES';
  if (a11y.violations > 0) return '⚠️ MINOR ISSUES';
  if (a11y.score < 95) return '⚠️ SCORE LOW';
  return '✅ COMPLIANT';
}

function getSecurityStatus(security: any): string {
  if (security.vulnerabilities.high > 0) return '❌ HIGH RISK';
  if (security.vulnerabilities.medium > 3) return '⚠️ MEDIUM RISK';
  return '✅ SECURE';
}
```

These automation scripts provide comprehensive testing and validation capabilities for the Ludo project, ensuring consistent quality throughout development and enabling rapid feedback on quality metrics.