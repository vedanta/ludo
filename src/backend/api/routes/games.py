"""
Game Management API Routes

RESTful endpoints for game lifecycle management, move execution, and state retrieval.
Optimized for local multiplayer with future online multiplayer support.
"""

import logging
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status, BackgroundTasks
from fastapi.responses import JSONResponse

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
from services.game_service import GameService
from services.auth import get_current_user_optional
from utils.cache import cache_response
from utils.rate_limit import rate_limit
from models.user import User
from core.exceptions import (
    GameNotFoundError,
    InvalidMoveError,
    GameFullError,
    GameCompletedError
)

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/", response_model=GameResponse, status_code=status.HTTP_201_CREATED)
@rate_limit(requests=10, window=60)  # 10 games per minute
async def create_game(
    game_data: GameCreate,
    background_tasks: BackgroundTasks,
    current_user: Optional[User] = Depends(get_current_user_optional),
    game_service: GameService = Depends()
) -> GameResponse:
    """
    Create a new Ludo game session.

    Features:
    - Local multiplayer support (2-4 players)
    - Configurable game settings
    - Optional user association for statistics
    - Background cleanup scheduling
    """
    try:
        # Validate player count
        if len(game_data.players) < 2 or len(game_data.players) > 4:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Game must have between 2 and 4 players"
            )

        # Create game with validation
        game = await game_service.create_game(
            game_data=game_data,
            created_by=current_user.id if current_user else None
        )

        # Schedule cleanup for abandoned games
        background_tasks.add_task(
            game_service.schedule_cleanup,
            game.id,
            delay_minutes=60
        )

        logger.info(
            "Game created successfully",
            extra={
                "event": "game_created",
                "game_id": str(game.id),
                "player_count": len(game_data.players),
                "user_id": str(current_user.id) if current_user else None
            }
        )

        return game

    except ValueError as e:
        logger.warning(f"Invalid game creation request: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Failed to create game: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create game"
        )


@router.get("/", response_model=GameListResponse)
@cache_response(ttl=300)  # Cache for 5 minutes
async def list_games(
    skip: int = Query(0, ge=0, description="Number of games to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of games to return"),
    status_filter: Optional[str] = Query(None, description="Filter by game status"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    game_service: GameService = Depends()
) -> GameListResponse:
    """
    List games with pagination and filtering.

    Features:
    - Pagination support
    - Status filtering (waiting, playing, finished)
    - User-specific games when authenticated
    - Performance optimized with caching
    """
    try:
        games, total_count = await game_service.list_games(
            skip=skip,
            limit=limit,
            status_filter=status_filter,
            user_id=current_user.id if current_user else None
        )

        return GameListResponse(
            games=games,
            total_count=total_count,
            skip=skip,
            limit=limit
        )

    except Exception as e:
        logger.error(f"Failed to list games: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve games"
        )


@router.get("/{game_id}", response_model=GameResponse)
@cache_response(ttl=60)  # Cache for 1 minute
async def get_game(
    game_id: UUID,
    current_user: Optional[User] = Depends(get_current_user_optional),
    game_service: GameService = Depends()
) -> GameResponse:
    """
    Retrieve a specific game by ID.

    Features:
    - Full game state retrieval
    - Player information included
    - Move history available
    - Performance optimized
    """
    try:
        game = await game_service.get_game(
            game_id=game_id,
            user_id=current_user.id if current_user else None
        )

        if not game:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Game not found"
            )

        return game

    except GameNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )

    except Exception as e:
        logger.error(f"Failed to get game {game_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve game"
        )


@router.put("/{game_id}", response_model=GameResponse)
async def update_game(
    game_id: UUID,
    game_update: GameUpdate,
    current_user: Optional[User] = Depends(get_current_user_optional),
    game_service: GameService = Depends()
) -> GameResponse:
    """
    Update game settings and configuration.

    Features:
    - Settings modification
    - Player management
    - Game state updates
    - Validation included
    """
    try:
        game = await game_service.update_game(
            game_id=game_id,
            game_update=game_update,
            user_id=current_user.id if current_user else None
        )

        if not game:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Game not found"
            )

        logger.info(
            "Game updated successfully",
            extra={
                "event": "game_updated",
                "game_id": str(game_id),
                "user_id": str(current_user.id) if current_user else None
            }
        )

        return game

    except GameNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Failed to update game {game_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update game"
        )


@router.delete("/{game_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_game(
    game_id: UUID,
    current_user: Optional[User] = Depends(get_current_user_optional),
    game_service: GameService = Depends()
):
    """
    Delete a game session.

    Features:
    - Complete game cleanup
    - History preservation option
    - User permission validation
    - Cascade deletion of related data
    """
    try:
        success = await game_service.delete_game(
            game_id=game_id,
            user_id=current_user.id if current_user else None
        )

        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Game not found"
            )

        logger.info(
            "Game deleted successfully",
            extra={
                "event": "game_deleted",
                "game_id": str(game_id),
                "user_id": str(current_user.id) if current_user else None
            }
        )

    except GameNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )

    except Exception as e:
        logger.error(f"Failed to delete game {game_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete game"
        )


