import React from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ChevronLeft, ChevronRight, X, Play, Users, Zap, Trophy } from 'lucide-react'
import { cn } from '@/lib/utils'
import { Button, Modal } from '@/components/ui'

interface TutorialStep {
  id: string
  title: string
  content: React.ReactNode
  icon: React.ReactNode
  action?: string
}

const tutorialSteps: TutorialStep[] = [
  {
    id: 'welcome',
    title: 'Welcome to Premium Ludo!',
    icon: <Trophy className="w-12 h-12 text-yellow-500" />,
    content: (
      <div className="text-center space-y-4">
        <p className="text-lg text-gray-700">
          Experience the classic board game with premium design and smooth gameplay.
        </p>
        <p className="text-gray-600">
          This quick tutorial will help you get started in under 2 minutes.
        </p>
      </div>
    ),
  },
  {
    id: 'setup',
    title: 'Game Setup',
    icon: <Users className="w-12 h-12 text-blue-500" />,
    content: (
      <div className="space-y-4">
        <div className="bg-blue-50 p-4 rounded-lg">
          <h4 className="font-medium text-blue-900 mb-2">Setting Up Players</h4>
          <ul className="text-sm text-blue-800 space-y-1">
            <li>• Choose 2-4 players</li>
            <li>• Assign names and colors</li>
            <li>• Each player gets 4 pieces</li>
          </ul>
        </div>
        <p className="text-gray-600">
          Each player starts with all pieces in their home area (the colored square in their corner).
        </p>
      </div>
    ),
  },
  {
    id: 'gameplay',
    title: 'How to Play',
    icon: <Play className="w-12 h-12 text-green-500" />,
    content: (
      <div className="space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="bg-green-50 p-4 rounded-lg">
            <h4 className="font-medium text-green-900 mb-2">Basic Rules</h4>
            <ul className="text-sm text-green-800 space-y-1">
              <li>• Roll 6 to move pieces from home</li>
              <li>• Move pieces clockwise around board</li>
              <li>• Land on opponents to send them home</li>
              <li>• Safe squares protect your pieces</li>
            </ul>
          </div>
          <div className="bg-purple-50 p-4 rounded-lg">
            <h4 className="font-medium text-purple-900 mb-2">Special Rules</h4>
            <ul className="text-sm text-purple-800 space-y-1">
              <li>• Roll 6 = extra turn</li>
              <li>• Three 6s in a row = turn ends</li>
              <li>• Last 5 squares = home lane</li>
              <li>• All pieces home = winner!</li>
            </ul>
          </div>
        </div>
      </div>
    ),
  },
  {
    id: 'controls',
    title: 'Game Controls',
    icon: <Zap className="w-12 h-12 text-orange-500" />,
    content: (
      <div className="space-y-4">
        <div className="bg-orange-50 p-4 rounded-lg">
          <h4 className="font-medium text-orange-900 mb-3">How to Play Your Turn</h4>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
            <div className="text-center">
              <div className="w-8 h-8 bg-orange-200 rounded-full flex items-center justify-center mx-auto mb-2">
                <span className="font-bold text-orange-800">1</span>
              </div>
              <p className="text-orange-800">Tap the dice to roll</p>
            </div>
            <div className="text-center">
              <div className="w-8 h-8 bg-orange-200 rounded-full flex items-center justify-center mx-auto mb-2">
                <span className="font-bold text-orange-800">2</span>
              </div>
              <p className="text-orange-800">Select a highlighted piece</p>
            </div>
            <div className="text-center">
              <div className="w-8 h-8 bg-orange-200 rounded-full flex items-center justify-center mx-auto mb-2">
                <span className="font-bold text-orange-800">3</span>
              </div>
              <p className="text-orange-800">Watch it move automatically</p>
            </div>
          </div>
        </div>
        <div className="bg-gray-50 p-4 rounded-lg">
          <h4 className="font-medium text-gray-900 mb-2">Tips for Success</h4>
          <ul className="text-sm text-gray-700 space-y-1">
            <li>• Keep pieces together for safety</li>
            <li>• Use 6s strategically to bring out pieces</li>
            <li>• Block opponents when possible</li>
            <li>• Focus on getting all pieces home</li>
          </ul>
        </div>
      </div>
    ),
  },
  {
    id: 'ready',
    title: "You're Ready to Play!",
    icon: <Trophy className="w-12 h-12 text-gold-500" />,
    content: (
      <div className="text-center space-y-4">
        <p className="text-lg text-gray-700">
          You now know everything you need to enjoy Premium Ludo!
        </p>
        <div className="bg-gradient-to-r from-primary-50 to-secondary-50 p-4 rounded-lg">
          <h4 className="font-medium text-gray-900 mb-2">Premium Features</h4>
          <ul className="text-sm text-gray-700 space-y-1">
            <li>✨ Smooth 60fps animations</li>
            <li>🎵 Subtle sound effects</li>
            <li>📱 Perfect mobile experience</li>
            <li>♿ Fully accessible</li>
            <li>🚫 Completely ad-free</li>
          </ul>
        </div>
        <p className="text-gray-600">
          Enjoy your premium gaming experience!
        </p>
      </div>
    ),
    action: 'Start Playing',
  },
]

export interface TutorialModalProps {
  isOpen: boolean
  onClose: () => void
  onComplete?: () => void
}

