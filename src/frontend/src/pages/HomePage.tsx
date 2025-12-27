import React, { useState } from 'react'
import { motion } from 'framer-motion'
import { useNavigate } from 'react-router-dom'
import { Play, Users, Settings, Info, Gamepad2 } from 'lucide-react'
import { cn } from '@/lib/utils'
import { useGameStore } from '@/stores/gameStore'
import { Button, Card, CardHeader, CardTitle, CardContent, Modal, Input } from '@/components/ui'
import { PlayerColor, GameSettings } from '@/types'

const PLAYER_COLORS: PlayerColor[] = ['red', 'green', 'blue', 'yellow']

interface PlayerSetupData {
  name: string
  color: PlayerColor
}

export const HomePage: React.FC = () => {
  const [showNewGameModal, setShowNewGameModal] = useState(false)
  const [showSettingsModal, setShowSettingsModal] = useState(false)
  const [testCounter, setTestCounter] = useState(0) // Test useState
  const [playerCount, setPlayerCount] = useState(2)
  const [players, setPlayers] = useState<PlayerSetupData[]>([
    { name: '', color: 'red' },
    { name: '', color: 'green' },
  ])

  const navigate = useNavigate()
  const { createGame, isLoading, error, game } = useGameStore()

  // Update players when count changes
  React.useEffect(() => {
    setPlayers(prev => {
      const newPlayers = [...prev]

      // Add players if count increased
      while (newPlayers.length < playerCount) {
        const availableColors = PLAYER_COLORS.filter(
          color => !newPlayers.some(p => p.color === color)
        )
        newPlayers.push({
          name: '',
          color: availableColors[0] || 'red',
        })
      }

      // Remove players if count decreased
      while (newPlayers.length > playerCount) {
        newPlayers.pop()
      }

      return newPlayers
    })
  }, [playerCount])

  const handleStartGame = async () => {
    console.log('🎮 START GAME CLICKED!')
    console.log('Player count:', playerCount)
    console.log('Players:', players)

    const playerNames = players.map((p, i) => p.name.trim() || `Player ${i + 1}`)
    console.log('Mapped player names:', playerNames)

    try {
      console.log('🚀 Calling createGame...')
      await createGame(playerCount, playerNames, {
        animationSpeed: 'normal',
        soundEnabled: true,
        showMoveHints: true,
        autoPassTurn: false,
      })
      console.log('✅ Game created successfully!')
      setShowNewGameModal(false)
      console.log('📱 Modal closed, navigating to game...')
      navigate('/game')
    } catch (err) {
      console.error('❌ Failed to create game:', err)
      alert('Error creating game: ' + err.message)
    }
  }

  const handlePlayerNameChange = (index: number, name: string) => {
    setPlayers(prev => prev.map((p, i) =>
      i === index ? { ...p, name } : p
    ))
  }

  const handlePlayerColorChange = (index: number, color: PlayerColor) => {
    // Swap colors if the new color is already taken
    setPlayers(prev => {
      const existingIndex = prev.findIndex(p => p.color === color)
      const newPlayers = [...prev]

      if (existingIndex !== -1 && existingIndex !== index) {
        // Swap colors
        newPlayers[existingIndex] = { ...newPlayers[existingIndex], color: prev[index].color }
      }

      newPlayers[index] = { ...newPlayers[index], color }
      return newPlayers
    })
  }

  // Debug modal state changes
  React.useEffect(() => {
    console.log('showNewGameModal changed to:', showNewGameModal)
  }, [showNewGameModal])

  // Redirect to game if one exists
  React.useEffect(() => {
    console.log('Game state changed:', { game: game?.id, status: game?.status })
    if (game && game.status !== 'finished') {
      navigate('/game')
    }
  }, [game, navigate])


  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-secondary-50">
      {/* Header */}
      <header className="relative overflow-hidden bg-white shadow-sm">
        <div className="absolute inset-0 bg-gradient-to-r from-primary-600 to-secondary-600 opacity-5" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="text-center">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, ease: "easeOut" }}
            >
              <h1 className="text-4xl md:text-6xl font-bold text-gray-900 mb-4">
                Premium Ludo
              </h1>
              <p className="text-xl md:text-2xl text-gray-600 mb-2">
                Elegant. Ad-Free. Designed for Adults.
              </p>
              <p className="text-lg text-gray-500">
                The first premium Ludo game that respects your time and attention.
              </p>
            </motion.div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid gap-8 md:grid-cols-2 lg:grid-cols-3">
          {/* New Game Card */}
          <motion.div
            className="lg:col-span-2"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2, duration: 0.6 }}
          >
            <Card variant="elevated" className="h-full">
              <CardHeader>
                <CardTitle className="flex items-center text-2xl">
                  <Play className="w-8 h-8 mr-3 text-primary-600" />
                  Start Playing
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-6">
                <div>
                  <p className="text-gray-600 mb-6">
                    Experience the classic board game with premium design and smooth gameplay.
                    No ads, no distractions - just pure gaming enjoyment.
                  </p>

                  <div className="space-y-4">
                    {/* Debug info */}
                    <div className="text-xs bg-yellow-100 p-2 rounded mb-2">
                      Modal state: {showNewGameModal ? 'OPEN' : 'CLOSED'} | Loading: {isLoading ? 'YES' : 'NO'} | Test Counter: {testCounter}
                    </div>

                    {/* Test useState functionality */}
                    <button
                      className="w-full bg-green-500 text-white p-2 rounded mb-2"
                      onClick={() => {
                        console.log('Test counter before:', testCounter)
                        setTestCounter(prev => prev + 1)
                        console.log('setTestCounter called')
                      }}
                    >
                      Test Counter: {testCounter} (Click to increment)
                    </button>

                    {/* Simple click test */}
                    <button
                      className="w-full bg-red-500 text-white p-2 rounded mb-2"
                      onClick={() => alert('RED SIMPLE CLICK WORKS!')}
                    >
                      RED SIMPLE TEST (should alert)
                    </button>

                    {/* Direct modal state test */}
                    <button
                      className="w-full bg-purple-500 text-white p-2 rounded mb-2"
                      onClick={() => alert('PURPLE SIMPLE CLICK WORKS!')}
                      style={{ pointerEvents: 'auto', zIndex: 9999 }}
                    >
                      PURPLE SIMPLE TEST (should alert)
                    </button>

                    {/* Test Simple Modal State Update */}
                    <button
                      className="w-full bg-blue-500 text-white p-4 rounded text-lg"
                      onClick={() => setShowNewGameModal(true)}
                    >
                      SIMPLE MODAL OPEN TEST
                    </button>

                    <Button
                      size="lg"
                      className="w-full text-lg py-4"
                      onClick={() => alert('REACT BUTTON WORKS!')}
                    >
                      <Gamepad2 className="w-5 h-5 mr-2" />
                      REACT BUTTON TEST (should alert)
                    </Button>

                    {game && game.status !== 'finished' && (
                      <Button
                        variant="outline"
                        size="lg"
                        className="w-full text-lg py-4"
                        onClick={() => navigate('/game')}
                      >
                        Resume Game
                      </Button>
                    )}
                  </div>
                </div>

                {error && (
                  <motion.div
                    className="p-4 bg-red-50 border border-red-200 rounded-lg text-red-700"
                    initial={{ opacity: 0, scale: 0.95 }}
                    animate={{ opacity: 1, scale: 1 }}
                  >
                    {error}
                  </motion.div>
                )}
              </CardContent>
            </Card>
          </motion.div>

          {/* Features Card */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4, duration: 0.6 }}
          >
            <Card className="h-full">
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Info className="w-6 h-6 mr-2 text-primary-600" />
                  Features
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="space-y-3 text-sm">
                  <li className="flex items-start">
                    <span className="w-2 h-2 bg-primary-600 rounded-full mt-2 mr-3 flex-shrink-0" />
                    <span>Premium, ad-free experience</span>
                  </li>
                  <li className="flex items-start">
                    <span className="w-2 h-2 bg-primary-600 rounded-full mt-2 mr-3 flex-shrink-0" />
                    <span>Smooth 60fps animations</span>
                  </li>
                  <li className="flex items-start">
                    <span className="w-2 h-2 bg-primary-600 rounded-full mt-2 mr-3 flex-shrink-0" />
                    <span>Local multiplayer (2-4 players)</span>
                  </li>
                  <li className="flex items-start">
                    <span className="w-2 h-2 bg-primary-600 rounded-full mt-2 mr-3 flex-shrink-0" />
                    <span>Mobile & desktop optimized</span>
                  </li>
                  <li className="flex items-start">
                    <span className="w-2 h-2 bg-primary-600 rounded-full mt-2 mr-3 flex-shrink-0" />
                    <span>Accessibility compliant</span>
                  </li>
                  <li className="flex items-start">
                    <span className="w-2 h-2 bg-primary-600 rounded-full mt-2 mr-3 flex-shrink-0" />
                    <span>Elegant, minimal design</span>
                  </li>
                </ul>
              </CardContent>
            </Card>
          </motion.div>
        </div>

        {/* How to Play Section */}
        <motion.section
          className="mt-16"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6, duration: 0.6 }}
        >
          <h2 className="text-3xl font-bold text-gray-900 text-center mb-8">
            How to Play
          </h2>
          <div className="grid gap-6 md:grid-cols-3">
            <Card>
              <CardContent className="text-center p-6">
                <div className="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <span className="text-2xl font-bold text-primary-600">1</span>
                </div>
                <h3 className="font-semibold mb-2">Setup Players</h3>
                <p className="text-sm text-gray-600">
                  Choose 2-4 players and assign names and colors for each player.
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="text-center p-6">
                <div className="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <span className="text-2xl font-bold text-primary-600">2</span>
                </div>
                <h3 className="font-semibold mb-2">Roll & Move</h3>
                <p className="text-sm text-gray-600">
                  Take turns rolling the dice and moving your pieces around the board.
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="text-center p-6">
                <div className="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <span className="text-2xl font-bold text-primary-600">3</span>
                </div>
                <h3 className="font-semibold mb-2">Win the Race</h3>
                <p className="text-sm text-gray-600">
                  First player to get all 4 pieces home wins the game!
                </p>
              </CardContent>
            </Card>
          </div>
        </motion.section>
      </main>

      {/* New Game Modal */}
      {console.log('Rendering modal with showNewGameModal:', showNewGameModal)}
      {showNewGameModal && <div className="fixed top-4 right-4 bg-red-500 text-white p-2 z-50">MODAL SHOULD BE OPEN</div>}
      <Modal
        isOpen={showNewGameModal}
        onClose={() => {
          console.log('Modal close clicked')
          setShowNewGameModal(false)
        }}
        title="Start New Game"
        description="Configure your game settings and players"
        size="lg"
      >
        <div className="space-y-6">
          {/* Player Count */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Number of Players
            </label>
            <div className="grid grid-cols-3 gap-2">
              {[2, 3, 4].map(count => (
                <button
                  key={count}
                  className={cn(
                    'p-3 border-2 rounded-lg text-center transition-all',
                    playerCount === count
                      ? 'border-primary-500 bg-primary-50 text-primary-700'
                      : 'border-gray-200 hover:border-gray-300'
                  )}
                  onClick={() => setPlayerCount(count)}
                >
                  <Users className="w-5 h-5 mx-auto mb-1" />
                  {count} Players
                </button>
              ))}
            </div>
          </div>

          {/* Player Setup */}
          <div>
            <h3 className="text-sm font-medium text-gray-700 mb-3">
              Player Setup
            </h3>
            <div className="space-y-3">
              {players.map((player, index) => (
                <div key={index} className="flex items-center space-x-3">
                  {/* Color Selector */}
                  <div className="flex space-x-1">
                    {PLAYER_COLORS.map(color => (
                      <button
                        key={color}
                        className={cn(
                          'w-8 h-8 rounded-full border-2 transition-all',
                          color === 'red' && 'bg-ludo-red',
                          color === 'green' && 'bg-ludo-green',
                          color === 'blue' && 'bg-ludo-blue',
                          color === 'yellow' && 'bg-ludo-yellow',
                          player.color === color
                            ? 'border-gray-800 scale-110'
                            : 'border-gray-300 hover:scale-105'
                        )}
                        onClick={() => handlePlayerColorChange(index, color)}
                      />
                    ))}
                  </div>

                  {/* Name Input */}
                  <Input
                    placeholder={`Player ${index + 1}`}
                    value={player.name}
                    onChange={(e) => handlePlayerNameChange(index, e.target.value)}
                    className="flex-1"
                  />
                </div>
              ))}
            </div>
          </div>

          {/* Test Modal Button */}
          <button
            className="w-full bg-red-500 text-white p-2 rounded mb-4"
            onClick={() => alert('MODAL BUTTON WORKS!')}
          >
            TEST MODAL BUTTON (should alert)
          </button>

          {/* Start Game Button */}
          <div className="flex gap-3 pt-4">
            <Button
              variant="secondary"
              className="flex-1"
              onClick={() => {
                console.log('🚫 Cancel clicked')
                setShowNewGameModal(false)
              }}
            >
              Cancel
            </Button>
            <Button
              className="flex-1"
              onClick={handleStartGame}
              isLoading={isLoading}
              disabled={isLoading}
            >
              Start Game (Real Function)
            </Button>
          </div>
        </div>
      </Modal>

      {/* Settings Modal */}
      <Modal
        isOpen={showSettingsModal}
        onClose={() => setShowSettingsModal(false)}
        title="Game Settings"
        size="md"
      >
        <div className="space-y-4">
          <p className="text-gray-600">Game settings will be available here.</p>
          <Button onClick={() => setShowSettingsModal(false)}>
            Close
          </Button>
        </div>
      </Modal>
    </div>
  )
}