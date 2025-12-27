"""
Piece Model

Game piece entity for Ludo board representation.
"""

import time
from dataclasses import dataclass
from typing import Optional, Dict, Any
from uuid import UUID
from enum import Enum


class PiecePosition(Enum):
    """Piece position enumeration."""
    HOME = "home"
    BOARD = "board"
    FINISHED = "finished"


@dataclass
class Piece:
    """
    Piece entity representing a player's game piece.

    Attributes:
        id: Unique piece identifier
        player_id: ID of the player who owns this piece
        piece_index: Piece's index within the player's pieces (0-3)
        position: Current position type
        board_position: Specific position on the board (if not home/finished)
        is_home: Whether the piece is at home
        is_safe: Whether the piece is on a safe square
        is_finished: Whether the piece has reached the finish
    """

    id: UUID
    player_id: UUID
    piece_index: int
    position: PiecePosition = PiecePosition.HOME
    board_position: Optional[int] = None
    is_home: bool = True
    is_safe: bool = True
    is_finished: bool = False

    def __post_init__(self):
        """Post-initialization validation."""
        if self.piece_index < 0 or self.piece_index > 3:
            raise ValueError("Piece index must be between 0 and 3")

        # Validate position consistency
        if self.is_home and self.position != PiecePosition.HOME:
            raise ValueError("Piece marked as home but position is not HOME")

        if self.is_finished and self.position != PiecePosition.FINISHED:
            raise ValueError("Piece marked as finished but position is not FINISHED")

        if self.board_position is not None:
            if self.board_position < 0 or self.board_position >= 52:
                raise ValueError("Board position must be between 0 and 51")

    def move_to_start(self, start_position: int):
        """Move piece from home to starting position."""
        if not self.is_home:
            raise ValueError("Piece is not at home")

        self.is_home = False
        self.position = PiecePosition.BOARD
        self.board_position = start_position
        self.is_safe = True  # Starting position is safe

    def move_to_position(self, new_position: int, is_safe_position: bool = False):
        """Move piece to a new board position."""
        if self.is_home or self.is_finished:
            raise ValueError("Cannot move piece that is at home or finished")

        self.board_position = new_position
        self.is_safe = is_safe_position

    def capture(self):
        """Capture this piece and send it back home."""
        if self.is_home or self.is_finished or self.is_safe:
            raise ValueError("Cannot capture piece that is home, finished, or on safe square")

        self.is_home = True
        self.position = PiecePosition.HOME
        self.board_position = None
        self.is_safe = True

    def finish(self):
        """Mark piece as finished."""
        if self.is_home:
            raise ValueError("Cannot finish piece that is at home")

        self.is_finished = True
        self.position = PiecePosition.FINISHED
        self.is_safe = True

    def can_be_captured(self) -> bool:
        """Check if this piece can be captured."""
        return not (self.is_home or self.is_finished or self.is_safe)

    def to_dict(self) -> Dict[str, Any]:
        """Convert piece to dictionary representation."""
        return {
            "id": str(self.id),
            "player_id": str(self.player_id),
            "piece_index": self.piece_index,
            "position": self.position.value,
            "board_position": self.board_position,
            "is_home": self.is_home,
            "is_safe": self.is_safe,
            "is_finished": self.is_finished
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Piece":
        """Create piece from dictionary representation."""
        # Convert string IDs back to UUID
        piece_id = UUID(data["id"])
        player_id = UUID(data["player_id"])

        return cls(
            id=piece_id,
            player_id=player_id,
            piece_index=data["piece_index"],
            position=PiecePosition(data["position"]),
            board_position=data.get("board_position"),
            is_home=data["is_home"],
            is_safe=data["is_safe"],
            is_finished=data["is_finished"]
        )