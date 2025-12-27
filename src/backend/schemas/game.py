"""
Game Schema Definitions

Pydantic schemas for game-related API requests and responses.
Type-safe data validation and serialization for all game operations.
"""

import time
from datetime import datetime
from typing import List, Optional, Dict, Any
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, Field, validator

from models.game import GameStatus
from models.player import PlayerColor
from models.move import MoveType


class GameCreate(BaseModel):
    """Schema for creating a new game."""

    players: List["PlayerCreate"] = Field(
        min_items=2,
        max_items=4,
        description="List of players (2-4 players required)"
    )
    settings: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="Optional game settings"
    )

    @validator('players')
    def validate_unique_names(cls, v):
        """Ensure all player names are unique."""
        names = [player.name for player in v if player.name]
        if len(names) != len(set(names)):
            raise ValueError("Player names must be unique")
        return v

    @validator('players')
    def validate_unique_colors(cls, v):
        """Ensure all player colors are unique."""
        colors = [player.color for player in v]
        if len(colors) != len(set(colors)):
            raise ValueError("Player colors must be unique")
        return v

    class Config:
        schema_extra = {
            "example": {
                "players": [
                    {"name": "Alice", "color": "red"},
                    {"name": "Bob", "color": "blue"},
                    {"name": "Charlie", "color": "green"},
                    {"name": "Diana", "color": "yellow"}
                ],
                "settings": {
                    "animation_speed": "normal",
                    "sound_enabled": True,
                    "auto_move_single_piece": False
                }
            }
        }


class GameUpdate(BaseModel):
    """Schema for updating game settings."""

    settings: Optional[Dict[str, Any]] = Field(
        None,
        description="Game settings to update"
    )

    class Config:
        schema_extra = {
            "example": {
                "settings": {
                    "animation_speed": "fast",
                    "sound_enabled": False
                }
            }
        }


class PlayerCreate(BaseModel):
    """Schema for creating a player."""

    name: str = Field(
        min_length=1,
        max_length=50,
        description="Player display name"
    )
    color: PlayerColor = Field(
        description="Player color (red, blue, green, yellow)"
    )
    user_id: Optional[UUID] = Field(
        None,
        description="Optional associated user ID"
    )

    class Config:
        use_enum_values = True
        schema_extra = {
            "example": {
                "name": "Alice",
                "color": "red",
                "user_id": None
            }
        }


class PlayerResponse(BaseModel):
    """Schema for player information in responses."""

    id: UUID
    game_id: UUID
    player_index: int
    name: str
    color: PlayerColor
    pieces_finished: int = 0
    is_winner: bool = False
    user_id: Optional[UUID] = None
    pieces: Optional[List["PieceResponse"]] = None

    class Config:
        use_enum_values = True
        schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "game_id": "123e4567-e89b-12d3-a456-426614174001",
                "player_index": 0,
                "name": "Alice",
                "color": "red",
                "pieces_finished": 2,
                "is_winner": False,
                "user_id": None,
                "pieces": []
            }
        }


class PieceResponse(BaseModel):
    """Schema for piece information in responses."""

    id: UUID
    piece_index: int
    position: Optional[int] = None
    is_home: bool = True
    is_safe: bool = True
    is_finished: bool = False

    class Config:
        schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174002",
                "piece_index": 0,
                "position": 15,
                "is_home": False,
                "is_safe": True,
                "is_finished": False
            }
        }


class MoveCreate(BaseModel):
    """Schema for creating a move."""

    player_index: int = Field(
        ge=0,
        le=3,
        description="Index of player making the move (0-3)"
    )
    piece_id: UUID = Field(
        description="ID of piece to move"
    )
    dice_value: int = Field(
        ge=1,
        le=6,
        description="Dice value for the move (1-6)"
    )

    class Config:
        schema_extra = {
            "example": {
                "player_index": 0,
                "piece_id": "123e4567-e89b-12d3-a456-426614174002",
                "dice_value": 4
            }
        }


class MoveResponse(BaseModel):
    """Schema for move execution response."""

    id: UUID
    game_id: UUID
    player_index: int
    piece_id: UUID
    dice_value: int
    from_position: Optional[int] = None
    to_position: Optional[int] = None
    move_type: MoveType
    timestamp: float
    game_completed: bool = False
    winner_player_index: Optional[int] = None
    next_player_index: int
    valid_moves: List[Dict[str, Any]] = Field(default_factory=list)

    class Config:
        use_enum_values = True
        schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174003",
                "game_id": "123e4567-e89b-12d3-a456-426614174001",
                "player_index": 0,
                "piece_id": "123e4567-e89b-12d3-a456-426614174002",
                "dice_value": 4,
                "from_position": 15,
                "to_position": 19,
                "move_type": "normal",
                "timestamp": 1640995200.0,
                "game_completed": False,
                "winner_player_index": None,
                "next_player_index": 1,
                "valid_moves": []
            }
        }


