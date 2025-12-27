import React from 'react'
import { motion } from 'framer-motion'
import {
  Play,
  Pause,
  RotateCcw,
  Settings,
  Volume2,
  VolumeX,
  Menu,
  Home,
  Users,
  Trophy
} from 'lucide-react'
import { cn } from '@/lib/utils'
import { useGameStore } from '@/stores/gameStore'
import { Button, Modal } from '@/components/ui'
import { Dice } from './Dice'

interface GameControlsProps {
  className?: string
  layout?: 'horizontal' | 'vertical' | 'floating'
}

export const GameControls: React.FC<GameControlsProps> = ({
  className,
  layout = 'horizontal',
}) => {
  const {
    game,
    canRollDice,
    rollDice,
    toggleSound,
    enabled: soundEnabled,
    toggleSettings,
    toggleGameMenu,
    resetGame,
    endTurn,
    getCurrentPlayer,
  } = useGameStore()

  const currentPlayer = getCurrentPlayer()

  const handleDiceRoll = () => {
    if (canRollDice()) {
      rollDice()
    }
  }

  const handleEndTurn = () => {
    endTurn()
  }

  const handleResetGame = () => {
    if (window.confirm('Are you sure you want to restart the game?')) {
      resetGame()
    }
  }

  if (!game) {
    return null
  }

  const layoutClasses = {
    horizontal: 'flex items-center space-x-3',
    vertical: 'flex flex-col items-center space-y-3',
    floating: 'fixed bottom-4 right-4 flex flex-col items-center space-y-2',
  }

  return (
    <motion.div
      className={cn(
        'bg-white rounded-xl shadow-lg border border-gray-200 p-4',
        layoutClasses[layout],
        layout === 'floating' && 'z-40',
        className
      )}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
    >
      {/* Dice Section */}
      <div className="flex flex-col items-center space-y-2">
        <Dice onRoll={handleDiceRoll} />

        {currentPlayer && (
          <div className="text-center">
            <div className="text-xs font-medium text-gray-700">
              {currentPlayer.name}'s turn
            </div>

            {canRollDice() && (
              <motion.div
                className="text-xs text-primary-600 mt-1"
                animate={{ opacity: [0.5, 1, 0.5] }}
                transition={{ duration: 1.5, repeat: Infinity }}
              >
                Tap dice to roll
              </motion.div>
            )}
          </div>
        )}
      </div>

      {/* Action Buttons */}
      {layout !== 'floating' && (
        <div className={cn(
          'flex gap-2',
          layout === 'vertical' && 'flex-col'
        )}>
          {/* End Turn Button */}
          <Button
            variant="secondary"
            size="sm"
            onClick={handleEndTurn}
            disabled={canRollDice()}
          >
            End Turn
          </Button>

          {/* Sound Toggle */}
          <Button
            variant="ghost"
            size="icon"
            onClick={toggleSound}
            aria-label={soundEnabled ? 'Mute sound' : 'Enable sound'}
          >
            {soundEnabled ? (
              <Volume2 className="h-4 w-4" />
            ) : (
              <VolumeX className="h-4 w-4" />
            )}
          </Button>

          {/* Settings */}
          <Button
            variant="ghost"
            size="icon"
            onClick={toggleSettings}
            aria-label="Game settings"
          >
            <Settings className="h-4 w-4" />
          </Button>

          {/* Game Menu */}
          <Button
            variant="ghost"
            size="icon"
            onClick={toggleGameMenu}
            aria-label="Game menu"
          >
            <Menu className="h-4 w-4" />
          </Button>
        </div>
      )}

      {/* Floating Action Buttons */}
      {layout === 'floating' && (
        <>
          <Button
            variant="ghost"
            size="icon"
            onClick={toggleSound}
            className="bg-white shadow-lg"
          >
            {soundEnabled ? <Volume2 className="h-4 w-4" /> : <VolumeX className="h-4 w-4" />}
          </Button>

          <Button
            variant="ghost"
            size="icon"
            onClick={toggleGameMenu}
            className="bg-white shadow-lg"
          >
            <Menu className="h-4 w-4" />
          </Button>
        </>
      )}
    </motion.div>
  )
}