@router.post("/{game_id}/moves", response_model=MoveResponse, status_code=status.HTTP_201_CREATED)
@rate_limit(requests=30, window=60)  # 30 moves per minute
async def make_move(
    game_id: UUID,
    move_data: MoveCreate,
    background_tasks: BackgroundTasks,
    current_user: Optional[User] = Depends(get_current_user_optional),
    game_service: GameService = Depends()
) -> MoveResponse:
    """
    Execute a move in the game.

    Features:
    - Complete rule validation
    - Turn management
    - State updates
    - Move history tracking
    - Win condition checking
    """
    try:
        move_result = await game_service.make_move(
            game_id=game_id,
            move_data=move_data,
            user_id=current_user.id if current_user else None
        )

        # Update game analytics in background
        background_tasks.add_task(
            game_service.update_analytics,
            game_id,
            move_result
        )

        logger.info(
            "Move executed successfully",
            extra={
                "event": "move_executed",
                "game_id": str(game_id),
                "player_index": move_data.player_index,
                "piece_id": str(move_data.piece_id) if move_data.piece_id else None,
                "dice_value": move_data.dice_value
            }
        )

        return move_result

    except GameNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )

    except InvalidMoveError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid move: {str(e)}"
        )

    except GameCompletedError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Game has already been completed"
        )

    except Exception as e:
        logger.error(f"Failed to execute move in game {game_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to execute move"
        )


@router.get("/{game_id}/moves", response_model=List[MoveResponse])
@cache_response(ttl=30)  # Cache for 30 seconds
async def get_moves(
    game_id: UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: Optional[User] = Depends(get_current_user_optional),
    game_service: GameService = Depends()
) -> List[MoveResponse]:
    """
    Get move history for a game.

    Features:
    - Pagination support
    - Complete move details
    - Chronological ordering
    - Performance optimized
    """
    try:
        moves = await game_service.get_moves(
            game_id=game_id,
            skip=skip,
            limit=limit,
            user_id=current_user.id if current_user else None
        )

        return moves

    except GameNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )

    except Exception as e:
        logger.error(f"Failed to get moves for game {game_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve moves"
        )


@router.get("/{game_id}/state", response_model=GameStateResponse)
@cache_response(ttl=5)  # Cache for 5 seconds (frequent updates)
async def get_game_state(
    game_id: UUID,
    current_user: Optional[User] = Depends(get_current_user_optional),
    game_service: GameService = Depends()
) -> GameStateResponse:
    """
    Get current game state for real-time updates.

    Features:
    - Minimal response payload
    - High-frequency polling support
    - Real-time game state
    - Optimized performance
    """
    try:
        game_state = await game_service.get_game_state(
            game_id=game_id,
            user_id=current_user.id if current_user else None
        )

        if not game_state:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Game not found"
            )

        return game_state

    except GameNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )

    except Exception as e:
        logger.error(f"Failed to get state for game {game_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve game state"
        )


@router.post("/{game_id}/players", response_model=PlayerResponse, status_code=status.HTTP_201_CREATED)
async def add_player(
    game_id: UUID,
    player_data: PlayerCreate,
    current_user: Optional[User] = Depends(get_current_user_optional),
    game_service: GameService = Depends()
) -> PlayerResponse:
    """
    Add a player to an existing game.

    Features:
    - Dynamic player addition
    - Game capacity validation
    - Player configuration
    - State consistency
    """
    try:
        player = await game_service.add_player(
            game_id=game_id,
            player_data=player_data,
            user_id=current_user.id if current_user else None
        )

        logger.info(
            "Player added to game",
            extra={
                "event": "player_added",
                "game_id": str(game_id),
                "player_name": player_data.name,
                "user_id": str(current_user.id) if current_user else None
            }
        )

        return player

    except GameNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )

    except GameFullError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Game is full"
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Failed to add player to game {game_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add player"
        )


@router.delete("/{game_id}/players/{player_index}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_player(
    game_id: UUID,
    player_index: int,
    current_user: Optional[User] = Depends(get_current_user_optional),
    game_service: GameService = Depends()
):
    """
    Remove a player from a game.

    Features:
    - Player removal validation
    - Game state adjustment
    - Turn management updates
    - Cleanup handling
    """
    try:
        success = await game_service.remove_player(
            game_id=game_id,
            player_index=player_index,
            user_id=current_user.id if current_user else None
        )

        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Player not found"
            )

        logger.info(
            "Player removed from game",
            extra={
                "event": "player_removed",
                "game_id": str(game_id),
                "player_index": player_index,
                "user_id": str(current_user.id) if current_user else None
            }
        )

    except GameNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Failed to remove player from game {game_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to remove player"
        )


@router.post("/{game_id}/start", response_model=GameResponse)
async def start_game(
    game_id: UUID,
    current_user: Optional[User] = Depends(get_current_user_optional),
    game_service: GameService = Depends()
) -> GameResponse:
    """
    Start a game that's in waiting status.

    Features:
    - Game initialization
    - Player setup completion
    - Board state creation
    - Turn assignment
    """
    try:
        game = await game_service.start_game(
            game_id=game_id,
            user_id=current_user.id if current_user else None
        )

        logger.info(
            "Game started successfully",
            extra={
                "event": "game_started",
                "game_id": str(game_id),
                "user_id": str(current_user.id) if current_user else None
            }
        )

        return game

    except GameNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"Failed to start game {game_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to start game"
        )


@router.post("/{game_id}/finish", response_model=GameResponse)
async def finish_game(
    game_id: UUID,
    current_user: Optional[User] = Depends(get_current_user_optional),
    game_service: GameService = Depends()
) -> GameResponse:
    """
    Manually finish a game (for early termination).

    Features:
    - Game termination
    - Final state calculation
    - Statistics recording
    - Cleanup initiation
    """
    try:
        game = await game_service.finish_game(
            game_id=game_id,
            user_id=current_user.id if current_user else None
        )

        logger.info(
            "Game finished manually",
            extra={
                "event": "game_finished",
                "game_id": str(game_id),
                "user_id": str(current_user.id) if current_user else None
            }
        )

        return game

    except GameNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )

    except Exception as e:
        logger.error(f"Failed to finish game {game_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to finish game"
        )