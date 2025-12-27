import React from 'react'
import { motion } from 'framer-motion'
import { cn } from '@/lib/utils'
import { useGameStore } from '@/stores/gameStore'

interface DiceProps {
  value?: number
  isRolling?: boolean
  onRoll?: () => void
  disabled?: boolean
  className?: string
}

// Dice face patterns (dots positions)
const diceFaces = {
  1: [{ x: 50, y: 50 }],
  2: [{ x: 25, y: 25 }, { x: 75, y: 75 }],
  3: [{ x: 25, y: 25 }, { x: 50, y: 50 }, { x: 75, y: 75 }],
  4: [{ x: 25, y: 25 }, { x: 75, y: 25 }, { x: 25, y: 75 }, { x: 75, y: 75 }],
  5: [{ x: 25, y: 25 }, { x: 75, y: 25 }, { x: 50, y: 50 }, { x: 25, y: 75 }, { x: 75, y: 75 }],
  6: [{ x: 25, y: 25 }, { x: 75, y: 25 }, { x: 25, y: 50 }, { x: 75, y: 50 }, { x: 25, y: 75 }, { x: 75, y: 75 }],
} as const

export const Dice: React.FC<DiceProps> = ({
  value,
  isRolling = false,
  onRoll,
  disabled = false,
  className,
}) => {
  const { currentDiceValue, isDiceRolling } = useGameStore()

  const displayValue = value ?? currentDiceValue ?? 1
  const rolling = isRolling || isDiceRolling
  const isDisabled = disabled || rolling

  const handleClick = () => {
    if (!isDisabled && onRoll) {
      onRoll()
    }
  }

  const handleKeyDown = (event: React.KeyboardEvent) => {
    if ((event.key === 'Enter' || event.key === ' ') && !isDisabled && onRoll) {
      event.preventDefault()
      onRoll()
    }
  }

  const dots = diceFaces[displayValue as keyof typeof diceFaces] || diceFaces[1]

  return (
    <motion.button
      className={cn(
        'relative w-20 h-20 bg-white border-2 border-gray-300 rounded-xl shadow-lg',
        'flex items-center justify-center cursor-pointer',
        'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary-500 focus-visible:ring-offset-2',
        'transition-all duration-200 ease-in-out',
        'hover:shadow-xl hover:scale-105 active:scale-95',
        isDisabled && 'cursor-not-allowed opacity-75 hover:scale-100 active:scale-100',
        rolling && 'animate-dice-roll',
        className
      )}
      onClick={handleClick}
      onKeyDown={handleKeyDown}
      disabled={isDisabled}
      whileHover={isDisabled ? {} : { scale: 1.05 }}
      whileTap={isDisabled ? {} : { scale: 0.95 }}
      animate={rolling ? {
        rotateX: [0, 360],
        rotateY: [0, 360],
        transition: {
          duration: 0.8,
          ease: 'easeOut'
        }
      } : {}}
      aria-label={`Dice showing ${displayValue}. ${isDisabled ? 'Cannot roll' : 'Click to roll'}`}
      role="button"
      tabIndex={isDisabled ? -1 : 0}
    >
      {/* Dice face */}
      <div className="relative w-16 h-16">
        <svg
          className="w-full h-full"
          viewBox="0 0 100 100"
          xmlns="http://www.w3.org/2000/svg"
        >
          {dots.map((dot, index) => (
            <motion.circle
              key={index}
              cx={dot.x}
              cy={dot.y}
              r="6"
              fill="currentColor"
              className="text-gray-800"
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{
                delay: rolling ? 0.8 + index * 0.1 : 0,
                duration: 0.2,
                ease: 'easeOut'
              }}
            />
          ))}
        </svg>
      </div>

      {/* Rolling overlay */}
      {rolling && (
        <motion.div
          className="absolute inset-0 bg-primary-500/20 rounded-xl"
          initial={{ opacity: 0 }}
          animate={{ opacity: [0, 0.5, 0] }}
          transition={{ duration: 0.8, ease: 'easeInOut' }}
        />
      )}

      {/* Shine effect */}
      <div className="absolute top-2 left-2 w-4 h-4 bg-white/40 rounded-full blur-sm" />
    </motion.button>
  )
}

// Enhanced dice with sound and haptic feedback
export const EnhancedDice: React.FC<DiceProps> = (props) => {
  const { enabled: soundEnabled } = useGameStore()

  const handleRoll = () => {
    // Haptic feedback on supported devices
    if (navigator.vibrate) {
      navigator.vibrate(50)
    }

    // Sound effect (will be implemented in audio system)
    if (soundEnabled) {
      // playDiceRollSound()
    }

    props.onRoll?.()
  }

  return <Dice {...props} onRoll={handleRoll} />
}

// Dice animation variants
export const DiceRollingAnimation: React.FC<{ children: React.ReactNode }> = ({
  children,
}) => {
  return (
    <motion.div
      animate={{
        rotateX: [0, 360, 720, 1080],
        rotateY: [0, 360, 720, 1080],
        scale: [1, 1.1, 1.1, 1],
      }}
      transition={{
        duration: 0.8,
        ease: 'easeOut',
        times: [0, 0.3, 0.7, 1],
      }}
    >
      {children}
    </motion.div>
  )
}