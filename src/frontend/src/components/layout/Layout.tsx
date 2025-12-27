import React from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useGameStore } from '@/stores/gameStore'
import { useGameAudio } from '@/hooks/useAudio'
import { PerformanceMonitor } from '@/hooks/usePerformance'
import { cn, getDeviceType } from '@/lib/utils'

interface LayoutProps {
  children: React.ReactNode
  className?: string
  showPerformanceMonitor?: boolean
}

export const Layout: React.FC<LayoutProps> = ({
  children,
  className,
  showPerformanceMonitor = process.env.NODE_ENV === 'development',
}) => {
  const { error, setError } = useGameStore()

  // Initialize audio system
  useGameAudio()

  const [deviceType] = React.useState(() => getDeviceType())

  // Handle global key presses
  React.useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      // ESC key closes modals/menus
      if (event.key === 'Escape') {
        // This would trigger modal closes in a more complete implementation
        console.log('Escape pressed')
      }

      // Prevent default browser shortcuts during gameplay
      if ((event.ctrlKey || event.metaKey) && ['r', 'w', 't'].includes(event.key)) {
        // Allow these shortcuts only in development
        if (process.env.NODE_ENV === 'production') {
          event.preventDefault()
        }
      }
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [])

  // Error toast notification
  const ErrorToast: React.FC = () => {
    if (!error) return null

    return (
      <motion.div
        className="fixed top-4 right-4 z-50 max-w-sm"
        initial={{ opacity: 0, x: 100, scale: 0.9 }}
        animate={{ opacity: 1, x: 0, scale: 1 }}
        exit={{ opacity: 0, x: 100, scale: 0.9 }}
        transition={{ duration: 0.3, ease: 'easeOut' }}
      >
        <div className="bg-red-50 border border-red-200 rounded-lg shadow-lg p-4">
          <div className="flex items-start">
            <div className="flex-shrink-0">
              <svg
                className="h-5 w-5 text-red-400"
                viewBox="0 0 20 20"
                fill="currentColor"
                aria-hidden="true"
              >
                <path
                  fillRule="evenodd"
                  d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.28 7.22a.75.75 0 00-1.06 1.06L8.94 10l-1.72 1.72a.75.75 0 101.06 1.06L10 11.06l1.72 1.72a.75.75 0 101.06-1.06L11.06 10l1.72-1.72a.75.75 0 00-1.06-1.06L10 8.94 8.28 7.22z"
                  clipRule="evenodd"
                />
              </svg>
            </div>
            <div className="ml-3 flex-1">
              <h3 className="text-sm font-medium text-red-800">
                Error
              </h3>
              <p className="mt-1 text-sm text-red-700">
                {error}
              </p>
            </div>
            <div className="ml-4 flex-shrink-0">
              <button
                type="button"
                className="inline-flex text-red-400 hover:text-red-600 focus:outline-none focus:ring-2 focus:ring-red-500 focus:ring-offset-2 focus:ring-offset-red-50 rounded-md"
                onClick={() => setError(null)}
              >
                <span className="sr-only">Dismiss</span>
                <svg
                  className="h-4 w-4"
                  viewBox="0 0 20 20"
                  fill="currentColor"
                  aria-hidden="true"
                >
                  <path
                    d="M6.28 5.22a.75.75 0 00-1.06 1.06L8.94 10l-3.72 3.72a.75.75 0 101.06 1.06L10 11.06l3.72 3.72a.75.75 0 101.06-1.06L11.06 10l3.72-3.72a.75.75 0 00-1.06-1.06L10 8.94 6.28 5.22z"
                  />
                </svg>
              </button>
            </div>
          </div>
        </div>
      </motion.div>
    )
  }

  return (
    <div
      className={cn(
        'min-h-screen bg-gray-50 text-gray-900',
        deviceType === 'mobile' && 'touch-manipulation',
        className
      )}
    >
      {/* Skip to main content link for accessibility */}
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4 bg-primary-600 text-white px-4 py-2 rounded-md z-50"
      >
        Skip to main content
      </a>

      {/* Main content */}
      <main id="main-content" className="relative">
        {children}
      </main>

      {/* Error notifications */}
      <AnimatePresence>
        <ErrorToast />
      </AnimatePresence>

      {/* Performance monitor (development only) */}
      {showPerformanceMonitor && (
        <PerformanceMonitor enabled={true} />
      )}

      {/* Accessibility announcements */}
      <div
        id="announcements"
        className="sr-only"
        role="status"
        aria-live="polite"
        aria-atomic="true"
      />
    </div>
  )
}

