import { create } from 'zustand'
import { immer } from 'zustand/middleware/immer'
import { persist } from 'zustand/middleware'
import {
  Game,
  Player,
  Piece,
  Move,
  GameSettings,
  PlayerColor,
  DiceResult,
  GameState,
  UIState,
  AudioState
} from '@/types'
import { gameApi, mockApi } from '@/lib/api'
import { offlineGameEngine } from '@/lib/offline'
import { storage } from '@/lib/storage'
import { getNextPlayerIndex, canPieceMove } from '@/lib/utils'

interface GameStore extends GameState, UIState, AudioState {
  // Actions
  createGame: (playerCount: number, playerNames: string[], settings?: Partial<GameSettings>) => Promise<void>
  startGame: () => Promise<void>
  rollDice: () => Promise<void>
  selectPiece: (pieceId: string) => void
  makeMove: (pieceId: string) => Promise<void>
  endTurn: () => void
  resetGame: () => void

  // Game resume functionality
  loadSavedGame: () => Promise<boolean>
  saveCurrentGame: () => void

  // Settings actions
  updateSettings: (settings: Partial<GameSettings>) => void
  toggleSound: () => void
  setVolume: (volume: number) => void

  // UI actions
  setLoading: (loading: boolean) => void
  setError: (error: string | null) => void
  toggleSettings: () => void
  toggleGameMenu: () => void
  showVictory: (winner: Player) => void
  hideVictory: () => void

  // Game state helpers
  getCurrentPlayer: () => Player | null
  getPlayerByColor: (color: PlayerColor) => Player | null
  isPlayerTurn: (playerId: number) => boolean
  canRollDice: () => boolean
  canMakeMove: () => boolean

  // Offline mode support
  setOfflineMode: (offline: boolean) => void
  isOffline: boolean
}

// Default game settings
const defaultSettings: GameSettings = {
  animationSpeed: 'normal',
  soundEnabled: true,
  showMoveHints: true,
  autoPassTurn: false,
}

// Initial state
const initialState = {
  // Game state
  game: null,
  players: [],
  currentDiceValue: null,
  selectedPieceId: null,
  availableMoves: [],
  moveHistory: [],
  isDiceRolling: false,
  isAnimating: false,
  lastMove: null,

  // UI state
  isLoading: false,
  error: null,
  showSettings: false,
  showGameMenu: false,
  showVictoryModal: false,
  winner: null,

  // Audio state
  enabled: true,
  volume: 0.7,
  isPlaying: false,

  // Offline mode
  isOffline: true, // Default to offline mode for local multiplayer
} as const