export const TutorialModal: React.FC<TutorialModalProps> = ({
  isOpen,
  onClose,
  onComplete,
}) => {
  const [currentStep, setCurrentStep] = React.useState(0)
  const [direction, setDirection] = React.useState<'forward' | 'backward'>('forward')

  const currentStepData = tutorialSteps[currentStep]
  const isFirst = currentStep === 0
  const isLast = currentStep === tutorialSteps.length - 1

  const handleNext = () => {
    if (!isLast) {
      setDirection('forward')
      setCurrentStep(prev => prev + 1)
    } else {
      handleComplete()
    }
  }

  const handlePrevious = () => {
    if (!isFirst) {
      setDirection('backward')
      setCurrentStep(prev => prev - 1)
    }
  }

  const handleComplete = () => {
    onComplete?.()
    onClose()
  }

  const handleSkip = () => {
    onClose()
  }

  // Reset step when modal opens
  React.useEffect(() => {
    if (isOpen) {
      setCurrentStep(0)
      setDirection('forward')
    }
  }, [isOpen])

  const slideVariants = {
    enter: (direction: 'forward' | 'backward') => ({
      x: direction === 'forward' ? 100 : -100,
      opacity: 0,
    }),
    center: {
      x: 0,
      opacity: 1,
    },
    exit: (direction: 'forward' | 'backward') => ({
      x: direction === 'forward' ? -100 : 100,
      opacity: 0,
    }),
  }

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      size="lg"
      showCloseButton={false}
      closeOnOverlayClick={false}
      closeOnEscape={false}
    >
      <div className="relative">
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-3">
            <div className="flex items-center justify-center">
              {currentStepData.icon}
            </div>
            <div>
              <h2 className="text-xl font-bold text-gray-900">
                {currentStepData.title}
              </h2>
              <p className="text-sm text-gray-500">
                Step {currentStep + 1} of {tutorialSteps.length}
              </p>
            </div>
          </div>
          <Button
            variant="ghost"
            size="icon"
            onClick={handleSkip}
            className="text-gray-400 hover:text-gray-600"
            aria-label="Skip tutorial"
          >
            <X className="h-5 w-5" />
          </Button>
        </div>

        {/* Progress bar */}
        <div className="mb-6">
          <div className="flex justify-between mb-2">
            <span className="text-xs text-gray-500">Progress</span>
            <span className="text-xs text-gray-500">
              {Math.round(((currentStep + 1) / tutorialSteps.length) * 100)}%
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <motion.div
              className="bg-primary-600 h-2 rounded-full"
              initial={{ width: 0 }}
              animate={{
                width: `${((currentStep + 1) / tutorialSteps.length) * 100}%`
              }}
              transition={{ duration: 0.3, ease: 'easeOut' }}
            />
          </div>
        </div>

        {/* Content */}
        <div className="min-h-[300px] relative overflow-hidden">
          <AnimatePresence mode="wait" custom={direction}>
            <motion.div
              key={currentStep}
              custom={direction}
              variants={slideVariants}
              initial="enter"
              animate="center"
              exit="exit"
              transition={{
                type: "tween",
                duration: 0.3,
                ease: "easeInOut"
              }}
              className="absolute inset-0"
            >
              {currentStepData.content}
            </motion.div>
          </AnimatePresence>
        </div>

        {/* Navigation */}
        <div className="flex items-center justify-between pt-6 border-t border-gray-200">
          <Button
            variant="ghost"
            onClick={handlePrevious}
            disabled={isFirst}
            className={cn(
              'flex items-center',
              isFirst && 'invisible'
            )}
          >
            <ChevronLeft className="w-4 h-4 mr-1" />
            Previous
          </Button>

          <div className="flex space-x-2">
            {tutorialSteps.map((_, index) => (
              <button
                key={index}
                className={cn(
                  'w-2 h-2 rounded-full transition-colors',
                  index === currentStep
                    ? 'bg-primary-600'
                    : 'bg-gray-300 hover:bg-gray-400'
                )}
                onClick={() => {
                  setDirection(index > currentStep ? 'forward' : 'backward')
                  setCurrentStep(index)
                }}
                aria-label={`Go to step ${index + 1}`}
              />
            ))}
          </div>

          <Button
            onClick={handleNext}
            className="flex items-center"
          >
            {currentStepData.action || (isLast ? 'Finish' : 'Next')}
            {!isLast && <ChevronRight className="w-4 h-4 ml-1" />}
          </Button>
        </div>

        {/* Skip option */}
        <div className="text-center mt-4">
          <button
            onClick={handleSkip}
            className="text-xs text-gray-500 hover:text-gray-700 transition-colors"
          >
            Skip tutorial
          </button>
        </div>
      </div>
    </Modal>
  )
}

// Quick tips component for returning users
export const QuickTips: React.FC<{
  isVisible: boolean
  onDismiss: () => void
}> = ({ isVisible, onDismiss }) => {
  if (!isVisible) return null

  return (
    <motion.div
      className="fixed bottom-4 left-4 right-4 md:left-auto md:right-4 md:w-80 z-40"
      initial={{ opacity: 0, y: 100 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: 100 }}
      transition={{ duration: 0.3 }}
    >
      <div className="bg-white rounded-lg shadow-lg border border-gray-200 p-4">
        <div className="flex items-start justify-between mb-2">
          <h3 className="font-medium text-gray-900">Quick Tip</h3>
          <button
            onClick={onDismiss}
            className="text-gray-400 hover:text-gray-600"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
        <p className="text-sm text-gray-600 mb-3">
          Roll a 6 to move pieces out of home, and remember - three 6s in a row ends your turn!
        </p>
        <div className="flex justify-end space-x-2">
          <Button variant="ghost" size="sm" onClick={onDismiss}>
            Got it
          </Button>
          <Button variant="outline" size="sm" onClick={onDismiss}>
            Show Tutorial
          </Button>
        </div>
      </div>
    </motion.div>
  )
}