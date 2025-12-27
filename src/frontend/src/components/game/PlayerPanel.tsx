import React from 'react'
import { motion } from 'framer-motion'
import { Crown, Users } from 'lucide-react'
import { cn, getPlayerColorClasses, pluralize } from '@/lib/utils'
import { Player, PlayerColor } from '@/types'
import { useGameStore } from '@/stores/gameStore'
import { Card, CardContent } from '@/components/ui'

interface PlayerPanelProps {
  player: Player
  isCurrentPlayer?: boolean
  showStats?: boolean
  className?: string
}

export const PlayerPanel: React.FC<PlayerPanelProps> = ({
  player,
  isCurrentPlayer = false,
  showStats = true,
  className,
}) => {
  const colorClasses = getPlayerColorClasses(player.color)
  const finishedPieces = player.pieces.filter(piece => piece.isFinished).length
  const homePieces = player.pieces.filter(piece => piece.isHome).length
  const activePieces = player.pieces.filter(piece => !piece.isHome && !piece.isFinished).length

  return (
    <motion.div
      className={cn(className)}
      layout
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      whileHover={{ scale: 1.02 }}
    >
      <Card
        variant={isCurrentPlayer ? "elevated" : "default"}
        padding="md"
        className={cn(
          'transition-all duration-300',
          isCurrentPlayer && 'ring-2 ring-primary-400 shadow-lg',
          player.isWinner && 'ring-2 ring-yellow-400 bg-yellow-50'
        )}
      >
        <CardContent className="space-y-3">
          {/* Player header */}
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              {/* Color indicator */}
              <div
                className={cn(
                  'w-6 h-6 rounded-full border-2 border-white shadow-md',
                  colorClasses.bg
                )}
              />

              {/* Player name and status */}
              <div>
                <h3 className={cn(
                  'font-semibold text-sm',
                  isCurrentPlayer && 'text-primary-700'
                )}>
                  {player.name}
                  {isCurrentPlayer && (
                    <span className="ml-2 text-xs bg-primary-100 text-primary-700 px-2 py-0.5 rounded-full">
                      Current
                    </span>
                  )}
                </h3>

                {player.isWinner && (
                  <div className="flex items-center text-yellow-600 text-xs mt-1">
                    <Crown className="w-3 h-3 mr-1" />
                    Winner!
                  </div>
                )}
              </div>
            </div>

            {/* Active indicator */}
            {isCurrentPlayer && (
              <motion.div
                className="w-3 h-3 bg-green-400 rounded-full"
                animate={{
                  scale: [1, 1.2, 1],
                  opacity: [0.7, 1, 0.7],
                }}
                transition={{
                  duration: 1.5,
                  repeat: Infinity,
                  ease: "easeInOut",
                }}
              />
            )}
          </div>

          {/* Player stats */}
          {showStats && (
            <div className="grid grid-cols-3 gap-2 text-xs">
              <div className="text-center p-2 bg-gray-50 rounded-md">
                <div className="font-semibold text-gray-900">{homePieces}</div>
                <div className="text-gray-600">Home</div>
              </div>
              <div className="text-center p-2 bg-blue-50 rounded-md">
                <div className="font-semibold text-blue-900">{activePieces}</div>
                <div className="text-blue-600">Active</div>
              </div>
              <div className="text-center p-2 bg-green-50 rounded-md">
                <div className="font-semibold text-green-900">{finishedPieces}</div>
                <div className="text-green-600">Finished</div>
              </div>
            </div>
          )}

          {/* Progress bar */}
          <div className="space-y-1">
            <div className="flex justify-between text-xs text-gray-600">
              <span>Progress</span>
              <span>{Math.round((finishedPieces / 4) * 100)}%</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <motion.div
                className={cn('h-2 rounded-full', colorClasses.bg)}
                initial={{ width: 0 }}
                animate={{ width: `${(finishedPieces / 4) * 100}%` }}
                transition={{ duration: 0.5, ease: "easeOut" }}
              />
            </div>
          </div>

          {/* Special status indicators */}
          {isCurrentPlayer && (
            <motion.div
              className="text-xs text-center text-primary-600 font-medium"
              animate={{ opacity: [0.5, 1, 0.5] }}
              transition={{ duration: 1.5, repeat: Infinity }}
            >
              Your turn
            </motion.div>
          )}
        </CardContent>
      </Card>
    </motion.div>
  )
}

