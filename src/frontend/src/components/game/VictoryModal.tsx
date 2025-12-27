import React from 'react'
import { motion } from 'framer-motion'
import { Crown, Trophy, Star, Home, RotateCcw, Share2 } from 'lucide-react'
import confetti from 'canvas-confetti'
import { cn, formatDuration, getPlayerColorClasses } from '@/lib/utils'
import { Player } from '@/types'
import { useGameStore } from '@/stores/gameStore'
import { Modal, Button, Card, CardContent } from '@/components/ui'

interface VictoryModalProps {
  isOpen: boolean
  winner: Player | null
  onClose: () => void
  onNewGame?: () => void
  onHome?: () => void
}

export const VictoryModal: React.FC<VictoryModalProps> = ({
  isOpen,
  winner,
  onClose,
  onNewGame,
  onHome,
}) => {
  const { game, players, resetGame } = useGameStore()

  // Trigger confetti on victory
  React.useEffect(() => {
    if (isOpen && winner) {
      const duration = 3 * 1000
      const animationEnd = Date.now() + duration

      const runConfetti = () => {
        confetti({
          particleCount: 100,
          spread: 70,
          origin: { y: 0.6 }
        })

        if (Date.now() < animationEnd) {
          requestAnimationFrame(runConfetti)
        }
      }

      const timer = setTimeout(runConfetti, 300)
      return () => clearTimeout(timer)
    }
  }, [isOpen, winner])

  const handleNewGame = () => {
    resetGame()
    onNewGame?.()
    onClose()
  }

  const handleHome = () => {
    resetGame()
    onHome?.()
    onClose()
  }

  const handleShare = async () => {
    const shareData = {
      title: 'Ludo Victory!',
      text: `${winner?.name} won the Ludo game! 🎉`,
      url: window.location.href,
    }

    try {
      if (navigator.share) {
        await navigator.share(shareData)
      } else {
        // Fallback to clipboard
        const shareText = `${shareData.text} ${shareData.url}`
        await navigator.clipboard.writeText(shareText)
        // Show toast notification in real implementation
      }
    } catch (error) {
      console.warn('Sharing failed:', error)
    }
  }

  if (!winner || !game) return null

  const colorClasses = getPlayerColorClasses(winner.color)
  const gameDuration = game.createdAt ?
    Date.now() - new Date(game.createdAt).getTime() : 0

  // Calculate player rankings
  const playerRankings = [...players].sort((a, b) => {
    if (a.isWinner) return -1
    if (b.isWinner) return 1

    const aFinished = a.pieces.filter(p => p.isFinished).length
    const bFinished = b.pieces.filter(p => p.isFinished).length

    if (aFinished !== bFinished) return bFinished - aFinished

    // Additional tiebreakers could be added here
    return 0
  })

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      size="lg"
      showCloseButton={false}
      closeOnOverlayClick={false}
      closeOnEscape={false}
    >
      <div className="text-center space-y-6">
        {/* Victory Header */}
        <motion.div
          className="space-y-4"
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.2, duration: 0.5, ease: "easeOut" }}
        >
          {/* Trophy Icon */}
          <motion.div
            className="flex justify-center"
            animate={{
              rotate: [0, 10, -10, 10, 0],
              scale: [1, 1.1, 1],
            }}
            transition={{
              duration: 1,
              repeat: Infinity,
              repeatDelay: 2,
              ease: "easeInOut",
            }}
          >
            <div className="relative">
              <Trophy className="w-16 h-16 text-yellow-500" />
              <motion.div
                className="absolute inset-0 bg-yellow-400 rounded-full blur-md opacity-30"
                animate={{
                  scale: [1, 1.2, 1],
                  opacity: [0.3, 0.6, 0.3],
                }}
                transition={{
                  duration: 2,
                  repeat: Infinity,
                  ease: "easeInOut",
                }}
              />
            </div>
          </motion.div>

          {/* Victory Text */}
          <div>
            <motion.h1
              className="text-3xl font-bold text-gray-900 mb-2"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4 }}
            >
              🎉 Victory! 🎉
            </motion.h1>

            <motion.div
              className="flex items-center justify-center space-x-2"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.6 }}
            >
              <Crown className="w-6 h-6 text-yellow-500" />
              <span className="text-xl font-semibold text-gray-700">
                {winner.name} wins!
              </span>
              <Crown className="w-6 h-6 text-yellow-500" />
            </motion.div>
          </div>
        </motion.div>

        {/* Winner Stats */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.8 }}
        >
          <Card variant="elevated" className="bg-gradient-to-br from-yellow-50 to-yellow-100">
            <CardContent className="text-center space-y-3">
              {/* Winner Color */}
              <div className="flex items-center justify-center space-x-3">
                <div
                  className={cn(
                    'w-8 h-8 rounded-full border-2 border-white shadow-lg',
                    colorClasses.bg
                  )}
                />
                <span className="text-lg font-medium text-gray-800">
                  {winner.name}
                </span>
              </div>

              {/* Game Stats */}
              <div className="grid grid-cols-2 gap-4 pt-2">
                <div className="text-center">
                  <div className="text-2xl font-bold text-gray-900">
                    {winner.pieces.filter(p => p.isFinished).length}/4
                  </div>
                  <div className="text-sm text-gray-600">Pieces Finished</div>
                </div>

                <div className="text-center">
                  <div className="text-2xl font-bold text-gray-900">
                    {formatDuration(gameDuration)}
                  </div>
                  <div className="text-sm text-gray-600">Game Duration</div>
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        {/* Player Rankings */}
        <motion.div
          className="space-y-2"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 1.0 }}
        >
          <h3 className="text-lg font-semibold text-gray-900 mb-3">
            Final Rankings
          </h3>

          {playerRankings.map((player, index) => {
            const playerColorClasses = getPlayerColorClasses(player.color)
            const finishedPieces = player.pieces.filter(p => p.isFinished).length

            return (
              <motion.div
                key={player.id}
                className={cn(
                  'flex items-center justify-between p-3 rounded-lg border-2',
                  index === 0 && 'bg-yellow-50 border-yellow-300',
                  index === 1 && 'bg-gray-50 border-gray-300',
                  index === 2 && 'bg-orange-50 border-orange-300',
                  index >= 3 && 'bg-gray-25 border-gray-200'
                )}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 1.2 + index * 0.1 }}
              >
                <div className="flex items-center space-x-3">
                  {/* Rank */}
                  <div className="flex items-center justify-center w-8 h-8 rounded-full bg-white border border-gray-300">
                    {index === 0 && <Crown className="w-4 h-4 text-yellow-500" />}
                    {index === 1 && <Star className="w-4 h-4 text-gray-500" />}
                    {index === 2 && <Star className="w-4 h-4 text-orange-500" />}
                    {index >= 3 && <span className="text-sm font-medium">{index + 1}</span>}
                  </div>

                  {/* Player Info */}
                  <div
                    className={cn(
                      'w-6 h-6 rounded-full border border-white shadow-sm',
                      playerColorClasses.bg
                    )}
                  />
                  <span className="font-medium text-gray-800">{player.name}</span>
                </div>

                {/* Score */}
                <div className="text-right">
                  <div className="font-semibold text-gray-900">
                    {finishedPieces}/4
                  </div>
                  <div className="text-xs text-gray-600">finished</div>
                </div>
              </motion.div>
            )
          })}
        </motion.div>

        {/* Action Buttons */}
        <motion.div
          className="flex gap-3 pt-4"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 1.6 }}
        >
          <Button
            variant="primary"
            className="flex-1"
            onClick={handleNewGame}
          >
            <RotateCcw className="w-4 h-4 mr-2" />
            New Game
          </Button>

          <Button
            variant="secondary"
            className="flex-1"
            onClick={handleShare}
          >
            <Share2 className="w-4 h-4 mr-2" />
            Share
          </Button>

          <Button
            variant="outline"
            className="flex-1"
            onClick={handleHome}
          >
            <Home className="w-4 h-4 mr-2" />
            Home
          </Button>
        </motion.div>

        {/* Continue Button */}
        <motion.div
          className="pt-2"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 2.0 }}
        >
          <Button
            variant="ghost"
            onClick={onClose}
            className="text-sm text-gray-500"
          >
            Close
          </Button>
        </motion.div>
      </div>
    </Modal>
  )
}