export const useGameStore = create<GameStore>()(
  persist(
    immer((set, get) => ({
      ...initialState,

      // Game actions
      createGame: async (playerCount, playerNames, settings) => {
        set(state => {
          state.isLoading = true
          state.error = null
        })

        try {
          let gameResult

          if (get().isOffline) {
            // Use offline engine for local multiplayer
            gameResult = offlineGameEngine.createGame(
              playerCount,
              playerNames,
              { ...defaultSettings, ...settings }
            )
          } else {
            // Use API for online multiplayer
            const api = gameApi
            gameResult = await api.createGame({
              playerCount,
              playerNames,
              settings: { ...defaultSettings, ...settings },
            })
          }

          set(state => {
            state.game = gameResult.game
            state.players = gameResult.players
            state.isLoading = false
          })

          // Auto-save game
          get().saveCurrentGame()

        } catch (error) {
          set(state => {
            state.error = error instanceof Error ? error.message : 'Failed to create game'
            state.isLoading = false
          })
        }
      },

      startGame: async () => {
        const { game, isOffline } = get()
        if (!game) return

        set(state => {
          state.isLoading = true
        })

        try {
          let gameResult

          if (isOffline) {
            gameResult = offlineGameEngine.startGame()
          } else {
            const api = gameApi
            gameResult = await api.startGame(game.id)
          }

          set(state => {
            state.game = gameResult.game
            state.players = gameResult.players
            state.isLoading = false
          })

          // Auto-save game
          get().saveCurrentGame()

        } catch (error) {
          set(state => {
            state.error = error instanceof Error ? error.message : 'Failed to start game'
            state.isLoading = false
          })
        }
      },

      rollDice: async () => {
        const { game, players, isOffline, isDiceRolling } = get()
        if (!game || !players.length || isDiceRolling) return

        const currentPlayer = players[game.currentPlayerIndex]
        if (!currentPlayer) return

        set(state => {
          state.isDiceRolling = true
          state.currentDiceValue = null
          state.availableMoves = []
          state.selectedPieceId = null
        })

        try {
          let result

          if (isOffline) {
            result = offlineGameEngine.rollDice()
          } else {
            const api = gameApi
            result = await api.rollDice(game.id, {
              gameId: game.id,
              playerId: currentPlayer.id,
            })
          }

          set(state => {
            state.currentDiceValue = result.diceValue
            state.availableMoves = result.availableMoves
            state.isDiceRolling = false

            // Update consecutive sixes
            if (result.diceValue === 6) {
              state.game!.consecutiveSixes += 1
            } else {
              state.game!.consecutiveSixes = 0
            }

            // Auto-pass turn if no moves available
            if (result.availableMoves.length === 0 && !result.canRollAgain) {
              setTimeout(() => get().endTurn(), 1000) // Delay for animation
            }
          })

          // Update piece canMove flags
          set(state => {
            state.players[game.currentPlayerIndex].pieces.forEach(piece => {
              piece.canMove = result.availableMoves.includes(piece.id)
            })
          })

        } catch (error) {
          set(state => {
            state.error = error instanceof Error ? error.message : 'Failed to roll dice'
            state.isDiceRolling = false
          })
        }
      },

      selectPiece: (pieceId) => {
        const { availableMoves } = get()

        set(state => {
          if (availableMoves.includes(pieceId)) {
            state.selectedPieceId = pieceId
          } else {
            state.selectedPieceId = null
          }
        })
      },

      makeMove: async (pieceId) => {
        const { game, currentDiceValue, selectedPieceId, players, isOffline } = get()
        if (!game || !currentDiceValue || !selectedPieceId) return

        const currentPlayer = players[game.currentPlayerIndex]
        if (!currentPlayer) return

        set(state => {
          state.isAnimating = true
        })

        try {
          let result

          if (isOffline) {
            result = offlineGameEngine.makeMove(selectedPieceId, currentDiceValue)
          } else {
            const api = gameApi
            result = await api.makeMove(game.id, {
              gameId: game.id,
              playerId: currentPlayer.id,
              pieceId: selectedPieceId,
              diceValue: currentDiceValue,
            })
          }

          set(state => {
            state.game = result.game
            state.players = result.players
            state.lastMove = result.move
            state.moveHistory.push(result.move)
            state.isAnimating = false
            state.selectedPieceId = null

            // Check for winner
            const winner = result.players.find(p => p.isWinner)
            if (winner) {
              state.showVictoryModal = true
              state.winner = winner

              // Add to game history when finished
              if (state.game) {
                storage.addToHistory(state.game, state.players)

                // Update statistics
                const playerWon = winner.id === currentPlayer.id
                const gameDuration = Date.now() - new Date(state.game.createdAt).getTime()
                storage.updateStats({
                  won: playerWon,
                  duration: gameDuration,
                  playerColor: winner.color,
                })
              }
            }

            // End turn if no extra roll from six
            if (currentDiceValue !== 6) {
              setTimeout(() => get().endTurn(), 600) // Delay for animation
            } else {
              state.currentDiceValue = null
              state.availableMoves = []
            }
          })

          // Auto-save game
          get().saveCurrentGame()

        } catch (error) {
          set(state => {
            state.error = error instanceof Error ? error.message : 'Failed to make move'
            state.isAnimating = false
          })
        }
      },

      endTurn: () => {
        set(state => {
          if (!state.game) return

          state.game.currentPlayerIndex = getNextPlayerIndex(
            state.game.currentPlayerIndex,
            state.players.length
          )
          state.game.consecutiveSixes = 0
          state.currentDiceValue = null
          state.availableMoves = []
          state.selectedPieceId = null

          // Update active player
          state.players.forEach((player, index) => {
            player.isActive = index === state.game!.currentPlayerIndex
            // Reset can move flags
            player.pieces.forEach(piece => {
              piece.canMove = false
            })
          })
        })

        // Auto-save after turn change
        get().saveCurrentGame()
      },

      resetGame: () => {
        // Clear saved game before resetting
        storage.clearGame()
        set(initialState)
      },

      // Game persistence
      loadSavedGame: async () => {
        try {
          const savedGame = storage.loadGame()
          if (savedGame) {
            set(state => {
              state.game = savedGame.game
              state.players = savedGame.players
              state.isLoading = false
            })
            return true
          }
          return false
        } catch (error) {
          console.warn('Failed to load saved game:', error)
          return false
        }
      },

      saveCurrentGame: () => {
        const { game, players } = get()
        if (game && players.length > 0) {
          storage.saveGame(game, players)
        }
      },

      // Settings actions
      updateSettings: (newSettings) => {
        set(state => {
          if (state.game) {
            state.game.settings = { ...state.game.settings, ...newSettings }
          }
        })

        // Save updated settings to preferences
        const preferences = storage.loadPreferences()
        storage.savePreferences({
          ...preferences,
          settings: { ...preferences.settings, ...newSettings }
        })
      },

      toggleSound: () => {
        set(state => {
          state.enabled = !state.enabled
          if (state.game) {
            state.game.settings.soundEnabled = state.enabled
          }
        })

        // Save to preferences
        const enabled = get().enabled
        const preferences = storage.loadPreferences()
        storage.savePreferences({
          ...preferences,
          settings: { ...preferences.settings, soundEnabled: enabled }
        })
      },

      setVolume: (volume) => {
        set(state => {
          state.volume = Math.max(0, Math.min(1, volume))
        })
      },

      // UI actions
      setLoading: (loading) => {
        set(state => {
          state.isLoading = loading
        })
      },

      setError: (error) => {
        set(state => {
          state.error = error
        })
      },

      toggleSettings: () => {
        set(state => {
          state.showSettings = !state.showSettings
        })
      },

      toggleGameMenu: () => {
        set(state => {
          state.showGameMenu = !state.showGameMenu
        })
      },

      showVictory: (winner) => {
        set(state => {
          state.showVictoryModal = true
          state.winner = winner
        })
      },

      hideVictory: () => {
        set(state => {
          state.showVictoryModal = false
          state.winner = null
        })
      },

      // Game state helpers
      getCurrentPlayer: () => {
        const { game, players } = get()
        if (!game || !players.length) return null
        return players[game.currentPlayerIndex] || null
      },

      getPlayerByColor: (color) => {
        const { players } = get()
        return players.find(p => p.color === color) || null
      },

      isPlayerTurn: (playerId) => {
        const currentPlayer = get().getCurrentPlayer()
        return currentPlayer?.id === playerId
      },

      canRollDice: () => {
        const { game, currentDiceValue, isDiceRolling, isAnimating } = get()
        return !!(game &&
                  game.status === 'playing' &&
                  !currentDiceValue &&
                  !isDiceRolling &&
                  !isAnimating)
      },

      canMakeMove: () => {
        const { currentDiceValue, selectedPieceId, isAnimating } = get()
        return !!(currentDiceValue && selectedPieceId && !isAnimating)
      },

      // Offline mode
      setOfflineMode: (offline) => {
        set(state => {
          state.isOffline = offline
        })
      },

      isOffline: true,
    })),
    {
      name: 'ludo-game-store',
      version: 2, // Incremented version for new features
      partialize: (state) => ({
        // Persist key game state and preferences
        enabled: state.enabled,
        volume: state.volume,
        isOffline: state.isOffline,
      }),
      onRehydrateStorage: () => (state) => {
        // Reset UI state on rehydration
        if (state) {
          state.isLoading = false
          state.error = null
          state.showSettings = false
          state.showGameMenu = false
          state.showVictoryModal = false
          state.isDiceRolling = false
          state.isAnimating = false
          state.currentDiceValue = null
          state.selectedPieceId = null
          state.availableMoves = []

          // Try to load saved game
          state.loadSavedGame()
        }
      },
    }
  )
)

