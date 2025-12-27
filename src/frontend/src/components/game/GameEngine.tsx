import React from 'react'
import { Player, Piece, Move, PlayerColor } from '@/types'

// Game constants
export const BOARD_POSITIONS = {
  HOME_START: {
    red: { row: 1, col: 1 },
    green: { row: 1, col: 9 },
    blue: { row: 9, col: 9 },
    yellow: { row: 9, col: 1 },
  },
  GAME_START: {
    red: { row: 6, col: 1 },
    green: { row: 1, col: 8 },
    blue: { row: 8, col: 13 },
    yellow: { row: 13, col: 6 },
  },
  HOME_LANE: {
    red: [{ row: 7, col: 2 }, { row: 7, col: 3 }, { row: 7, col: 4 }, { row: 7, col: 5 }, { row: 7, col: 6 }],
    green: [{ row: 2, col: 7 }, { row: 3, col: 7 }, { row: 4, col: 7 }, { row: 5, col: 7 }, { row: 6, col: 7 }],
    blue: [{ row: 7, col: 12 }, { row: 7, col: 11 }, { row: 7, col: 10 }, { row: 7, col: 9 }, { row: 7, col: 8 }],
    yellow: [{ row: 12, col: 7 }, { row: 11, col: 7 }, { row: 10, col: 7 }, { row: 9, col: 7 }, { row: 8, col: 7 }],
  }
}

// Main board path (52 squares around the board)
export const MAIN_PATH = [
  // Starting from red start position, going clockwise
  { row: 6, col: 1 }, { row: 5, col: 1 }, { row: 4, col: 1 }, { row: 3, col: 1 }, { row: 2, col: 1 }, { row: 1, col: 1 },
  { row: 1, col: 2 }, { row: 1, col: 3 }, { row: 1, col: 4 }, { row: 1, col: 5 }, { row: 1, col: 6 }, { row: 1, col: 7 },
  { row: 1, col: 8 }, // Green start
  { row: 1, col: 9 }, { row: 1, col: 10 }, { row: 1, col: 11 }, { row: 1, col: 12 }, { row: 1, col: 13 },
  { row: 2, col: 13 }, { row: 3, col: 13 }, { row: 4, col: 13 }, { row: 5, col: 13 }, { row: 6, col: 13 }, { row: 7, col: 13 },
  { row: 8, col: 13 }, // Blue start
  { row: 9, col: 13 }, { row: 10, col: 13 }, { row: 11, col: 13 }, { row: 12, col: 13 }, { row: 13, col: 13 },
  { row: 13, col: 12 }, { row: 13, col: 11 }, { row: 13, col: 10 }, { row: 13, col: 9 }, { row: 13, col: 8 }, { row: 13, col: 7 },
  { row: 13, col: 6 }, // Yellow start
  { row: 13, col: 5 }, { row: 13, col: 4 }, { row: 13, col: 3 }, { row: 13, col: 2 }, { row: 13, col: 1 },
  { row: 12, col: 1 }, { row: 11, col: 1 }, { row: 10, col: 1 }, { row: 9, col: 1 }, { row: 8, col: 1 }, { row: 7, col: 1 },
  // Back to red start (position 0)
]

// Safe positions on the board (star squares)
export const SAFE_POSITIONS = [
  { row: 2, col: 6 },   // Red safe
  { row: 6, col: 2 },   // Green safe
  { row: 12, col: 8 },  // Blue safe
  { row: 8, col: 12 },  // Yellow safe
  { row: 6, col: 8 },   // Center safe 1
  { row: 8, col: 6 },   // Center safe 2
]

/**
 * Core game engine for Ludo rules and validation
 */
export class LudoGameEngine {
  /**
   * Get starting position index for a player
   */
  static getStartPosition(color: PlayerColor): number {
    const startPositions = { red: 0, green: 12, blue: 26, yellow: 39 }
    return startPositions[color]
  }

