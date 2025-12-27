import React from 'react'
import { Routes, Route, Navigate, useLocation, useSearchParams } from 'react-router-dom'
import { AnimatePresence } from 'framer-motion'
import { QueryErrorResetBoundary } from '@tanstack/react-query'
import { ErrorBoundary } from 'react-error-boundary'
import { useGameStore } from '@/stores/gameStore'
import { storage } from '@/lib/storage'
import { checkApiHealth } from '@/lib/api'
import { HomePage, GamePage, SettingsPage } from '@/pages'
import { Layout, LoadingLayout, ErrorLayout } from '@/components/layout'
import { TutorialModal } from '@/components/game/TutorialModal'
import { InstallPrompt, IOSInstallInstructions, useIOSInstallPrompt } from '@/components/pwa/InstallPrompt'

// Error fallback component
const ErrorFallback: React.FC<{
  error: Error
  resetErrorBoundary: () => void
}> = ({ error, resetErrorBoundary }) => {
  return (
    <ErrorLayout
      error={error}
      onRetry={resetErrorBoundary}
      onHome={() => window.location.href = '/'}
    />
  )
}

// Main App component
function App() {
  const { game, setOfflineMode, loadSavedGame } = useGameStore()
  const location = useLocation()
  const [searchParams] = useSearchParams()
  const [isAppReady, setIsAppReady] = React.useState(false)
  const [showTutorial, setShowTutorial] = React.useState(false)
  const { showIOSPrompt, dismissIOSPrompt } = useIOSInstallPrompt()

  // Initialize app and check API health
  React.useEffect(() => {
    const initializeApp = async () => {
      try {
        // Register service worker
        if ('serviceWorker' in navigator && process.env.NODE_ENV === 'production') {
          try {
            const registration = await navigator.serviceWorker.register('/sw.js')
            console.log('Service Worker registered successfully:', registration)

            // Listen for service worker updates
            registration.addEventListener('updatefound', () => {
              const newWorker = registration.installing
              if (newWorker) {
                newWorker.addEventListener('statechange', () => {
                  if (newWorker.state === 'installed' && navigator.serviceWorker.controller) {
                    // New content is available, show update prompt
                    if (confirm('New version available! Reload to update?')) {
                      newWorker.postMessage({ type: 'SKIP_WAITING' })
                      window.location.reload()
                    }
                  }
                })
              }
            })
          } catch (error) {
            console.warn('Service Worker registration failed:', error)
          }
        }

        // Check if API is available
        const isApiHealthy = await checkApiHealth()
        setOfflineMode(!isApiHealthy)

        if (!isApiHealthy) {
          console.warn('API not available, enabling offline mode')
        }

        // Load user preferences
        const preferences = storage.loadPreferences()

        // Check if should show tutorial
        const action = searchParams.get('action')
        if (!preferences.seenTutorial || action === 'tutorial') {
          setShowTutorial(true)
        }

        // Try to load saved game
        const hasLoadedGame = await loadSavedGame()

        // Handle deep link actions
        if (action === 'new-game') {
          // Clear any existing game and go to new game setup
          useGameStore.getState().resetGame()
        } else if (action === 'resume' && !hasLoadedGame) {
          // If resume requested but no saved game, go to home
          window.history.replaceState(null, '', '/')
        }

        // Simulate startup delay for smooth experience
        await new Promise(resolve => setTimeout(resolve, 500))

        setIsAppReady(true)
      } catch (error) {
        console.error('App initialization failed:', error)
        // Continue with offline mode
        setOfflineMode(true)
        setIsAppReady(true)
      }
    }

    initializeApp()
  }, [setOfflineMode, loadSavedGame, searchParams])

  // Handle browser back/forward navigation
  React.useEffect(() => {
    const handlePopState = () => {
      // Ensure proper navigation handling
      const { game } = useGameStore.getState()

      // If navigating away from game page, save current game
      if (game && game.status === 'playing') {
        useGameStore.getState().saveCurrentGame()
      }
    }

    window.addEventListener('popstate', handlePopState)
    return () => window.removeEventListener('popstate', handlePopState)
  }, [])

  // Prevent accidental page refresh during games
  React.useEffect(() => {
    const handleBeforeUnload = (event: BeforeUnloadEvent) => {
      if (game && game.status === 'playing') {
        const message = 'Game in progress. Are you sure you want to leave?'
        event.preventDefault()
        event.returnValue = message
        return message
      }
    }

    window.addEventListener('beforeunload', handleBeforeUnload)
    return () => window.removeEventListener('beforeunload', handleBeforeUnload)
  }, [game])

  // Auto-save game state periodically
  React.useEffect(() => {
    if (!game || game.status !== 'playing') return

    const saveInterval = setInterval(() => {
      useGameStore.getState().saveCurrentGame()
    }, 30000) // Save every 30 seconds

    return () => clearInterval(saveInterval)
  }, [game])

  // Handle tutorial completion
  const handleTutorialComplete = () => {
    const preferences = storage.loadPreferences()
    storage.savePreferences({
      ...preferences,
      seenTutorial: true,
    })
    setShowTutorial(false)
  }

  // Handle PWA installation
  const handleInstallComplete = () => {
    console.log('PWA installed successfully')
    // Could show success message or analytics
  }

  // Keyboard shortcuts
  React.useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      // Global keyboard shortcuts
      if (event.ctrlKey || event.metaKey) {
        switch (event.key.toLowerCase()) {
          case 'n':
            // Ctrl/Cmd + N: New game
            if (location.pathname === '/') {
              event.preventDefault()
              // Trigger new game modal
            }
            break
          case 'r':
            // Ctrl/Cmd + R: Resume game (prevent default browser refresh)
            if (game && game.status === 'playing') {
              event.preventDefault()
              // Game is already running
            }
            break
        }
      }

      // ESC key handling
      if (event.key === 'Escape') {
        // Close modals/menus
        const { toggleSettings, toggleGameMenu, showSettings, showGameMenu } = useGameStore.getState()
        if (showSettings) toggleSettings()
        if (showGameMenu) toggleGameMenu()
        if (showTutorial) setShowTutorial(false)
      }
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [location.pathname, game, showTutorial])

  // Show loading screen while app initializes
  if (!isAppReady) {
    return (
      <LoadingLayout
        message="Setting up your premium gaming experience..."
        showProgress={true}
        progress={75}
      />
    )
  }

  return (
    <QueryErrorResetBoundary>
      {({ reset }) => (
        <ErrorBoundary
          FallbackComponent={ErrorFallback}
          onReset={reset}
          onError={(error) => {
            console.error('Application error:', error)
            // In production, send error to monitoring service
            if (process.env.NODE_ENV === 'production') {
              // sendErrorToMonitoring(error)
            }
          }}
        >
          <Layout>
            <AnimatePresence mode="wait">
              <Routes location={location} key={location.pathname}>
                {/* Home page */}
                <Route path="/" element={<HomePage />} />

                {/* Game page - only accessible if game exists */}
                <Route
                  path="/game"
                  element={
                    game ? <GamePage /> : <Navigate to="/" replace />
                  }
                />

                {/* Settings page */}
                <Route path="/settings" element={<SettingsPage />} />

                {/* Catch all - redirect to home */}
                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </AnimatePresence>

            {/* Tutorial Modal */}
            <TutorialModal
              isOpen={showTutorial}
              onClose={() => setShowTutorial(false)}
              onComplete={handleTutorialComplete}
            />

            {/* PWA Install Prompts */}
            <InstallPrompt />
            <IOSInstallInstructions
              isVisible={showIOSPrompt}
              onDismiss={dismissIOSPrompt}
            />
          </Layout>
        </ErrorBoundary>
      )}
    </QueryErrorResetBoundary>
  )
}

export default App