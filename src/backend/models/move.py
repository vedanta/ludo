"""
Move Model

Move entity for game action tracking.
"""

import time
from dataclasses import dataclass
from typing import Optional, Dict, Any
from uuid import UUID
from enum import Enum


class MoveType(Enum):
    """Move type enumeration."""
    START = "start"        # Moving piece from home to start
    NORMAL = "normal"      # Regular movement on board
    CAPTURE = "capture"    # Capturing opponent's piece
    FINISH = "finish"      # Moving piece to finish area


@dataclass
class Move:
    """
    Move entity representing a game action.

    Attributes:
        id: Unique move identifier
        game_id: ID of the game this move belongs to
        player_id: ID of the player making the move
        piece_id: ID of the piece being moved
        dice_value: Value rolled on the dice
        from_position: Starting position (None if from home)
        to_position: Ending position (None if invalid move)
        move_type: Type of move performed
        timestamp: When the move was executed
        is_valid: Whether the move was valid
        captured_piece_id: ID of captured piece (if any)
    """

    id: UUID
    game_id: UUID
    player_id: UUID
    piece_id: UUID
    dice_value: int
    from_position: Optional[int] = None
    to_position: Optional[int] = None
    move_type: MoveType = MoveType.NORMAL
    timestamp: float = None
    is_valid: bool = True
    captured_piece_id: Optional[UUID] = None

    def __post_init__(self):
        """Post-initialization setup."""
        if self.timestamp is None:
            self.timestamp = time.time()

        # Validate dice value
        if self.dice_value < 1 or self.dice_value > 6:
            raise ValueError("Dice value must be between 1 and 6")

        # Validate positions
        if self.from_position is not None:
            if self.from_position < 0 or self.from_position >= 52:
                raise ValueError("From position must be between 0 and 51")

        if self.to_position is not None:
            if self.to_position < 0 or self.to_position >= 52:
                raise ValueError("To position must be between 0 and 51")

    def is_starting_move(self) -> bool:
        """Check if this is a move from home to start."""
        return self.move_type == MoveType.START

    def is_capture_move(self) -> bool:
        """Check if this move captured an opponent's piece."""
        return self.move_type == MoveType.CAPTURE

    def is_finishing_move(self) -> bool:
        """Check if this move finished a piece."""
        return self.move_type == MoveType.FINISH

    def get_distance(self) -> Optional[int]:
        """Get the distance moved (if applicable)."""
        if self.from_position is not None and self.to_position is not None:
            return abs(self.to_position - self.from_position)
        return None

    def to_dict(self) -> Dict[str, Any]:
        """Convert move to dictionary representation."""
        return {
            "id": str(self.id),
            "game_id": str(self.game_id),
            "player_id": str(self.player_id),
            "piece_id": str(self.piece_id),
            "dice_value": self.dice_value,
            "from_position": self.from_position,
            "to_position": self.to_position,
            "move_type": self.move_type.value,
            "timestamp": self.timestamp,
            "is_valid": self.is_valid,
            "captured_piece_id": str(self.captured_piece_id) if self.captured_piece_id else None
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Move":
        """Create move from dictionary representation."""
        # Convert string IDs back to UUID
        move_id = UUID(data["id"])
        game_id = UUID(data["game_id"])
        player_id = UUID(data["player_id"])
        piece_id = UUID(data["piece_id"])
        captured_piece_id = UUID(data["captured_piece_id"]) if data.get("captured_piece_id") else None

        return cls(
            id=move_id,
            game_id=game_id,
            player_id=player_id,
            piece_id=piece_id,
            dice_value=data["dice_value"],
            from_position=data.get("from_position"),
            to_position=data.get("to_position"),
            move_type=MoveType(data["move_type"]),
            timestamp=data["timestamp"],
            is_valid=data["is_valid"],
            captured_piece_id=captured_piece_id
        )