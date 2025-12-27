import React from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Download, X, Smartphone, Monitor } from 'lucide-react'
import { Button } from '@/components/ui'
import { isTouchDevice } from '@/lib/utils'

interface BeforeInstallPromptEvent extends Event {
  readonly platforms: string[]
  readonly userChoice: Promise<{
    outcome: 'accepted' | 'dismissed'
    platform: string
  }>
  prompt(): Promise<void>
}

export const InstallPrompt: React.FC = () => {
  const [deferredPrompt, setDeferredPrompt] = React.useState<BeforeInstallPromptEvent | null>(null)
  const [showPrompt, setShowPrompt] = React.useState(false)
  const [isInstalled, setIsInstalled] = React.useState(false)

  React.useEffect(() => {
    // Check if already installed
    const checkInstalled = () => {
      if (window.matchMedia('(display-mode: standalone)').matches) {
        setIsInstalled(true)
      }
    }

    checkInstalled()

    // Listen for beforeinstallprompt event
    const handleBeforeInstallPrompt = (e: Event) => {
      // Prevent the mini-infobar from appearing
      e.preventDefault()

      setDeferredPrompt(e as BeforeInstallPromptEvent)

      // Show custom install prompt after a delay
      setTimeout(() => {
        if (!isInstalled) {
          setShowPrompt(true)
        }
      }, 30000) // Show after 30 seconds
    }

    // Listen for app installed
    const handleAppInstalled = () => {
      setIsInstalled(true)
      setShowPrompt(false)
      setDeferredPrompt(null)
    }

    window.addEventListener('beforeinstallprompt', handleBeforeInstallPrompt)
    window.addEventListener('appinstalled', handleAppInstalled)

    return () => {
      window.removeEventListener('beforeinstallprompt', handleBeforeInstallPrompt)
      window.removeEventListener('appinstalled', handleAppInstalled)
    }
  }, [isInstalled])

  const handleInstall = async () => {
    if (!deferredPrompt) return

    try {
      // Show the install prompt
      await deferredPrompt.prompt()

      // Wait for user choice
      const { outcome } = await deferredPrompt.userChoice

      if (outcome === 'accepted') {
        setIsInstalled(true)
      }

      setShowPrompt(false)
      setDeferredPrompt(null)
    } catch (error) {
      console.warn('Install prompt failed:', error)
      setShowPrompt(false)
    }
  }

  const handleDismiss = () => {
    setShowPrompt(false)

    // Don't show again for this session
    sessionStorage.setItem('install-prompt-dismissed', 'true')
  }

  // Don't show if already installed or dismissed this session
  if (isInstalled || sessionStorage.getItem('install-prompt-dismissed')) {
    return null
  }

  return (
    <AnimatePresence>
      {showPrompt && deferredPrompt && (
        <motion.div
          className="fixed bottom-4 left-4 right-4 md:left-auto md:right-4 md:w-96 z-50"
          initial={{ opacity: 0, y: 100, scale: 0.9 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: 100, scale: 0.9 }}
          transition={{ duration: 0.3, ease: 'easeOut' }}
        >
          <div className="bg-white rounded-xl shadow-xl border border-gray-200 overflow-hidden">
            {/* Header */}
            <div className="bg-gradient-to-r from-primary-500 to-secondary-500 p-4 text-white">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  {isTouchDevice() ? (
                    <Smartphone className="w-6 h-6" />
                  ) : (
                    <Monitor className="w-6 h-6" />
                  )}
                  <div>
                    <h3 className="font-semibold">Install Premium Ludo</h3>
                    <p className="text-sm text-white/80">
                      Get the full app experience
                    </p>
                  </div>
                </div>
                <button
                  onClick={handleDismiss}
                  className="text-white/80 hover:text-white transition-colors"
                  aria-label="Dismiss install prompt"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>
            </div>

            {/* Content */}
            <div className="p-4">
              <div className="space-y-3 mb-4">
                <div className="flex items-center space-x-2 text-sm text-gray-600">
                  <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                  <span>Faster loading and offline play</span>
                </div>
                <div className="flex items-center space-x-2 text-sm text-gray-600">
                  <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                  <span>No browser bars - full screen experience</span>
                </div>
                <div className="flex items-center space-x-2 text-sm text-gray-600">
                  <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                  <span>Add to home screen for quick access</span>
                </div>
                {isTouchDevice() && (
                  <div className="flex items-center space-x-2 text-sm text-gray-600">
                    <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                    <span>Optimized mobile controls</span>
                  </div>
                )}
              </div>

              {/* Actions */}
              <div className="flex space-x-2">
                <Button
                  onClick={handleInstall}
                  className="flex-1 flex items-center justify-center"
                >
                  <Download className="w-4 h-4 mr-2" />
                  Install App
                </Button>
                <Button
                  variant="outline"
                  onClick={handleDismiss}
                  className="px-4"
                >
                  Not Now
                </Button>
              </div>
            </div>

            {/* Footer note */}
            <div className="px-4 pb-4">
              <p className="text-xs text-gray-500 text-center">
                Installs locally on your device - no app store needed
              </p>
            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}

// iOS Safari install instructions
export const IOSInstallInstructions: React.FC<{
  isVisible: boolean
  onDismiss: () => void
}> = ({ isVisible, onDismiss }) => {
  if (!isVisible) return null

  return (
    <motion.div
      className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
    >
      <motion.div
        className="bg-white rounded-xl max-w-md w-full p-6"
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        exit={{ opacity: 0, scale: 0.9 }}
      >
        <div className="text-center mb-4">
          <Smartphone className="w-12 h-12 text-primary-500 mx-auto mb-3" />
          <h3 className="text-xl font-bold text-gray-900 mb-2">
            Install Premium Ludo
          </h3>
          <p className="text-gray-600">
            Get the best experience on iOS Safari
          </p>
        </div>

        <div className="space-y-4 mb-6">
          <div className="flex items-start space-x-3">
            <div className="w-6 h-6 bg-primary-100 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">
              <span className="text-xs font-bold text-primary-600">1</span>
            </div>
            <div>
              <p className="text-sm text-gray-700">
                Tap the <strong>Share</strong> button at the bottom of Safari
              </p>
              <div className="mt-1 text-xs text-gray-500">
                Look for the square with an arrow pointing up
              </div>
            </div>
          </div>

          <div className="flex items-start space-x-3">
            <div className="w-6 h-6 bg-primary-100 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">
              <span className="text-xs font-bold text-primary-600">2</span>
            </div>
            <div>
              <p className="text-sm text-gray-700">
                Scroll down and tap <strong>"Add to Home Screen"</strong>
              </p>
            </div>
          </div>

          <div className="flex items-start space-x-3">
            <div className="w-6 h-6 bg-primary-100 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">
              <span className="text-xs font-bold text-primary-600">3</span>
            </div>
            <div>
              <p className="text-sm text-gray-700">
                Tap <strong>"Add"</strong> in the top right corner
              </p>
            </div>
          </div>
        </div>

        <div className="bg-green-50 p-3 rounded-lg mb-4">
          <p className="text-sm text-green-800">
            <strong>Benefits:</strong> Faster loading, offline play, and full-screen gaming experience!
          </p>
        </div>

        <Button
          onClick={onDismiss}
          className="w-full"
        >
          Got it, thanks!
        </Button>
      </motion.div>
    </motion.div>
  )
}

// Hook to detect iOS Safari
export const useIOSInstallPrompt = () => {
  const [showIOSPrompt, setShowIOSPrompt] = React.useState(false)

  React.useEffect(() => {
    const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent)
    const isSafari = /Safari/.test(navigator.userAgent) && !/CriOS|FxiOS/.test(navigator.userAgent)
    const isStandalone = window.matchMedia('(display-mode: standalone)').matches
    const hasShownPrompt = sessionStorage.getItem('ios-install-prompt-shown')

    if (isIOS && isSafari && !isStandalone && !hasShownPrompt) {
      // Show iOS install prompt after user has been active for a while
      const timer = setTimeout(() => {
        setShowIOSPrompt(true)
        sessionStorage.setItem('ios-install-prompt-shown', 'true')
      }, 60000) // Show after 1 minute

      return () => clearTimeout(timer)
    }
  }, [])

  const dismissIOSPrompt = () => {
    setShowIOSPrompt(false)
  }

  return { showIOSPrompt, dismissIOSPrompt }
}