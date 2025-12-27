// Core game types
export interface Game {
  id: string
  status: GameStatus
  playerCount: number
  currentPlayerIndex: number
  consecutiveSixes: number
  winnerId?: string
  createdAt: string
  finishedAt?: string
  settings: GameSettings
}

export type GameStatus = 'waiting' | 'playing' | 'finished'

export interface Player {
  id: number
  name: string
  color: PlayerColor
  pieces: Piece[]
  isWinner: boolean
  isActive: boolean
}

export type PlayerColor = 'red' | 'green' | 'blue' | 'yellow'

export interface Piece {
  id: string
  playerId: number
  pieceIndex: number
  position: number
  isHome: boolean
  isSafe: boolean
  isFinished: boolean
  canMove: boolean
}

export interface Move {
  id: string
  gameId: string
  playerId: number
  pieceId: string
  diceValue: number
  fromPosition: number
  toPosition: number
  timestamp: string
  isUndo?: boolean
  capturedPieceId?: string
}

export interface DiceResult {
  value: number
  timestamp: string
  playerId: number
}

export interface GameSettings {
  animationSpeed: 'slow' | 'normal' | 'fast'
  soundEnabled: boolean
  showMoveHints: boolean
  autoPassTurn: boolean
}

// UI State types
export interface GameState {
  game: Game | null
  players: Player[]
  currentDiceValue: number | null
  selectedPieceId: string | null
  availableMoves: string[]
  moveHistory: Move[]
  isDiceRolling: boolean
  isAnimating: boolean
  lastMove: Move | null
}

export interface UIState {
  isLoading: boolean
  error: string | null
  showSettings: boolean
  showGameMenu: boolean
  showVictoryModal: boolean
  winner: Player | null
}

export interface AudioState {
  enabled: boolean
  volume: number
  isPlaying: boolean
}

// API types
export interface CreateGameRequest {
  playerCount: number
  playerNames: string[]
  settings?: Partial<GameSettings>
}

export interface CreateGameResponse {
  game: Game
  players: Player[]
}

export interface MakeMoveRequest {
  gameId: string
  playerId: number
  pieceId: string
  diceValue: number
}

export interface MakeMoveResponse {
  success: boolean
  game: Game
  players: Player[]
  move: Move
  capturedPiece?: Piece
}

export interface RollDiceRequest {
  gameId: string
  playerId: number
}

export interface RollDiceResponse {
  diceValue: number
  availableMoves: string[]
  canRollAgain: boolean
}

// Error types
export interface ApiError {
  message: string
  code: string
  statusCode: number
}

// Position and board types
export interface Position {
  x: number
  y: number
}

export interface BoardSquare {
  id: number
  position: Position
  type: 'home' | 'start' | 'safe' | 'normal' | 'finish'
  color?: PlayerColor
  piece?: Piece
}

// Animation types
export interface AnimationConfig {
  duration: number
  easing: string
  delay?: number
}

export interface PieceAnimation {
  pieceId: string
  fromPosition: number
  toPosition: number
  config: AnimationConfig
}

// Audio types
export interface SoundEffect {
  id: string
  url: string
  volume: number
}

export interface AudioConfig {
  effects: {
    diceRoll: SoundEffect
    pieceMove: SoundEffect
    pieceCapture: SoundEffect
    victory: SoundEffect
    turn: SoundEffect
  }
}

// Storage types
export interface StorageData {
  currentGame: GameState | null
  gameHistory: Game[]
  userPreferences: UserPreferences
  statistics: GameStatistics
}

export interface UserPreferences {
  preferredColor: PlayerColor
  defaultPlayerCount: number
  settings: GameSettings
  seenTutorial: boolean
}

export interface GameStatistics {
  gamesPlayed: number
  gamesWon: number
  totalPlayTime: number
  favoriteColor: PlayerColor
  averageGameDuration: number
}

// Validation types
export interface ValidationResult {
  isValid: boolean
  errors: string[]
  warnings?: string[]
}

export interface MoveValidation extends ValidationResult {
  canMove: boolean
  reason?: string
  suggestedMoves?: string[]
}

// Constants
export const BOARD_SIZE = 15
export const PIECES_PER_PLAYER = 4
export const MAX_PLAYERS = 4
export const MIN_PLAYERS = 2
export const HOME_POSITIONS = {
  red: [1, 2, 16, 17],
  green: [211, 212, 226, 227],
  blue: [225, 226, 240, 241],
  yellow: [14, 15, 29, 30],
} as const

export const START_POSITIONS = {
  red: 6,
  green: 96,
  blue: 216,
  yellow: 126,
} as const

export const FINISH_POSITIONS = {
  red: [103, 104, 105, 106],
  green: [117, 118, 119, 120],
  blue: [131, 132, 133, 134],
  yellow: [145, 146, 147, 148],
} as const

export const SAFE_POSITIONS = [6, 18, 35, 48, 53, 66, 83, 96, 101, 114, 131, 144, 149, 162, 179, 192, 197, 210, 227, 240, 245, 6] as const

// Utility types
export type Mutable<T> = {
  -readonly [P in keyof T]: T[P]
}

export type DeepPartial<T> = {
  [P in keyof T]?: T[P] extends object ? DeepPartial<T[P]> : T[P]
}

export type NonEmptyArray<T> = [T, ...T[]]