// Selectors for optimized re-renders
export const useGame = () => useGameStore(state => state.game)
export const usePlayers = () => useGameStore(state => state.players)
export const useCurrentPlayer = () => useGameStore(state => state.getCurrentPlayer())
export const useGameSettings = () => useGameStore(state => state.game?.settings || defaultSettings)
export const useGameActions = () => useGameStore(state => ({
  createGame: state.createGame,
  startGame: state.startGame,
  rollDice: state.rollDice,
  selectPiece: state.selectPiece,
  makeMove: state.makeMove,
  endTurn: state.endTurn,
  resetGame: state.resetGame,
  loadSavedGame: state.loadSavedGame,
  saveCurrentGame: state.saveCurrentGame,
}))
export const useUIState = () => useGameStore(state => ({
  isLoading: state.isLoading,
  error: state.error,
  showSettings: state.showSettings,
  showGameMenu: state.showGameMenu,
  showVictoryModal: state.showVictoryModal,
  winner: state.winner,
}))
export const useAudioState = () => useGameStore(state => ({
  enabled: state.enabled,
  volume: state.volume,
  isPlaying: state.isPlaying,
  toggleSound: state.toggleSound,
  setVolume: state.setVolume,
}))
export const useGameStatus = () => useGameStore(state => ({
  canRollDice: state.canRollDice(),
  canMakeMove: state.canMakeMove(),
  isPlayerTurn: state.isPlayerTurn,
  getCurrentPlayer: state.getCurrentPlayer(),
  currentDiceValue: state.currentDiceValue,
  selectedPieceId: state.selectedPieceId,
  availableMoves: state.availableMoves,
  isDiceRolling: state.isDiceRolling,
  isAnimating: state.isAnimating,
}))