// Loading layout component
export const LoadingLayout: React.FC<{
  message?: string
  showProgress?: boolean
  progress?: number
}> = ({
  message = 'Loading...',
  showProgress = false,
  progress = 0,
}) => {
  return (
    <Layout>
      <div className="min-h-screen flex items-center justify-center p-4">
        <motion.div
          className="text-center max-w-sm w-full"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          {/* Loading spinner */}
          <motion.div
            className="w-12 h-12 border-4 border-primary-200 border-t-primary-600 rounded-full mx-auto mb-6"
            animate={{ rotate: 360 }}
            transition={{
              duration: 1,
              repeat: Infinity,
              ease: 'linear',
            }}
          />

          {/* Loading message */}
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            {message}
          </h2>

          {/* Progress bar */}
          {showProgress && (
            <div className="w-full bg-gray-200 rounded-full h-2 mb-4">
              <motion.div
                className="bg-primary-600 h-2 rounded-full"
                initial={{ width: 0 }}
                animate={{ width: `${Math.min(100, Math.max(0, progress))}%` }}
                transition={{ duration: 0.5, ease: 'easeOut' }}
              />
            </div>
          )}

          <p className="text-sm text-gray-600">
            Please wait while we set up your premium gaming experience
          </p>
        </motion.div>
      </div>
    </Layout>
  )
}

// Error boundary layout
export const ErrorLayout: React.FC<{
  error: Error
  onRetry?: () => void
  onHome?: () => void
}> = ({
  error,
  onRetry,
  onHome,
}) => {
  return (
    <Layout>
      <div className="min-h-screen flex items-center justify-center p-4">
        <motion.div
          className="text-center max-w-md w-full bg-white rounded-lg shadow-lg p-8"
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.3 }}
        >
          {/* Error icon */}
          <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-6">
            <svg
              className="w-8 h-8 text-red-600"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.732-.833-2.464 0L4.35 16.5c-.77.833.192 2.5 1.732 2.5z"
              />
            </svg>
          </div>

          <h2 className="text-2xl font-bold text-gray-900 mb-4">
            Something went wrong
          </h2>

          <p className="text-gray-600 mb-6">
            {error.message || 'An unexpected error occurred. Please try again.'}
          </p>

          <div className="space-y-3">
            {onRetry && (
              <button
                onClick={onRetry}
                className="w-full bg-primary-600 text-white py-3 px-4 rounded-lg font-medium hover:bg-primary-700 transition-colors"
              >
                Try Again
              </button>
            )}

            {onHome && (
              <button
                onClick={onHome}
                className="w-full bg-gray-200 text-gray-800 py-3 px-4 rounded-lg font-medium hover:bg-gray-300 transition-colors"
              >
                Back to Home
              </button>
            )}

            <button
              onClick={() => window.location.reload()}
              className="w-full text-gray-600 py-2 px-4 rounded-lg hover:text-gray-800 transition-colors"
            >
              Refresh Page
            </button>
          </div>

          {/* Error details (development only) */}
          {process.env.NODE_ENV === 'development' && (
            <details className="mt-6 text-left">
              <summary className="text-sm text-gray-500 cursor-pointer hover:text-gray-700">
                Error Details
              </summary>
              <pre className="mt-2 text-xs text-gray-600 bg-gray-50 p-3 rounded overflow-auto">
                {error.stack}
              </pre>
            </details>
          )}
        </motion.div>
      </div>
    </Layout>
  )
}