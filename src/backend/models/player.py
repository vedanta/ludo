"""
Player Model

Player entity for Ludo game representation.
"""

import time
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from uuid import UUID
from enum import Enum


class PlayerColor(Enum):
    """Player color enumeration."""
    RED = "red"
    BLUE = "blue"
    GREEN = "green"
    YELLOW = "yellow"


@dataclass
class Player:
    """
    Player entity representing a game participant.

    Attributes:
        id: Unique player identifier
        game_id: ID of the game this player belongs to
        player_index: Player's position in the game (0-3)
        name: Player's display name
        color: Player's assigned color
        pieces_finished: Number of pieces that reached the finish
        is_winner: Whether this player won the game
        user_id: Optional associated user ID
        pieces: List of player's game pieces
    """

    id: UUID
    game_id: UUID
    player_index: int
    name: str
    color: PlayerColor
    pieces_finished: int = 0
    is_winner: bool = False
    user_id: Optional[UUID] = None
    pieces: List["Piece"] = field(default_factory=list)

    def __post_init__(self):
        """Post-initialization validation."""
        if self.player_index < 0 or self.player_index > 3:
            raise ValueError("Player index must be between 0 and 3")

        if self.pieces_finished < 0 or self.pieces_finished > 4:
            raise ValueError("Pieces finished must be between 0 and 4")

        if len(self.name.strip()) == 0:
            raise ValueError("Player name cannot be empty")

    def add_piece(self, piece: "Piece"):
        """Add a piece to this player."""
        if len(self.pieces) >= 4:
            raise ValueError("Player cannot have more than 4 pieces")
        self.pieces.append(piece)

    def get_pieces_at_home(self) -> List["Piece"]:
        """Get all pieces currently at home."""
        return [piece for piece in self.pieces if piece.is_home]

    def get_pieces_on_board(self) -> List["Piece"]:
        """Get all pieces currently on the board."""
        return [piece for piece in self.pieces if not piece.is_home and not piece.is_finished]

    def get_finished_pieces(self) -> List["Piece"]:
        """Get all pieces that have finished."""
        return [piece for piece in self.pieces if piece.is_finished]

    def has_won(self) -> bool:
        """Check if player has won (all pieces finished)."""
        return self.pieces_finished >= 4

    def finish_piece(self):
        """Mark another piece as finished."""
        if self.pieces_finished < 4:
            self.pieces_finished += 1

        if self.pieces_finished >= 4:
            self.is_winner = True

    def to_dict(self) -> Dict[str, Any]:
        """Convert player to dictionary representation."""
        return {
            "id": str(self.id),
            "game_id": str(self.game_id),
            "player_index": self.player_index,
            "name": self.name,
            "color": self.color.value,
            "pieces_finished": self.pieces_finished,
            "is_winner": self.is_winner,
            "user_id": str(self.user_id) if self.user_id else None,
            "pieces": [piece.to_dict() for piece in self.pieces]
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Player":
        """Create player from dictionary representation."""
        from .piece import Piece

        # Convert string IDs back to UUID
        player_id = UUID(data["id"])
        game_id = UUID(data["game_id"])
        user_id = UUID(data["user_id"]) if data.get("user_id") else None

        # Create pieces
        pieces = [Piece.from_dict(p_data) for p_data in data.get("pieces", [])]

        return cls(
            id=player_id,
            game_id=game_id,
            player_index=data["player_index"],
            name=data["name"],
            color=PlayerColor(data["color"]),
            pieces_finished=data["pieces_finished"],
            is_winner=data["is_winner"],
            user_id=user_id,
            pieces=pieces
        )