// Minimal victory notification (for quick games)
export const VictoryNotification: React.FC<{
  winner: Player
  isVisible: boolean
  onDismiss: () => void
}> = ({ winner, isVisible, onDismiss }) => {
  const colorClasses = getPlayerColorClasses(winner.color)

  React.useEffect(() => {
    if (isVisible) {
      const timer = setTimeout(onDismiss, 3000)
      return () => clearTimeout(timer)
    }
  }, [isVisible, onDismiss])

  if (!isVisible) return null

  return (
    <motion.div
      className="fixed top-4 right-4 z-50"
      initial={{ opacity: 0, scale: 0.8, x: 100 }}
      animate={{ opacity: 1, scale: 1, x: 0 }}
      exit={{ opacity: 0, scale: 0.8, x: 100 }}
      transition={{ duration: 0.3, ease: "easeOut" }}
    >
      <Card className="bg-white shadow-xl border-l-4 border-l-yellow-400">
        <CardContent className="flex items-center space-x-3 py-3">
          <Trophy className="w-6 h-6 text-yellow-500" />
          <div>
            <div className="font-semibold text-gray-900">Victory!</div>
            <div className="text-sm text-gray-600">
              {winner.name} wins the game
            </div>
          </div>
          <div
            className={cn(
              'w-6 h-6 rounded-full border border-white shadow-sm',
              colorClasses.bg
            )}
          />
        </CardContent>
      </Card>
    </motion.div>
  )
}