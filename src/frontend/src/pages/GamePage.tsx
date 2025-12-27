import React from 'react'
import { motion } from 'framer-motion'
import { ArrowLeft } from 'lucide-react'
import { cn, getDeviceType } from '@/lib/utils'
import { useGameStore } from '@/stores/gameStore'
import { Button } from '@/components/ui'
import {
  GameBoard,
  SimplifiedGameBoard,
  GameControls,
  CompactGameControls,
  PlayersPanel,
  TurnIndicator,
  VictoryModal,
  GameMenuModal,
} from '@/components/game'

export const GamePage: React.FC = () => {
  const {
    game,
    players,
    showVictoryModal,
    winner,
    hideVictory,
    resetGame,
    startGame,
    isLoading,
    error,
  } = useGameStore()

  const [deviceType] = React.useState(() => getDeviceType())
  const isMobile = deviceType === 'mobile'
  const isTablet = deviceType === 'tablet'

  React.useEffect(() => {
    // Auto-start game if it's in waiting status
    if (game && game.status === 'waiting') {
      startGame()
    }
  }, [game, startGame])

  const handleBackToHome = () => {
    if (window.confirm('Leave the current game? Progress will be saved.')) {
      // In a real app, this would use React Router
      window.location.href = '/'
    }
  }

  const handleNewGame = () => {
    resetGame()
    window.location.href = '/'
  }

  if (!game) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-gray-900 mb-4">
            No Game Found
          </h1>
          <p className="text-gray-600 mb-6">
            Please start a new game from the home page.
          </p>
          <Button onClick={() => window.location.href = '/'}>
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back to Home
          </Button>
        </div>
      </div>
    )
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <motion.div
          className="text-center"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
        >
          <motion.div
            className="w-8 h-8 border-4 border-primary-600 border-t-transparent rounded-full mx-auto mb-4"
            animate={{ rotate: 360 }}
            transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
          />
          <p className="text-gray-600">Setting up your game...</p>
        </motion.div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center max-w-md">
          <h1 className="text-2xl font-bold text-red-900 mb-4">
            Game Error
          </h1>
          <p className="text-red-600 mb-6">
            {error}
          </p>
          <div className="space-y-2">
            <Button onClick={() => window.location.reload()}>
              Retry
            </Button>
            <Button variant="secondary" onClick={handleBackToHome}>
              Back to Home
            </Button>
          </div>
        </div>
      </div>
    )
  }

  // Mobile Layout
  if (isMobile) {
    return (
      <div className="min-h-screen bg-gray-50">
        {/* Header */}
        <header className="bg-white border-b border-gray-200 p-4">
          <div className="flex items-center justify-between">
            <Button
              variant="ghost"
              size="icon"
              onClick={handleBackToHome}
              aria-label="Back to home"
            >
              <ArrowLeft className="w-5 h-5" />
            </Button>
            <h1 className="text-lg font-semibold text-gray-900">
              Ludo Game
            </h1>
            <div className="w-10" /> {/* Spacer for balance */}
          </div>
        </header>

        {/* Game Content */}
        <main className="p-4 space-y-4">
          {/* Turn Indicator */}
          <TurnIndicator />

          {/* Simplified Game Board */}
          <SimplifiedGameBoard />

          {/* Compact Controls */}
          <CompactGameControls />

          {/* Players Panel - Compact */}
          <PlayersPanel compact />
        </main>

        {/* Modals */}
        <VictoryModal
          isOpen={showVictoryModal}
          winner={winner}
          onClose={hideVictory}
          onNewGame={handleNewGame}
          onHome={handleBackToHome}
        />
        <GameMenuModal />
      </div>
    )
  }

  // Desktop/Tablet Layout
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <Button
                variant="ghost"
                size="icon"
                onClick={handleBackToHome}
                aria-label="Back to home"
              >
                <ArrowLeft className="w-5 h-5" />
              </Button>
              <h1 className="text-xl font-semibold text-gray-900">
                Premium Ludo
              </h1>
            </div>

            {/* Game Status */}
            <div className="text-sm text-gray-600">
              Game ID: {game.id.slice(-8).toUpperCase()} •{' '}
              Status: {game.status === 'playing' ? 'In Progress' : game.status}
            </div>
          </div>
        </div>
      </header>

      {/* Main Game Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className={cn(
          'grid gap-8',
          isTablet ? 'grid-cols-1' : 'grid-cols-4'
        )}>
          {/* Left Sidebar - Players */}
          {!isTablet && (
            <motion.aside
              className="col-span-1"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.3 }}
            >
              <div className="space-y-6">
                <TurnIndicator />
                <PlayersPanel />
              </div>
            </motion.aside>
          )}

          {/* Game Board Area */}
          <motion.div
            className={cn(
              isTablet ? 'col-span-1' : 'col-span-2'
            )}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: 0.1 }}
          >
            <div className="space-y-6">
              {/* Turn Indicator for tablet */}
              {isTablet && <TurnIndicator />}

              {/* Game Board */}
              <GameBoard />

              {/* Game Controls */}
              <div className="flex justify-center">
                <GameControls layout="horizontal" />
              </div>

              {/* Players Panel for tablet */}
              {isTablet && (
                <PlayersPanel compact />
              )}
            </div>
          </motion.div>

          {/* Right Sidebar - Game Info (Desktop only) */}
          {!isTablet && (
            <motion.aside
              className="col-span-1"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.3, delay: 0.2 }}
            >
              <div className="space-y-6">
                {/* Game Statistics */}
                <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
                  <h3 className="text-lg font-semibold text-gray-900 mb-3">
                    Game Stats
                  </h3>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-gray-600">Players:</span>
                      <span className="font-medium">{game.playerCount}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Status:</span>
                      <span className="font-medium capitalize">{game.status}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Started:</span>
                      <span className="font-medium">
                        {new Date(game.createdAt).toLocaleTimeString()}
                      </span>
                    </div>
                  </div>
                </div>

                {/* Rules Reminder */}
                <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
                  <h3 className="text-lg font-semibold text-gray-900 mb-3">
                    Quick Rules
                  </h3>
                  <ul className="text-sm text-gray-600 space-y-1">
                    <li>• Roll 6 to move pieces from home</li>
                    <li>• Roll 6 to get another turn</li>
                    <li>• Land on opponent to send them home</li>
                    <li>• Get all 4 pieces home to win</li>
                  </ul>
                </div>
              </div>
            </motion.aside>
          )}
        </div>
      </main>

      {/* Modals */}
      <VictoryModal
        isOpen={showVictoryModal}
        winner={winner}
        onClose={hideVictory}
        onNewGame={handleNewGame}
        onHome={handleBackToHome}
      />
      <GameMenuModal />

      {/* Floating Controls for desktop (optional) */}
      {!isMobile && !isTablet && (
        <GameControls layout="floating" />
      )}
    </div>
  )
}