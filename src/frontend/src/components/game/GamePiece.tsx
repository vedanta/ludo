import React from 'react'
import { motion } from 'framer-motion'
import { cn, getPlayerColorClasses, getBoardPosition } from '@/lib/utils'
import { Piece, PlayerColor } from '@/types'
import { useGameStore } from '@/stores/gameStore'

interface GamePieceProps {
  piece: Piece
  playerColor: PlayerColor
  isSelected?: boolean
  isHighlighted?: boolean
  canMove?: boolean
  onClick?: (pieceId: string) => void
  className?: string
  size?: 'sm' | 'md' | 'lg'
}

const sizeVariants = {
  sm: 'w-6 h-6',
  md: 'w-8 h-8',
  lg: 'w-10 h-10',
}

export const GamePiece: React.FC<GamePieceProps> = ({
  piece,
  playerColor,
  isSelected = false,
  isHighlighted = false,
  canMove = false,
  onClick,
  className,
  size = 'md',
}) => {
  const { selectedPieceId, availableMoves } = useGameStore()
  const colorClasses = getPlayerColorClasses(playerColor)

  const isClickable = canMove || availableMoves.includes(piece.id)
  const pieceSelected = isSelected || selectedPieceId === piece.id

  const handleClick = () => {
    if (isClickable && onClick) {
      onClick(piece.id)
    }
  }

  const handleKeyDown = (event: React.KeyboardEvent) => {
    if ((event.key === 'Enter' || event.key === ' ') && isClickable && onClick) {
      event.preventDefault()
      onClick(piece.id)
    }
  }

  return (
    <motion.div
      className={cn(
        'rounded-full border-2 border-white shadow-md transition-all duration-300 ease-in-out',
        'flex items-center justify-center relative',
        colorClasses.bg,
        sizeVariants[size],
        isClickable && 'cursor-pointer hover:scale-110 focus-visible:scale-110',
        isClickable && 'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2',
        colorClasses.ring,
        pieceSelected && 'ring-4 ring-white shadow-xl scale-110',
        isHighlighted && 'ring-2 ring-yellow-400 shadow-lg',
        !isClickable && 'cursor-default',
        piece.isFinished && 'opacity-75',
        className
      )}
      onClick={handleClick}
      onKeyDown={handleKeyDown}
      tabIndex={isClickable ? 0 : -1}
      role={isClickable ? "button" : undefined}
      aria-label={`${playerColor} piece ${piece.pieceIndex + 1}${pieceSelected ? ', selected' : ''}${canMove ? ', can move' : ''}`}
      whileHover={isClickable ? { scale: 1.1 } : {}}
      whileTap={isClickable ? { scale: 0.9 } : {}}
      animate={{
        scale: pieceSelected ? 1.1 : 1,
        y: isHighlighted ? -2 : 0,
      }}
      transition={{
        type: "spring",
        stiffness: 300,
        damping: 30,
      }}
    >
      {/* Inner circle for depth */}
      <div
        className={cn(
          'rounded-full w-4 h-4 opacity-80',
          colorClasses.bg,
          'border border-white/20'
        )}
      />

      {/* Selection indicator */}
      {pieceSelected && (
        <motion.div
          className="absolute inset-0 rounded-full border-2 border-white"
          initial={{ scale: 0.8, opacity: 0 }}
          animate={{ scale: 1.2, opacity: 1 }}
          exit={{ scale: 0.8, opacity: 0 }}
          transition={{
            type: "spring",
            stiffness: 300,
            damping: 20,
          }}
        />
      )}

      {/* Can move indicator */}
      {canMove && !pieceSelected && (
        <motion.div
          className="absolute inset-0 rounded-full border-2 border-yellow-400"
          animate={{
            scale: [1, 1.1, 1],
            opacity: [0.5, 1, 0.5],
          }}
          transition={{
            duration: 1,
            repeat: Infinity,
            ease: "easeInOut",
          }}
        />
      )}

      {/* Finished indicator */}
      {piece.isFinished && (
        <div className="absolute -top-1 -right-1 w-3 h-3 bg-yellow-400 rounded-full border border-white">
          <span className="sr-only">Finished</span>
        </div>
      )}

      {/* Safe position indicator */}
      {piece.isSafe && !piece.isHome && !piece.isFinished && (
        <div className="absolute -bottom-1 -left-1 w-2 h-2 bg-green-500 rounded-full border border-white">
          <span className="sr-only">Safe position</span>
        </div>
      )}

      {/* Piece number for accessibility */}
      <span className="sr-only">
        Piece {piece.pieceIndex + 1}
        {piece.isHome && " in home"}
        {piece.isFinished && " finished"}
        {piece.isSafe && " in safe position"}
      </span>
    </motion.div>
  )
}

// Animated piece for move transitions
interface AnimatedGamePieceProps extends GamePieceProps {
  fromPosition?: { x: number; y: number }
  toPosition?: { x: number; y: number }
  animationDuration?: number
  onAnimationComplete?: () => void
}

export const AnimatedGamePiece: React.FC<AnimatedGamePieceProps> = ({
  fromPosition,
  toPosition,
  animationDuration = 0.6,
  onAnimationComplete,
  ...props
}) => {
  return (
    <motion.div
      initial={fromPosition ? { x: fromPosition.x, y: fromPosition.y } : {}}
      animate={toPosition ? { x: toPosition.x, y: toPosition.y } : {}}
      transition={{
        duration: animationDuration,
        ease: "easeInOut",
      }}
      onAnimationComplete={onAnimationComplete}
    >
      <GamePiece {...props} />
    </motion.div>
  )
}

// Piece container for home/board positions
interface PieceContainerProps {
  children: React.ReactNode
  position?: 'home' | 'board' | 'finish'
  isEmpty?: boolean
  isHighlighted?: boolean
  onClick?: () => void
}

export const PieceContainer: React.FC<PieceContainerProps> = ({
  children,
  position = 'board',
  isEmpty = false,
  isHighlighted = false,
  onClick,
}) => {
  return (
    <motion.div
      className={cn(
        'flex items-center justify-center rounded-full transition-all duration-200',
        position === 'home' && 'bg-gray-100 border-2 border-gray-300',
        position === 'board' && 'bg-white border border-gray-200',
        position === 'finish' && 'bg-yellow-50 border-2 border-yellow-300',
        isHighlighted && 'ring-2 ring-primary-400 bg-primary-50',
        isEmpty && 'opacity-50',
        onClick && 'cursor-pointer hover:scale-105',
      )}
      onClick={onClick}
      whileHover={onClick ? { scale: 1.05 } : {}}
      whileTap={onClick ? { scale: 0.95 } : {}}
    >
      {children}
    </motion.div>
  )
}