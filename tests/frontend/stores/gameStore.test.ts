import { describe, it, expect, beforeEach, vi } from 'vitest'
import { useGameStore } from '@/stores/gameStore'

// Mock the API
vi.mock('@/lib/api', () => ({
  gameApi: {
    createGame: vi.fn(),
    startGame: vi.fn(),
    rollDice: vi.fn(),
    makeMove: vi.fn(),
  },
  mockApi: {
    createGame: vi.fn(),
    rollDice: vi.fn(),
    makeMove: vi.fn(),
  },
}))

describe('Game Store', () => {
  beforeEach(() => {
    // Reset store state before each test
    useGameStore.getState().resetGame()
  })

  it('initializes with correct default state', () => {
    const state = useGameStore.getState()

    expect(state.game).toBeNull()
    expect(state.players).toEqual([])
    expect(state.currentDiceValue).toBeNull()
    expect(state.selectedPieceId).toBeNull()
    expect(state.availableMoves).toEqual([])
    expect(state.isDiceRolling).toBe(false)
    expect(state.isAnimating).toBe(false)
    expect(state.isLoading).toBe(false)
    expect(state.error).toBeNull()
  })

  it('can toggle sound', () => {
    const { toggleSound } = useGameStore.getState()

    const initialSoundState = useGameStore.getState().enabled
    toggleSound()

    expect(useGameStore.getState().enabled).toBe(!initialSoundState)
  })

  it('can set volume', () => {
    const { setVolume } = useGameStore.getState()

    setVolume(0.5)
    expect(useGameStore.getState().volume).toBe(0.5)

    // Test clamping
    setVolume(1.5)
    expect(useGameStore.getState().volume).toBe(1)

    setVolume(-0.5)
    expect(useGameStore.getState().volume).toBe(0)
  })

  it('can toggle UI states', () => {
    const { toggleSettings, toggleGameMenu } = useGameStore.getState()

    expect(useGameStore.getState().showSettings).toBe(false)
    toggleSettings()
    expect(useGameStore.getState().showSettings).toBe(true)

    expect(useGameStore.getState().showGameMenu).toBe(false)
    toggleGameMenu()
    expect(useGameStore.getState().showGameMenu).toBe(true)
  })

  it('can set loading and error states', () => {
    const { setLoading, setError } = useGameStore.getState()

    setLoading(true)
    expect(useGameStore.getState().isLoading).toBe(true)

    setError('Test error')
    expect(useGameStore.getState().error).toBe('Test error')

    setError(null)
    expect(useGameStore.getState().error).toBeNull()
  })

  it('getCurrentPlayer returns null when no game', () => {
    const { getCurrentPlayer } = useGameStore.getState()
    expect(getCurrentPlayer()).toBeNull()
  })

  it('getCurrentPlayer returns current player when game exists', () => {
    const mockGame = {
      id: 'test-game',
      status: 'playing' as const,
      playerCount: 2,
      currentPlayerIndex: 1,
      consecutiveSixes: 0,
      createdAt: new Date().toISOString(),
      settings: {
        animationSpeed: 'normal' as const,
        soundEnabled: true,
        showMoveHints: true,
        autoPassTurn: false,
      },
    }

    const mockPlayers = [
      {
        id: 0,
        name: 'Player 1',
        color: 'red' as const,
        pieces: [],
        isWinner: false,
        isActive: false,
      },
      {
        id: 1,
        name: 'Player 2',
        color: 'blue' as const,
        pieces: [],
        isWinner: false,
        isActive: true,
      },
    ]

    // Manually set state for testing
    useGameStore.setState({
      game: mockGame,
      players: mockPlayers,
    })

    const { getCurrentPlayer } = useGameStore.getState()
    const currentPlayer = getCurrentPlayer()

    expect(currentPlayer).toBe(mockPlayers[1])
    expect(currentPlayer?.name).toBe('Player 2')
  })

  it('isPlayerTurn works correctly', () => {
    const mockGame = {
      id: 'test-game',
      status: 'playing' as const,
      playerCount: 2,
      currentPlayerIndex: 0,
      consecutiveSixes: 0,
      createdAt: new Date().toISOString(),
      settings: {
        animationSpeed: 'normal' as const,
        soundEnabled: true,
        showMoveHints: true,
        autoPassTurn: false,
      },
    }

    const mockPlayers = [
      {
        id: 0,
        name: 'Player 1',
        color: 'red' as const,
        pieces: [],
        isWinner: false,
        isActive: true,
      },
      {
        id: 1,
        name: 'Player 2',
        color: 'blue' as const,
        pieces: [],
        isWinner: false,
        isActive: false,
      },
    ]

    useGameStore.setState({
      game: mockGame,
      players: mockPlayers,
    })

    const { isPlayerTurn } = useGameStore.getState()

    expect(isPlayerTurn(0)).toBe(true)
    expect(isPlayerTurn(1)).toBe(false)
  })

  it('canRollDice returns correct values', () => {
    const { canRollDice } = useGameStore.getState()

    // No game
    expect(canRollDice()).toBe(false)

    // Set up a game
    const mockGame = {
      id: 'test-game',
      status: 'playing' as const,
      playerCount: 2,
      currentPlayerIndex: 0,
      consecutiveSixes: 0,
      createdAt: new Date().toISOString(),
      settings: {
        animationSpeed: 'normal' as const,
        soundEnabled: true,
        showMoveHints: true,
        autoPassTurn: false,
      },
    }

    useGameStore.setState({ game: mockGame })

    // Can roll when game is playing and no dice value
    expect(canRollDice()).toBe(true)

    // Cannot roll when dice is already rolled
    useGameStore.setState({ currentDiceValue: 5 })
    expect(canRollDice()).toBe(false)

    // Cannot roll when dice is rolling
    useGameStore.setState({
      currentDiceValue: null,
      isDiceRolling: true,
    })
    expect(canRollDice()).toBe(false)

    // Cannot roll when animating
    useGameStore.setState({
      isDiceRolling: false,
      isAnimating: true,
    })
    expect(canRollDice()).toBe(false)
  })

  it('canMakeMove returns correct values', () => {
    const { canMakeMove } = useGameStore.getState()

    // No dice value or selected piece
    expect(canMakeMove()).toBe(false)

    // Has dice value but no selected piece
    useGameStore.setState({ currentDiceValue: 4 })
    expect(canMakeMove()).toBe(false)

    // Has both dice value and selected piece
    useGameStore.setState({
      currentDiceValue: 4,
      selectedPieceId: 'piece-1',
    })
    expect(canMakeMove()).toBe(true)

    // Cannot make move when animating
    useGameStore.setState({ isAnimating: true })
    expect(canMakeMove()).toBe(false)
  })

  it('endTurn updates game state correctly', () => {
    const mockGame = {
      id: 'test-game',
      status: 'playing' as const,
      playerCount: 3,
      currentPlayerIndex: 0,
      consecutiveSixes: 2,
      createdAt: new Date().toISOString(),
      settings: {
        animationSpeed: 'normal' as const,
        soundEnabled: true,
        showMoveHints: true,
        autoPassTurn: false,
      },
    }

    const mockPlayers = [
      {
        id: 0,
        name: 'Player 1',
        color: 'red' as const,
        pieces: [],
        isWinner: false,
        isActive: true,
      },
      {
        id: 1,
        name: 'Player 2',
        color: 'blue' as const,
        pieces: [],
        isWinner: false,
        isActive: false,
      },
      {
        id: 2,
        name: 'Player 3',
        color: 'green' as const,
        pieces: [],
        isWinner: false,
        isActive: false,
      },
    ]

    useGameStore.setState({
      game: mockGame,
      players: mockPlayers,
      currentDiceValue: 4,
      selectedPieceId: 'piece-1',
      availableMoves: ['piece-1'],
    })

    const { endTurn } = useGameStore.getState()
    endTurn()

    const state = useGameStore.getState()

    expect(state.game?.currentPlayerIndex).toBe(1)
    expect(state.game?.consecutiveSixes).toBe(0)
    expect(state.currentDiceValue).toBeNull()
    expect(state.selectedPieceId).toBeNull()
    expect(state.availableMoves).toEqual([])
    expect(state.players[0].isActive).toBe(false)
    expect(state.players[1].isActive).toBe(true)
  })

  it('selectPiece works correctly', () => {
    useGameStore.setState({
      availableMoves: ['piece-1', 'piece-2'],
    })

    const { selectPiece } = useGameStore.getState()

    // Select valid piece
    selectPiece('piece-1')
    expect(useGameStore.getState().selectedPieceId).toBe('piece-1')

    // Try to select invalid piece
    selectPiece('piece-3')
    expect(useGameStore.getState().selectedPieceId).toBeNull()
  })

  it('resetGame clears all state', () => {
    // Set up some state
    useGameStore.setState({
      game: { id: 'test' } as any,
      players: [{ id: 0, name: 'Test' }] as any,
      currentDiceValue: 5,
      selectedPieceId: 'piece-1',
      isLoading: true,
      error: 'Test error',
    })

    const { resetGame } = useGameStore.getState()
    resetGame()

    const state = useGameStore.getState()

    expect(state.game).toBeNull()
    expect(state.players).toEqual([])
    expect(state.currentDiceValue).toBeNull()
    expect(state.selectedPieceId).toBeNull()
    expect(state.isLoading).toBe(false)
    expect(state.error).toBeNull()
  })
})