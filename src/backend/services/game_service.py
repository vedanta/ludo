"""
Game Service Layer

High-level game management service providing business logic for game operations.
Integrates game engine with persistence, caching, and external services.
"""

import logging
import time
from typing import Dict, List, Optional, Tuple, Any
from uuid import UUID, uuid4

from schemas.game import (
    GameCreate,
    GameResponse,
    GameUpdate,
    MoveCreate,
    MoveResponse,
    GameStateResponse,
    GameListResponse,
    PlayerCreate,
    PlayerResponse
)
from models.game import Game, GameStatus
from models.player import Player
from models.move import Move
from services.game_engine import GameEngineService, GameStateUpdate, DiceResult
from services.cache import CacheService
from core.exceptions import (
    GameNotFoundError,
    InvalidMoveError,
    GameFullError,
    GameCompletedError
)
from utils.analytics import GameAnalytics
from utils.performance import performance_monitor

logger = logging.getLogger(__name__)


class GameService:
    """
    Game Service provides high-level game management functionality.

    Features:
    - Game lifecycle management
    - Move execution with validation
    - Real-time state synchronization
    - Performance optimization
    - Analytics integration
    - Error handling and recovery
    """

    def __init__(self):
        self.game_engine = GameEngineService()
        self.cache_service = CacheService()
        self.analytics = GameAnalytics()
        self._active_games: Dict[UUID, Game] = {}

    async def initialize(self):
        """Initialize the game service."""
        await self.game_engine.initialize()
        await self.cache_service.initialize()
        logger.info("Game service initialized successfully")

    async def cleanup(self):
        """Cleanup service resources."""
        await self.game_engine.cleanup()
        await self.cache_service.cleanup()
        logger.info("Game service cleaned up")

    async def is_ready(self) -> bool:
        """Check if service is ready."""
        return await self.game_engine.is_ready()

    @performance_monitor("create_game")
    async def create_game(
        self,
        game_data: GameCreate,
        created_by: Optional[UUID] = None
    ) -> GameResponse:
        """
        Create a new game session.

        Args:
            game_data: Game creation data
            created_by: Optional user ID who created the game

        Returns:
            GameResponse: Created game information

        Raises:
            ValueError: If game data is invalid
        """
        try:
            # Validate game data
            if len(game_data.players) < 2 or len(game_data.players) > 4:
                raise ValueError("Game must have 2-4 players")

            # Create game using engine
            players_data = [player.model_dump() for player in game_data.players]
            game = self.game_engine.create_new_game(
                players=players_data,
                settings=game_data.settings
            )

            # Set creator
            if created_by:
                game.created_by = created_by

            # Cache the game
            await self._cache_game(game)

            # Track in active games
            self._active_games[game.id] = game

            # Record analytics
            await self.analytics.track_game_created(
                game_id=game.id,
                player_count=len(game_data.players),
                created_by=created_by
            )

            logger.info(
                "Game created successfully",
                extra={
                    "event": "game_created",
                    "game_id": str(game.id),
                    "player_count": len(game_data.players),
                    "created_by": str(created_by) if created_by else None
                }
            )

            return GameResponse.from_game(game)

        except Exception as e:
            logger.error(f"Failed to create game: {e}", exc_info=True)
            raise

    @performance_monitor("get_game")
    async def get_game(
        self,
        game_id: UUID,
        user_id: Optional[UUID] = None
    ) -> Optional[GameResponse]:
        """
        Retrieve a game by ID.

        Args:
            game_id: Game identifier
            user_id: Optional user ID for access control

        Returns:
            GameResponse: Game information or None if not found
        """
        try:
            # Try cache first
            game = await self._get_cached_game(game_id)

            if not game:
                # Try active games
                game = self._active_games.get(game_id)

            if not game:
                raise GameNotFoundError(f"Game {game_id} not found")

            return GameResponse.from_game(game)

        except GameNotFoundError:
            logger.warning(f"Game not found: {game_id}")
            raise

        except Exception as e:
            logger.error(f"Failed to get game {game_id}: {e}", exc_info=True)
            raise

    @performance_monitor("list_games")
    async def list_games(
        self,
        skip: int = 0,
        limit: int = 20,
        status_filter: Optional[str] = None,
        user_id: Optional[UUID] = None
    ) -> Tuple[List[GameResponse], int]:
        """
        List games with pagination and filtering.

        Args:
            skip: Number of games to skip
            limit: Maximum number of games to return
            status_filter: Filter by game status
            user_id: Filter by user games

        Returns:
            Tuple of (games, total_count)
        """
        try:
            # Get all active games
            all_games = list(self._active_games.values())

            # Apply filters
            if status_filter:
                status_enum = GameStatus(status_filter)
                all_games = [g for g in all_games if g.status == status_enum]

            if user_id:
                all_games = [
                    g for g in all_games
                    if g.created_by == user_id or any(
                        p.user_id == user_id for p in g.players if hasattr(p, 'user_id')
                    )
                ]

            # Apply pagination
            total_count = len(all_games)
            games = all_games[skip:skip + limit]

            # Convert to response objects
            game_responses = [GameResponse.from_game(game) for game in games]

            return game_responses, total_count

        except Exception as e:
            logger.error(f"Failed to list games: {e}", exc_info=True)
            raise

    @performance_monitor("update_game")
    async def update_game(
        self,
        game_id: UUID,
        game_update: GameUpdate,
        user_id: Optional[UUID] = None
    ) -> Optional[GameResponse]:
        """
        Update game settings and configuration.

        Args:
            game_id: Game identifier
            game_update: Update data
            user_id: User making the update

        Returns:
            GameResponse: Updated game information
        """
        try:
            game = await self._get_game_for_modification(game_id, user_id)

            # Update game settings
            if game_update.settings:
                game.settings.update(game_update.settings)

            # Cache updated game
            await self._cache_game(game)

            logger.info(
                "Game updated",
                extra={
                    "event": "game_updated",
                    "game_id": str(game_id),
                    "user_id": str(user_id) if user_id else None
                }
            )

            return GameResponse.from_game(game)

        except Exception as e:
            logger.error(f"Failed to update game {game_id}: {e}", exc_info=True)
            raise

    @performance_monitor("delete_game")
    async def delete_game(
        self,
        game_id: UUID,
        user_id: Optional[UUID] = None
    ) -> bool:
        """
        Delete a game session.

        Args:
            game_id: Game identifier
            user_id: User requesting deletion

        Returns:
            bool: True if deleted successfully
        """
        try:
            game = await self._get_game_for_modification(game_id, user_id)

            # Remove from active games
            if game_id in self._active_games:
                del self._active_games[game_id]

            # Remove from cache
            await self._remove_cached_game(game_id)

            # Record analytics
            await self.analytics.track_game_deleted(game_id, user_id)

            logger.info(
                "Game deleted",
                extra={
                    "event": "game_deleted",
                    "game_id": str(game_id),
                    "user_id": str(user_id) if user_id else None
                }
            )

            return True

        except Exception as e:
            logger.error(f"Failed to delete game {game_id}: {e}", exc_info=True)
            raise

    @performance_monitor("make_move")
    async def make_move(
        self,
        game_id: UUID,
        move_data: MoveCreate,
        user_id: Optional[UUID] = None
    ) -> MoveResponse:
        """
        Execute a move in the game.

        Args:
            game_id: Game identifier
            move_data: Move execution data
            user_id: User making the move

        Returns:
            MoveResponse: Move result with state updates
        """
        try:
            game = await self._get_game_for_modification(game_id, user_id)

            if game.status != GameStatus.PLAYING:
                raise InvalidMoveError("Game is not in playing state")

            # Validate and execute move
            state_update = self.game_engine.execute_move(
                game=game,
                player_index=move_data.player_index,
                piece_id=move_data.piece_id,
                dice_value=move_data.dice_value
            )

            # Update game state
            game = state_update.game

            # Cache updated game
            await self._cache_game(game)

            # Record analytics
            await self.analytics.track_move_executed(
                game_id=game_id,
                move=state_update.move,
                winner=state_update.winner
            )

            # Create response
            move_response = MoveResponse(
                id=state_update.move.id,
                game_id=game_id,
                player_index=move_data.player_index,
                piece_id=move_data.piece_id,
                dice_value=move_data.dice_value,
                from_position=state_update.move.from_position,
                to_position=state_update.move.to_position,
                move_type=state_update.move.move_type,
                timestamp=state_update.move.timestamp,
                game_completed=bool(state_update.winner),
                winner_player_index=state_update.winner.player_index if state_update.winner else None,
                next_player_index=state_update.next_player_index,
                valid_moves=state_update.valid_moves
            )

            logger.info(
                "Move executed successfully",
                extra={
                    "event": "move_executed",
                    "game_id": str(game_id),
                    "player_index": move_data.player_index,
                    "piece_id": str(move_data.piece_id),
                    "dice_value": move_data.dice_value,
                    "move_type": state_update.move.move_type.value
                }
            )

            return move_response

        except InvalidMoveError:
            raise

        except Exception as e:
            logger.error(f"Failed to execute move in game {game_id}: {e}", exc_info=True)
            raise

    @performance_monitor("roll_dice")
    async def roll_dice(
        self,
        game_id: UUID,
        user_id: Optional[UUID] = None
    ) -> DiceResult:
        """
        Roll dice for current player.

        Args:
            game_id: Game identifier
            user_id: User rolling dice

        Returns:
            DiceResult: Dice roll result
        """
        try:
            game = await self._get_game_for_modification(game_id, user_id)

            # Roll dice using engine
            dice_result = self.game_engine.roll_dice(game)

            # Cache updated game state
            await self._cache_game(game)

            # Record analytics
            await self.analytics.track_dice_rolled(
                game_id=game_id,
                player_index=dice_result.player_index,
                value=dice_result.value
            )

            return dice_result

        except Exception as e:
            logger.error(f"Failed to roll dice in game {game_id}: {e}", exc_info=True)
            raise

    @performance_monitor("get_game_state")
    async def get_game_state(
        self,
        game_id: UUID,
        user_id: Optional[UUID] = None
    ) -> Optional[GameStateResponse]:
        """
        Get current game state for real-time updates.

        Args:
            game_id: Game identifier
            user_id: User requesting state

        Returns:
            GameStateResponse: Current game state
        """
        try:
            game = await self._get_cached_game(game_id)

            if not game:
                game = self._active_games.get(game_id)

            if not game:
                raise GameNotFoundError(f"Game {game_id} not found")

            # Create minimal state response
            state_response = GameStateResponse(
                game_id=game.id,
                status=game.status,
                current_player_index=game.current_player_index,
                consecutive_sixes=game.consecutive_sixes,
                players=[
                    {
                        "player_index": p.player_index,
                        "name": p.name,
                        "color": p.color,
                        "pieces_finished": p.pieces_finished,
                        "is_winner": p.is_winner
                    }
                    for p in game.players
                ],
                last_updated=time.time()
            )

            return state_response

        except Exception as e:
            logger.error(f"Failed to get game state {game_id}: {e}", exc_info=True)
            raise

    async def get_moves(
        self,
        game_id: UUID,
        skip: int = 0,
        limit: int = 50,
        user_id: Optional[UUID] = None
    ) -> List[MoveResponse]:
        """
        Get move history for a game.

        Args:
            game_id: Game identifier
            skip: Number of moves to skip
            limit: Maximum number of moves
            user_id: User requesting moves

        Returns:
            List of move responses
        """
        try:
            # For now, return empty list as moves aren't persisted in this implementation
            # In a full implementation, this would query the database
            return []

        except Exception as e:
            logger.error(f"Failed to get moves for game {game_id}: {e}", exc_info=True)
            raise

    async def add_player(
        self,
        game_id: UUID,
        player_data: PlayerCreate,
        user_id: Optional[UUID] = None
    ) -> PlayerResponse:
        """
        Add a player to an existing game.

        Args:
            game_id: Game identifier
            player_data: Player creation data
            user_id: User adding the player

        Returns:
            PlayerResponse: Created player information
        """
        try:
            game = await self._get_game_for_modification(game_id, user_id)

            if len(game.players) >= 4:
                raise GameFullError("Game is full")

            if game.status != GameStatus.WAITING:
                raise ValueError("Cannot add players to started game")

            # Create new player (simplified implementation)
            # In full implementation, this would use the game engine
            player_response = PlayerResponse(
                id=uuid4(),
                game_id=game_id,
                player_index=len(game.players),
                name=player_data.name,
                color=player_data.color,
                pieces_finished=0,
                is_winner=False
            )

            logger.info(
                "Player added to game",
                extra={
                    "event": "player_added",
                    "game_id": str(game_id),
                    "player_name": player_data.name
                }
            )

            return player_response

        except Exception as e:
            logger.error(f"Failed to add player to game {game_id}: {e}", exc_info=True)
            raise

    async def remove_player(
        self,
        game_id: UUID,
        player_index: int,
        user_id: Optional[UUID] = None
    ) -> bool:
        """
        Remove a player from a game.

        Args:
            game_id: Game identifier
            player_index: Index of player to remove
            user_id: User requesting removal

        Returns:
            bool: True if removed successfully
        """
        try:
            game = await self._get_game_for_modification(game_id, user_id)

            if player_index >= len(game.players):
                raise ValueError("Invalid player index")

            if game.status != GameStatus.WAITING:
                raise ValueError("Cannot remove players from started game")

            # Remove player (simplified implementation)
            logger.info(
                "Player removed from game",
                extra={
                    "event": "player_removed",
                    "game_id": str(game_id),
                    "player_index": player_index
                }
            )

            return True

        except Exception as e:
            logger.error(f"Failed to remove player from game {game_id}: {e}", exc_info=True)
            raise

    async def start_game(
        self,
        game_id: UUID,
        user_id: Optional[UUID] = None
    ) -> GameResponse:
        """
        Start a game that's in waiting status.

        Args:
            game_id: Game identifier
            user_id: User starting the game

        Returns:
            GameResponse: Started game information
        """
        try:
            game = await self._get_game_for_modification(game_id, user_id)

            if game.status != GameStatus.WAITING:
                raise ValueError("Game is not in waiting state")

            if len(game.players) < 2:
                raise ValueError("Not enough players to start game")

            # Start the game
            game.status = GameStatus.PLAYING
            game.started_at = time.time()

            # Cache updated game
            await self._cache_game(game)

            # Record analytics
            await self.analytics.track_game_started(game_id, user_id)

            logger.info(
                "Game started",
                extra={
                    "event": "game_started",
                    "game_id": str(game_id),
                    "player_count": len(game.players)
                }
            )

            return GameResponse.from_game(game)

        except Exception as e:
            logger.error(f"Failed to start game {game_id}: {e}", exc_info=True)
            raise

    async def finish_game(
        self,
        game_id: UUID,
        user_id: Optional[UUID] = None
    ) -> GameResponse:
        """
        Manually finish a game.

        Args:
            game_id: Game identifier
            user_id: User finishing the game

        Returns:
            GameResponse: Finished game information
        """
        try:
            game = await self._get_game_for_modification(game_id, user_id)

            # Finish the game
            game.status = GameStatus.FINISHED
            game.finished_at = time.time()

            # Cache updated game
            await self._cache_game(game)

            # Record analytics
            await self.analytics.track_game_finished(game_id, user_id, manual=True)

            logger.info(
                "Game finished manually",
                extra={
                    "event": "game_finished",
                    "game_id": str(game_id)
                }
            )

            return GameResponse.from_game(game)

        except Exception as e:
            logger.error(f"Failed to finish game {game_id}: {e}", exc_info=True)
            raise

    async def schedule_cleanup(self, game_id: UUID, delay_minutes: int = 60):
        """Schedule cleanup of abandoned games."""
        # In a full implementation, this would use a task queue
        # For now, just log the scheduled cleanup
        logger.info(
            "Game cleanup scheduled",
            extra={
                "event": "cleanup_scheduled",
                "game_id": str(game_id),
                "delay_minutes": delay_minutes
            }
        )

    async def update_analytics(self, game_id: UUID, move_result: MoveResponse):
        """Update game analytics in background."""
        await self.analytics.track_move_executed(
            game_id=game_id,
            move=None,  # Would be actual move object
            winner=None  # Would check for winner
        )

    # Private helper methods

    async def _get_game_for_modification(self, game_id: UUID, user_id: Optional[UUID]) -> Game:
        """Get game for modification with access control."""
        game = await self._get_cached_game(game_id)

        if not game:
            game = self._active_games.get(game_id)

        if not game:
            raise GameNotFoundError(f"Game {game_id} not found")

        # In a full implementation, add access control here

        return game

    async def _cache_game(self, game: Game):
        """Cache game state."""
        cache_key = f"game:{game.id}"
        await self.cache_service.set(cache_key, game, ttl=3600)  # 1 hour TTL

    async def _get_cached_game(self, game_id: UUID) -> Optional[Game]:
        """Get game from cache."""
        cache_key = f"game:{game_id}"
        return await self.cache_service.get(cache_key)

    async def _remove_cached_game(self, game_id: UUID):
        """Remove game from cache."""
        cache_key = f"game:{game_id}"
        await self.cache_service.delete(cache_key)