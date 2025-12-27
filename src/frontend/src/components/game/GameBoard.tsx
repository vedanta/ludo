import React from 'react'
import { motion } from 'framer-motion'
import { cn } from '@/lib/utils'
import { PlayerColor, Player, Piece } from '@/types'
import { useGameStore } from '@/stores/gameStore'
import { GamePiece, PieceContainer } from './GamePiece'

interface GameBoardProps {
  className?: string
}

// Board layout configuration
const BOARD_SIZE = 15
const HOME_AREAS = {
  red: { startRow: 0, startCol: 0, rows: 6, cols: 6 },
  green: { startRow: 0, startCol: 9, rows: 6, cols: 6 },
  blue: { startRow: 9, startCol: 9, rows: 6, cols: 6 },
  yellow: { startRow: 9, startCol: 0, rows: 6, cols: 6 },
}

const PATH_SQUARES = [
  // Define the path around the board (simplified for demo)
  // This would contain all 52 path squares in proper order
  { row: 6, col: 1, type: 'start', color: 'red' as PlayerColor },
  { row: 6, col: 2, type: 'normal' },
  { row: 6, col: 3, type: 'normal' },
  { row: 6, col: 4, type: 'normal' },
  { row: 6, col: 5, type: 'normal' },
  { row: 6, col: 6, type: 'safe' },
  // ... more path squares would be defined here
  // For brevity, showing simplified version
]

interface BoardSquareProps {
  row: number
  col: number
  type: 'home' | 'path' | 'safe' | 'start' | 'finish' | 'center'
  color?: PlayerColor
  pieces: Piece[]
  onSquareClick?: (row: number, col: number) => void
  isHighlighted?: boolean
}

const BoardSquare: React.FC<BoardSquareProps> = ({
  row,
  col,
  type,
  color,
  pieces,
  onSquareClick,
  isHighlighted = false,
}) => {
  const { players } = useGameStore()

  const getSquareClasses = () => {
    const baseClasses = 'relative aspect-square border transition-all duration-200 flex items-center justify-center'

    switch (type) {
      case 'home':
        return cn(baseClasses, 'bg-gray-100 border-gray-300 border-2')
      case 'path':
        return cn(baseClasses, 'bg-white border-gray-200')
      case 'safe':
        return cn(baseClasses, 'bg-gray-50 border-gray-300 border-2')
      case 'start':
        return cn(
          baseClasses,
          'border-2',
          color === 'red' && 'bg-red-100 border-red-300',
          color === 'green' && 'bg-green-100 border-green-300',
          color === 'blue' && 'bg-blue-100 border-blue-300',
          color === 'yellow' && 'bg-yellow-100 border-yellow-300'
        )
      case 'finish':
        return cn(
          baseClasses,
          'border-2',
          color === 'red' && 'bg-red-200 border-red-400',
          color === 'green' && 'bg-green-200 border-green-400',
          color === 'blue' && 'bg-blue-200 border-blue-400',
          color === 'yellow' && 'bg-yellow-200 border-yellow-400'
        )
      case 'center':
        return cn(baseClasses, 'bg-gradient-to-br from-primary-400 to-primary-600 border-primary-500 border-2')
      default:
        return cn(baseClasses, 'bg-gray-100 border-gray-200')
    }
  }

  const handleClick = () => {
    if (onSquareClick) {
      onSquareClick(row, col)
    }
  }

  return (
    <motion.div
      className={cn(
        getSquareClasses(),
        isHighlighted && 'ring-2 ring-primary-400 ring-inset',
        onSquareClick && 'cursor-pointer hover:bg-opacity-80'
      )}
      onClick={handleClick}
      whileHover={onSquareClick ? { scale: 1.02 } : {}}
      layout
    >
      {/* Render pieces on this square */}
      {pieces.length > 0 && (
        <div className={cn(
          'flex items-center justify-center',
          pieces.length === 1 && 'w-full h-full',
          pieces.length === 2 && 'grid grid-cols-2 gap-0.5 w-full h-full p-1',
          pieces.length === 3 && 'grid grid-cols-2 gap-0.5 w-full h-full p-1',
          pieces.length >= 4 && 'grid grid-cols-2 gap-0.5 w-full h-full p-1'
        )}>
          {pieces.slice(0, 4).map((piece) => {
            const player = players.find(p => p.id === piece.playerId)
            return player ? (
              <GamePiece
                key={piece.id}
                piece={piece}
                playerColor={player.color}
                size={pieces.length === 1 ? 'md' : 'sm'}
                canMove={piece.canMove}
              />
            ) : null
          })}
          {pieces.length > 4 && (
            <div className="text-xs font-bold text-gray-600">
              +{pieces.length - 4}
            </div>
          )}
        </div>
      )}

      {/* Square type indicator */}
      {type === 'safe' && pieces.length === 0 && (
        <div className="w-3 h-3 bg-green-500 rounded-full opacity-60" />
      )}
      {type === 'start' && pieces.length === 0 && (
        <div className="w-4 h-4 bg-current rounded-full opacity-40" />
      )}
      {type === 'center' && (
        <div className="text-white font-bold text-xs">LUDO</div>
      )}
    </motion.div>
  )
}

// Home area component for each player
interface HomeAreaProps {
  player: Player
  pieces: Piece[]
  className?: string
}