  /**
   * Check if a position is safe
   */
  static isSafePosition(position: number): boolean {
    const safeIndices = [0, 8, 13, 21, 26, 34, 39, 47] // Safe position indices on main path
    return safeIndices.includes(position % 52)
  }

  /**
   * Validate if a piece can move with the given dice value
   */
  static canPieceMove(piece: Piece, diceValue: number, otherPieces: Piece[]): boolean {
    // Can't move finished pieces
    if (piece.isFinished) return false

    // Pieces in home can only move with 6
    if (piece.isHome && diceValue !== 6) return false

    // Calculate destination position
    const destination = this.calculateDestination(piece, diceValue)
    if (destination === -1) return false

    // Check if destination is blocked by own pieces (not in home lane)
    const ownPieces = otherPieces.filter(p => p.playerId === piece.playerId && p.id !== piece.id)
    const blocking = ownPieces.find(p => p.position === destination && !p.isHome && !p.isFinished)

    return !blocking
  }

  /**
   * Calculate destination position for a piece move
   */
  static calculateDestination(piece: Piece, diceValue: number): number {
    if (piece.isHome) {
      return diceValue === 6 ? this.getStartPosition(this.getPieceColor(piece)) : -1
    }

    if (piece.isFinished) return -1

    const newPosition = piece.position + diceValue
    const playerColor = this.getPieceColor(piece)
    const startPos = this.getStartPosition(playerColor)
    const homeEntry = (startPos + 51) % 52

    // Check if entering home lane
    if (piece.position <= homeEntry && newPosition > homeEntry) {
      const homeSteps = newPosition - homeEntry - 1
      if (homeSteps >= 5) return -1 // Can't overshoot home
      return 1000 + homeSteps // Home lane positions (1000+ for home lane)
    }

    // Already in home lane
    if (piece.position >= 1000) {
      const homePos = piece.position - 1000 + diceValue
      if (homePos >= 5) return -1 // Can't overshoot home
      return 1000 + homePos
    }

    // Normal board movement
    return newPosition % 52
  }

  /**
   * Get piece color (simplified - in real implementation would come from player data)
   */
  static getPieceColor(piece: Piece): PlayerColor {
    // This would normally be determined by looking up the player
    // For now, using a simple mapping based on piece ID pattern
    if (piece.id.includes('red') || piece.playerId === 0) return 'red'
    if (piece.id.includes('green') || piece.playerId === 1) return 'green'
    if (piece.id.includes('blue') || piece.playerId === 2) return 'blue'
    return 'yellow'
  }

  /**
   * Execute a move and return the updated piece and any captured pieces
   */
  static executeMove(
    piece: Piece,
    diceValue: number,
    allPieces: Piece[]
  ): { updatedPiece: Piece; capturedPiece?: Piece } {
    const destination = this.calculateDestination(piece, diceValue)

    const updatedPiece: Piece = {
      ...piece,
      position: destination,
      isHome: destination === -1 ? piece.isHome : false,
      isSafe: destination >= 1000 || this.isSafePosition(destination),
      isFinished: destination === 1004, // Last position in home lane
    }

    // Check for captures (only on main board, not in home lane)
    let capturedPiece: Piece | undefined

    if (destination < 1000 && destination >= 0 && !this.isSafePosition(destination)) {
      const enemyPiece = allPieces.find(p =>
        p.playerId !== piece.playerId &&
        p.position === destination &&
        !p.isHome &&
        !p.isFinished
      )

      if (enemyPiece) {
        capturedPiece = {
          ...enemyPiece,
          position: -1,
          isHome: true,
          isSafe: false,
          isFinished: false,
        }
      }
    }

    return { updatedPiece, capturedPiece }
  }

  /**
   * Check if a player has won
   */
  static hasPlayerWon(playerPieces: Piece[]): boolean {
    return playerPieces.every(piece => piece.isFinished)
  }