// Compact controls for mobile
export const CompactGameControls: React.FC<{
  className?: string
}> = ({ className }) => {
  const {
    canRollDice,
    rollDice,
    getCurrentPlayer,
    toggleGameMenu,
  } = useGameStore()

  const currentPlayer = getCurrentPlayer()

  return (
    <div className={cn(
      'flex items-center justify-between p-3 bg-white rounded-lg shadow-md border border-gray-200',
      className
    )}>
      {/* Current player info */}
      <div className="flex items-center space-x-2">
        {currentPlayer && (
          <div className={cn(
            'w-4 h-4 rounded-full',
            currentPlayer.color === 'red' && 'bg-ludo-red',
            currentPlayer.color === 'green' && 'bg-ludo-green',
            currentPlayer.color === 'blue' && 'bg-ludo-blue',
            currentPlayer.color === 'yellow' && 'bg-ludo-yellow',
          )} />
        )}
        <span className="text-sm font-medium text-gray-700">
          {currentPlayer?.name || 'Loading...'}
        </span>
      </div>

      {/* Controls */}
      <div className="flex items-center space-x-2">
        <Dice
          onRoll={rollDice}
          disabled={!canRollDice()}
          className="w-12 h-12"
        />

        <Button
          variant="ghost"
          size="icon"
          onClick={toggleGameMenu}
          className="w-8 h-8"
        >
          <Menu className="h-4 w-4" />
        </Button>
      </div>
    </div>
  )
}

// Game menu modal
export const GameMenuModal: React.FC = () => {
  const {
    showGameMenu,
    toggleGameMenu,
    resetGame,
    game,
  } = useGameStore()

  const handleNewGame = () => {
    if (window.confirm('Start a new game? Current progress will be lost.')) {
      resetGame()
      toggleGameMenu()
    }
  }

  const handleQuitGame = () => {
    if (window.confirm('Quit the current game?')) {
      resetGame()
      // Navigate to home - would use router in full implementation
      window.location.href = '/'
    }
  }

  if (!game) return null

  return (
    <Modal
      isOpen={showGameMenu}
      onClose={toggleGameMenu}
      title="Game Menu"
      size="sm"
    >
      <div className="space-y-3">
        <div className="text-center py-2">
          <h3 className="font-medium text-gray-900">Game Status</h3>
          <p className="text-sm text-gray-600 mt-1">
            Status: {game.status} • Players: {game.playerCount}
          </p>
        </div>

        <div className="space-y-2">
          <Button
            variant="primary"
            className="w-full"
            onClick={toggleGameMenu}
          >
            <Play className="w-4 h-4 mr-2" />
            Resume Game
          </Button>

          <Button
            variant="secondary"
            className="w-full"
            onClick={handleNewGame}
          >
            <RotateCcw className="w-4 h-4 mr-2" />
            New Game
          </Button>

          <Button
            variant="outline"
            className="w-full"
            onClick={() => {
              // Navigate to home
              resetGame()
              toggleGameMenu()
            }}
          >
            <Home className="w-4 h-4 mr-2" />
            Home
          </Button>

          <Button
            variant="destructive"
            className="w-full"
            onClick={handleQuitGame}
          >
            Quit Game
          </Button>
        </div>
      </div>
    </Modal>
  )
}

// Turn indicator component
export const TurnIndicator: React.FC<{
  className?: string
}> = ({ className }) => {
  const {
    getCurrentPlayer,
    currentDiceValue,
    canRollDice,
    isDiceRolling,
  } = useGameStore()

  const currentPlayer = getCurrentPlayer()

  if (!currentPlayer) return null

  return (
    <motion.div
      className={cn(
        'text-center p-3 rounded-lg border-2',
        currentPlayer.color === 'red' && 'bg-red-50 border-red-300 text-red-800',
        currentPlayer.color === 'green' && 'bg-green-50 border-green-300 text-green-800',
        currentPlayer.color === 'blue' && 'bg-blue-50 border-blue-300 text-blue-800',
        currentPlayer.color === 'yellow' && 'bg-yellow-50 border-yellow-300 text-yellow-800',
        className
      )}
      layout
      animate={{
        scale: [1, 1.02, 1],
        transition: { duration: 2, repeat: Infinity, ease: "easeInOut" }
      }}
    >
      <div className="font-semibold">
        {currentPlayer.name}'s Turn
      </div>

      {currentDiceValue && (
        <div className="text-sm mt-1">
          Rolled: {currentDiceValue}
        </div>
      )}

      {canRollDice() && !isDiceRolling && (
        <div className="text-sm text-opacity-75 mt-1">
          Roll the dice to continue
        </div>
      )}

      {isDiceRolling && (
        <div className="text-sm text-opacity-75 mt-1">
          Rolling...
        </div>
      )}
    </motion.div>
  )
}