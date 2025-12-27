# Ludo Frontend

A premium, elegant Ludo game built with React, TypeScript, and modern web technologies.

## Features

- **Premium Design**: Elegant, minimalist interface designed for adults
- **Smooth Animations**: 60fps animations powered by Framer Motion
- **Accessibility**: WCAG 2.1 AA compliant with keyboard navigation and screen reader support
- **Mobile Responsive**: Optimized for mobile, tablet, and desktop devices
- **Local Multiplayer**: Support for 2-4 players on a single device
- **Audio Feedback**: Subtle sound effects with Tone.js
- **Performance Optimized**: Built for fast loading and smooth gameplay
- **Type-Safe**: Full TypeScript implementation with strict type checking

## Tech Stack

- **React 18** - Modern React with hooks and concurrent features
- **TypeScript** - Full type safety throughout the application
- **Vite** - Fast build tool and development server
- **Zustand** - Lightweight state management with persistence
- **Framer Motion** - Smooth animations and transitions
- **Tailwind CSS** - Utility-first styling with custom game theme
- **Tone.js** - Web Audio API for sound effects
- **React Query** - Server state management and caching
- **React Router** - Client-side routing

## Getting Started

### Prerequisites

- Node.js 18+
- npm or yarn

### Installation

1. Clone the repository and navigate to the frontend directory:
```bash
cd src/frontend
```

2. Install dependencies:
```bash
npm install
```

3. Copy environment variables:
```bash
cp .env.example .env
```

4. Start the development server:
```bash
npm run dev
```

The application will be available at `http://localhost:3000`.

### Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm test` - Run tests with Vitest
- `npm run test:ui` - Run tests with UI
- `npm run test:coverage` - Generate test coverage report
- `npm run lint` - Run ESLint
- `npm run lint:fix` - Fix ESLint issues
- `npm run type-check` - Run TypeScript type checking
- `npm run format` - Format code with Prettier

## Project Structure

```
src/
├── components/           # React components
│   ├── ui/              # Reusable UI components
│   └── game/            # Game-specific components
├── hooks/               # Custom React hooks
├── lib/                 # Utility functions and API clients
├── pages/               # Page components
├── stores/              # Zustand stores
├── types/               # TypeScript type definitions
└── test/                # Test utilities and setup

tests/
└── frontend/            # Frontend tests
    ├── components/      # Component tests
    └── stores/          # Store tests
```

## Architecture

### State Management

The app uses Zustand for state management with the following stores:

- **Game Store**: Manages game state, players, moves, and game logic
- **UI State**: Handles modals, loading states, and user interface state
- **Audio State**: Manages sound settings and audio playback

### Component Architecture

Components are organized into two main categories:

1. **UI Components** (`src/components/ui/`):
   - Reusable, generic components (Button, Input, Card, Modal)
   - Styled with Tailwind CSS
   - Fully accessible with ARIA attributes

2. **Game Components** (`src/components/game/`):
   - Game-specific components (GameBoard, Dice, GamePiece)
   - Integrated with game state and logic
   - Animated with Framer Motion

### Performance

The application is optimized for performance with:

- Code splitting and lazy loading
- Performance monitoring hooks
- Adaptive quality based on device capabilities
- Bundle optimization with Vite
- Efficient re-rendering with proper React patterns

### Accessibility

Full accessibility support includes:

- WCAG 2.1 AA compliance
- Keyboard navigation
- Screen reader support
- High contrast mode support
- Proper ARIA labels and roles
- Touch target sizing (minimum 44px)

## Game Features

### Local Multiplayer

- Support for 2-4 players on a single device
- Turn-based gameplay with clear visual indicators
- Player setup with customizable names and colors

### Game Rules

- Complete implementation of classic Ludo rules
- Move validation and automatic rule enforcement
- Win condition detection
- Turn management with six-roll mechanics

### Audio System

- Contextual sound effects for game actions
- Dice roll, piece movement, and capture sounds
- Victory fanfare and turn notifications
- User-controllable volume and mute options

### Responsive Design

- Mobile-first design approach
- Adaptive layouts for different screen sizes
- Touch-optimized controls for mobile devices
- Desktop-specific features (floating controls, extended UI)

## Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```env
# API Configuration
VITE_API_URL=http://localhost:8000

# Feature Flags
VITE_ENABLE_PERFORMANCE_MONITORING=true
VITE_ENABLE_AUDIO=true

# Development
VITE_ENABLE_DEBUG=true
```

### Build Configuration

The build is configured for optimal performance:

- Bundle splitting for vendor and UI code
- Tree shaking for unused code elimination
- Minification with esbuild
- Asset optimization

## Testing

### Test Setup

Tests use Vitest with Testing Library for React components:

```bash
# Run all tests
npm test

# Run tests in watch mode
npm run test:watch

# Generate coverage report
npm run test:coverage
```

### Test Structure

- **Component Tests**: Test UI components in isolation
- **Store Tests**: Test state management logic
- **Integration Tests**: Test component interaction with stores
- **Accessibility Tests**: Verify WCAG compliance

## Deployment

### Production Build

1. Build the application:
```bash
npm run build
```

2. The `dist/` directory contains the production-ready files

### Vercel Deployment

The app is optimized for Vercel deployment:

1. Connect your repository to Vercel
2. Configure environment variables in Vercel dashboard
3. Deploy automatically on every push to main

### Performance Monitoring

The app includes built-in performance monitoring:

- FPS monitoring for animation performance
- Memory usage tracking
- Load time measurement
- Adaptive quality adjustment

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

Modern browsers only - no IE support.

## Contributing

### Development Workflow

1. Create a feature branch
2. Make changes with proper TypeScript types
3. Add tests for new functionality
4. Ensure accessibility compliance
5. Run linting and type checking
6. Submit pull request

### Code Style

- Use TypeScript strict mode
- Follow Prettier formatting rules
- Use ESLint recommended rules
- Write meaningful component and function names
- Add JSDoc comments for complex functions

### Performance Guidelines

- Keep components small and focused
- Use React.memo() for expensive components
- Implement proper loading states
- Optimize images and assets
- Monitor bundle size

## License

This project is part of the premium Ludo game system.