// Compact player indicator for mobile
export const CompactPlayerIndicator: React.FC<{
  player: Player
  isCurrentPlayer?: boolean
  className?: string
}> = ({ player, isCurrentPlayer = false, className }) => {
  const colorClasses = getPlayerColorClasses(player.color)
  const finishedPieces = player.pieces.filter(piece => piece.isFinished).length

  return (
    <motion.div
      className={cn(
        'flex items-center space-x-2 p-2 rounded-lg',
        isCurrentPlayer && 'bg-primary-50 ring-1 ring-primary-300',
        player.isWinner && 'bg-yellow-50 ring-1 ring-yellow-300',
        className
      )}
      whileHover={{ scale: 1.02 }}
    >
      {/* Color indicator */}
      <div
        className={cn(
          'w-4 h-4 rounded-full border border-white shadow-sm',
          colorClasses.bg
        )}
      />

      {/* Player info */}
      <div className="flex-1 min-w-0">
        <div className="flex items-center space-x-1">
          <span className="text-sm font-medium truncate">{player.name}</span>
          {player.isWinner && <Crown className="w-3 h-3 text-yellow-500" />}
        </div>

        {/* Progress indicator */}
        <div className="w-full bg-gray-200 rounded-full h-1 mt-1">
          <div
            className={cn('h-1 rounded-full', colorClasses.bg)}
            style={{ width: `${(finishedPieces / 4) * 100}%` }}
          />
        </div>
      </div>

      {/* Current player indicator */}
      {isCurrentPlayer && (
        <motion.div
          className="w-2 h-2 bg-green-400 rounded-full"
          animate={{
            scale: [1, 1.5, 1],
            opacity: [0.7, 1, 0.7],
          }}
          transition={{
            duration: 1,
            repeat: Infinity,
            ease: "easeInOut",
          }}
        />
      )}
    </motion.div>
  )
}

// All players panel
export const PlayersPanel: React.FC<{
  className?: string
  compact?: boolean
}> = ({ className, compact = false }) => {
  const { players, getCurrentPlayer } = useGameStore()
  const currentPlayer = getCurrentPlayer()

  if (compact) {
    return (
      <div className={cn('space-y-2', className)}>
        {players.map(player => (
          <CompactPlayerIndicator
            key={player.id}
            player={player}
            isCurrentPlayer={currentPlayer?.id === player.id}
          />
        ))}
      </div>
    )
  }

  return (
    <div className={cn('grid gap-3', className)}>
      {players.map(player => (
        <PlayerPanel
          key={player.id}
          player={player}
          isCurrentPlayer={currentPlayer?.id === player.id}
        />
      ))}
    </div>
  )
}

// Team overview (for game summary)
export const TeamOverview: React.FC<{
  players: Player[]
  showWinner?: boolean
  className?: string
}> = ({ players, showWinner = true, className }) => {
  const winner = players.find(p => p.isWinner)
  const totalPieces = players.length * 4
  const finishedPieces = players.reduce((total, player) =>
    total + player.pieces.filter(piece => piece.isFinished).length, 0
  )

  return (
    <Card className={cn('', className)}>
      <CardContent className="space-y-4">
        {/* Game overview */}
        <div className="text-center">
          <h3 className="text-lg font-semibold text-gray-900">
            {showWinner && winner ? 'Game Complete!' : 'Game in Progress'}
          </h3>

          {showWinner && winner && (
            <div className="flex items-center justify-center space-x-2 mt-2">
              <Crown className="w-5 h-5 text-yellow-500" />
              <span className="text-yellow-700 font-medium">
                {winner.name} wins!
              </span>
              <Crown className="w-5 h-5 text-yellow-500" />
            </div>
          )}

          <p className="text-sm text-gray-600 mt-2">
            {pluralize(players.length, 'player')} • {finishedPieces}/{totalPieces} pieces finished
          </p>
        </div>

        {/* Players list */}
        <div className="space-y-2">
          <h4 className="text-sm font-medium text-gray-700 flex items-center">
            <Users className="w-4 h-4 mr-1" />
            Players
          </h4>

          {players
            .sort((a, b) => {
              if (a.isWinner) return -1
              if (b.isWinner) return 1
              const aFinished = a.pieces.filter(p => p.isFinished).length
              const bFinished = b.pieces.filter(p => p.isFinished).length
              return bFinished - aFinished
            })
            .map((player, index) => (
              <CompactPlayerIndicator
                key={player.id}
                player={player}
                className={player.isWinner ? 'bg-yellow-50' : ''}
              />
            ))
          }
        </div>
      </CardContent>
    </Card>
  )
}