const HomeArea: React.FC<HomeAreaProps> = ({ player, pieces, className }) => {
  const homePieces = pieces.filter(piece => piece.isHome)
  const { selectPiece } = useGameStore()

  return (
    <div className={cn(
      'grid grid-cols-2 gap-2 p-4 rounded-lg border-2 border-opacity-50',
      player.color === 'red' && 'bg-red-50 border-red-300',
      player.color === 'green' && 'bg-green-50 border-green-300',
      player.color === 'blue' && 'bg-blue-50 border-blue-300',
      player.color === 'yellow' && 'bg-yellow-50 border-yellow-300',
      className
    )}>
      {/* Player name */}
      <div className="col-span-2 text-center font-medium text-sm mb-2">
        {player.name}
      </div>

      {/* Home positions */}
      {Array.from({ length: 4 }, (_, index) => {
        const piece = homePieces.find(p => p.pieceIndex === index)
        return (
          <PieceContainer
            key={index}
            position="home"
            isEmpty={!piece}
            onClick={piece?.canMove ? () => selectPiece(piece.id) : undefined}
          >
            {piece && (
              <GamePiece
                piece={piece}
                playerColor={player.color}
                canMove={piece.canMove}
                onClick={selectPiece}
              />
            )}
          </PieceContainer>
        )
      })}
    </div>
  )
}

export const GameBoard: React.FC<GameBoardProps> = ({ className }) => {
  const { players } = useGameStore()

  // Create board grid
  const createBoard = () => {
    const board: JSX.Element[] = []

    for (let row = 0; row < BOARD_SIZE; row++) {
      for (let col = 0; col < BOARD_SIZE; col++) {
        const squareId = `${row}-${col}`
        let squareType: BoardSquareProps['type'] = 'path'
        let squareColor: PlayerColor | undefined
        let pieces: Piece[] = []

        // Determine square type and get pieces on this square
        if (row === 7 && col === 7) {
          squareType = 'center'
        } else {
          // Add logic to determine if square is home, path, safe, start, or finish
          // This is simplified for demo purposes
          squareType = 'path'
        }

        // Get pieces for this position
        players.forEach(player => {
          player.pieces.forEach(piece => {
            // This would need proper position mapping
            // For now, we'll only show pieces in home areas
          })
        })

        board.push(
          <BoardSquare
            key={squareId}
            row={row}
            col={col}
            type={squareType}
            color={squareColor}
            pieces={pieces}
          />
        )
      }
    }

    return board
  }

  return (
    <div className={cn('w-full max-w-2xl mx-auto p-4', className)}>
      {/* Main board container */}
      <div className="relative bg-white rounded-xl shadow-lg border-2 border-gray-200 overflow-hidden">
        {/* Top home areas */}
        <div className="flex justify-between p-4 bg-gray-50 border-b border-gray-200">
          {players.slice(0, 2).map(player => (
            <HomeArea
              key={player.id}
              player={player}
              pieces={player.pieces}
              className="w-32"
            />
          ))}
        </div>

        {/* Central game board */}
        <div className="p-4">
          <div className="grid grid-cols-15 gap-0 bg-gray-100 rounded-lg border border-gray-300">
            {createBoard()}
          </div>
        </div>

        {/* Bottom home areas */}
        <div className="flex justify-between p-4 bg-gray-50 border-t border-gray-200">
          {players.slice(2, 4).map(player => (
            <HomeArea
              key={player.id}
              player={player}
              pieces={player.pieces}
              className="w-32"
            />
          ))}
        </div>

        {/* Game status overlay */}
        <motion.div
          className="absolute inset-0 pointer-events-none"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.3 }}
        >
          {/* Winner celebration overlay */}
          {/* This would be rendered when game is complete */}
        </motion.div>
      </div>

      {/* Responsive design for mobile */}
      <style jsx>{`
        @media (max-width: 768px) {
          .grid-cols-15 {
            grid-template-columns: repeat(15, 1fr);
            font-size: 0.75rem;
          }
        }
      `}</style>
    </div>
  )
}

// Simplified board for mobile/demo
export const SimplifiedGameBoard: React.FC<GameBoardProps> = ({ className }) => {
  const { players, currentDiceValue, getCurrentPlayer } = useGameStore()
  const currentPlayer = getCurrentPlayer()

  return (
    <div className={cn('w-full max-w-lg mx-auto p-4', className)}>
      {/* Current player indicator */}
      {currentPlayer && (
        <motion.div
          className={cn(
            'text-center p-4 rounded-lg mb-4 border-2',
            currentPlayer.color === 'red' && 'bg-red-50 border-red-300 text-red-800',
            currentPlayer.color === 'green' && 'bg-green-50 border-green-300 text-green-800',
            currentPlayer.color === 'blue' && 'bg-blue-50 border-blue-300 text-blue-800',
            currentPlayer.color === 'yellow' && 'bg-yellow-50 border-yellow-300 text-yellow-800'
          )}
          layout
        >
          <h3 className="font-semibold">Current Player: {currentPlayer.name}</h3>
          {currentDiceValue && (
            <p className="text-sm mt-1">Rolled: {currentDiceValue}</p>
          )}
        </motion.div>
      )}

      {/* Simplified player areas */}
      <div className="grid grid-cols-2 gap-4">
        {players.map(player => (
          <HomeArea
            key={player.id}
            player={player}
            pieces={player.pieces}
          />
        ))}
      </div>
    </div>
  )
}