  /**
   * Get available moves for a player
   */
  static getAvailableMoves(
    playerPieces: Piece[],
    diceValue: number,
    allPieces: Piece[]
  ): string[] {
    return playerPieces
      .filter(piece => this.canPieceMove(piece, diceValue, allPieces))
      .map(piece => piece.id)
  }

  /**
   * Validate a move before execution
   */
  static validateMove(
    pieceId: string,
    diceValue: number,
    allPieces: Piece[]
  ): { valid: boolean; reason?: string } {
    const piece = allPieces.find(p => p.id === pieceId)
    if (!piece) return { valid: false, reason: 'Piece not found' }

    if (piece.isFinished) return { valid: false, reason: 'Piece already finished' }

    if (piece.isHome && diceValue !== 6) {
      return { valid: false, reason: 'Need 6 to move from home' }
    }

    const destination = this.calculateDestination(piece, diceValue)
    if (destination === -1) {
      return { valid: false, reason: 'Invalid destination' }
    }

    // Check for blocking by own pieces
    const ownPieces = allPieces.filter(p => p.playerId === piece.playerId && p.id !== piece.id)
    const blocking = ownPieces.find(p => p.position === destination && !p.isHome && !p.isFinished)

    if (blocking) {
      return { valid: false, reason: 'Blocked by own piece' }
    }

    return { valid: true }
  }

  /**
   * Get board position (row, col) from linear position
   */
  static getBoardCoordinates(position: number): { row: number; col: number } {
    if (position < 0 || position >= 1000) {
      // Home or home lane positions
      return { row: 0, col: 0 } // Default position
    }

    const pathIndex = position % 52
    return MAIN_PATH[pathIndex] || { row: 0, col: 0 }
  }

  /**
   * Calculate path for piece animation
   */
  static getMovementPath(fromPosition: number, toPosition: number): { row: number; col: number }[] {
    const path: { row: number; col: number }[] = []

    if (fromPosition < 0) {
      // Moving from home
      path.push(this.getBoardCoordinates(toPosition))
      return path
    }

    if (toPosition >= 1000) {
      // Moving to home lane
      const steps = Math.min(5, toPosition - 1000 + 1)
      for (let i = 0; i < steps; i++) {
        path.push(this.getBoardCoordinates(fromPosition + i + 1))
      }
      return path
    }

    // Normal board movement
    const steps = Math.abs(toPosition - fromPosition)
    const direction = toPosition > fromPosition ? 1 : -1

    for (let i = 1; i <= steps; i++) {
      const pos = fromPosition + (i * direction)
      path.push(this.getBoardCoordinates(pos))
    }

    return path
  }
}

/**
 * Hook for game engine operations
 */
export const useGameEngine = () => {
  const validateMove = React.useCallback((
    pieceId: string,
    diceValue: number,
    allPieces: Piece[]
  ) => {
    return LudoGameEngine.validateMove(pieceId, diceValue, allPieces)
  }, [])

  const executeMove = React.useCallback((
    piece: Piece,
    diceValue: number,
    allPieces: Piece[]
  ) => {
    return LudoGameEngine.executeMove(piece, diceValue, allPieces)
  }, [])

  const getAvailableMoves = React.useCallback((
    playerPieces: Piece[],
    diceValue: number,
    allPieces: Piece[]
  ) => {
    return LudoGameEngine.getAvailableMoves(playerPieces, diceValue, allPieces)
  }, [])

  const hasPlayerWon = React.useCallback((playerPieces: Piece[]) => {
    return LudoGameEngine.hasPlayerWon(playerPieces)
  }, [])

  const getBoardCoordinates = React.useCallback((position: number) => {
    return LudoGameEngine.getBoardCoordinates(position)
  }, [])

  const getMovementPath = React.useCallback((fromPosition: number, toPosition: number) => {
    return LudoGameEngine.getMovementPath(fromPosition, toPosition)
  }, [])

  return {
    validateMove,
    executeMove,
    getAvailableMoves,
    hasPlayerWon,
    getBoardCoordinates,
    getMovementPath,
  }
}