class GameResponse(BaseModel):
    """Schema for game information in responses."""

    id: UUID
    status: GameStatus
    player_count: int
    current_player_index: int = 0
    consecutive_sixes: int = 0
    winner_id: Optional[UUID] = None
    created_by: Optional[UUID] = None
    created_at: float
    started_at: Optional[float] = None
    finished_at: Optional[float] = None
    settings: Dict[str, Any] = Field(default_factory=dict)
    players: List[PlayerResponse]

    @classmethod
    def from_game(cls, game) -> "GameResponse":
        """Create response from game model."""
        return cls(
            id=game.id,
            status=game.status,
            player_count=game.player_count,
            current_player_index=game.current_player_index,
            consecutive_sixes=game.consecutive_sixes,
            winner_id=game.winner_id,
            created_by=getattr(game, 'created_by', None),
            created_at=game.created_at,
            started_at=getattr(game, 'started_at', None),
            finished_at=getattr(game, 'finished_at', None),
            settings=game.settings,
            players=[
                PlayerResponse(
                    id=p.id,
                    game_id=p.game_id,
                    player_index=p.player_index,
                    name=p.name,
                    color=p.color,
                    pieces_finished=p.pieces_finished,
                    is_winner=p.is_winner,
                    user_id=getattr(p, 'user_id', None),
                    pieces=[
                        PieceResponse(
                            id=piece.id,
                            piece_index=piece.piece_index,
                            position=piece.board_position,
                            is_home=piece.is_home,
                            is_safe=piece.is_safe,
                            is_finished=piece.is_finished
                        )
                        for piece in p.pieces
                    ] if hasattr(p, 'pieces') else []
                )
                for p in game.players
            ]
        )

    class Config:
        use_enum_values = True
        schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174001",
                "status": "playing",
                "player_count": 4,
                "current_player_index": 0,
                "consecutive_sixes": 0,
                "winner_id": None,
                "created_by": None,
                "created_at": 1640995200.0,
                "started_at": 1640995300.0,
                "finished_at": None,
                "settings": {
                    "animation_speed": "normal",
                    "sound_enabled": True
                },
                "players": []
            }
        }


class GameStateResponse(BaseModel):
    """Schema for minimal game state for real-time updates."""

    game_id: UUID
    status: GameStatus
    current_player_index: int
    consecutive_sixes: int
    players: List[Dict[str, Any]]
    last_updated: float

    class Config:
        use_enum_values = True
        schema_extra = {
            "example": {
                "game_id": "123e4567-e89b-12d3-a456-426614174001",
                "status": "playing",
                "current_player_index": 0,
                "consecutive_sixes": 0,
                "players": [
                    {
                        "player_index": 0,
                        "name": "Alice",
                        "color": "red",
                        "pieces_finished": 2,
                        "is_winner": False
                    }
                ],
                "last_updated": 1640995200.0
            }
        }


class GameListResponse(BaseModel):
    """Schema for paginated game list response."""

    games: List[GameResponse]
    total_count: int
    skip: int
    limit: int
    has_more: bool = False

    @validator('has_more', always=True)
    def calculate_has_more(cls, v, values):
        """Calculate if there are more games."""
        if 'games' in values and 'total_count' in values and 'skip' in values:
            current_count = values['skip'] + len(values['games'])
            return current_count < values['total_count']
        return False

    class Config:
        schema_extra = {
            "example": {
                "games": [],
                "total_count": 25,
                "skip": 0,
                "limit": 10,
                "has_more": True
            }
        }


class DiceRollRequest(BaseModel):
    """Schema for dice roll request."""

    player_index: int = Field(
        ge=0,
        le=3,
        description="Index of player rolling dice"
    )

    class Config:
        schema_extra = {
            "example": {
                "player_index": 0
            }
        }


class DiceRollResponse(BaseModel):
    """Schema for dice roll response."""

    value: int = Field(
        ge=1,
        le=6,
        description="Dice value rolled"
    )
    player_index: int
    timestamp: float
    can_roll_again: bool = False
    consecutive_sixes: int = 0
    valid_moves: List[Dict[str, Any]] = Field(default_factory=list)

    class Config:
        schema_extra = {
            "example": {
                "value": 4,
                "player_index": 0,
                "timestamp": 1640995200.0,
                "can_roll_again": False,
                "consecutive_sixes": 0,
                "valid_moves": [
                    {
                        "piece_id": "123e4567-e89b-12d3-a456-426614174002",
                        "piece_index": 0,
                        "from_position": 15,
                        "to_position": 19,
                        "move_type": "normal"
                    }
                ]
            }
        }


class ValidMovesResponse(BaseModel):
    """Schema for valid moves response."""

    game_id: UUID
    player_index: int
    dice_value: int
    valid_moves: List[Dict[str, Any]]
    has_valid_moves: bool

    @validator('has_valid_moves', always=True)
    def calculate_has_valid_moves(cls, v, values):
        """Calculate if player has valid moves."""
        if 'valid_moves' in values:
            return len(values['valid_moves']) > 0
        return False

    class Config:
        schema_extra = {
            "example": {
                "game_id": "123e4567-e89b-12d3-a456-426614174001",
                "player_index": 0,
                "dice_value": 4,
                "valid_moves": [],
                "has_valid_moves": False
            }
        }


# Update forward references
GameCreate.model_rebuild()
PlayerCreate.model_rebuild()
PlayerResponse.model_rebuild()
GameResponse.model_rebuild()