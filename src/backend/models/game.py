"""
Game Model

Core game entity representing a Ludo game session.
"""

import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from uuid import UUID
from enum import Enum


class GameStatus(Enum):
    """Game status enumeration."""
    WAITING = "waiting"      # Waiting for players
    PLAYING = "playing"      # Game in progress
    FINISHED = "finished"    # Game completed
    ABANDONED = "abandoned"  # Game abandoned


@dataclass
class Game:
    """
    Game entity representing a Ludo game session.

    Attributes:
        id: Unique game identifier
        status: Current game status
        player_count: Number of players in the game
        current_player_index: Index of current player
        consecutive_sixes: Number of consecutive sixes rolled
        winner_id: ID of winning player (if finished)
        created_by: User who created the game
        created_at: Game creation timestamp
        started_at: Game start timestamp
        finished_at: Game completion timestamp
        settings: Game configuration settings
        players: List of players in the game
    """

    id: UUID
    status: GameStatus = GameStatus.WAITING
    player_count: int = 2
    current_player_index: int = 0
    consecutive_sixes: int = 0
    winner_id: Optional[UUID] = None
    created_by: Optional[UUID] = None
    created_at: float = field(default_factory=time.time)
    started_at: Optional[float] = None
    finished_at: Optional[float] = None
    settings: Dict[str, Any] = field(default_factory=dict)
    players: List["Player"] = field(default_factory=list)

    def __post_init__(self):
        """Post-initialization validation."""
        if self.player_count < 2 or self.player_count > 4:
            raise ValueError("Player count must be between 2 and 4")

        if self.current_player_index < 0 or self.current_player_index >= self.player_count:
            self.current_player_index = 0

    def is_waiting(self) -> bool:
        """Check if game is waiting for players."""
        return self.status == GameStatus.WAITING

    def is_playing(self) -> bool:
        """Check if game is in progress."""
        return self.status == GameStatus.PLAYING

    def is_finished(self) -> bool:
        """Check if game is finished."""
        return self.status == GameStatus.FINISHED

    def is_abandoned(self) -> bool:
        """Check if game was abandoned."""
        return self.status == GameStatus.ABANDONED

    def get_current_player(self) -> Optional["Player"]:
        """Get the current active player."""
        if self.current_player_index < len(self.players):
            return self.players[self.current_player_index]
        return None

    def get_winner(self) -> Optional["Player"]:
        """Get the winning player if game is finished."""
        if self.winner_id:
            return next((p for p in self.players if p.id == self.winner_id), None)
        return None

    def start_game(self):
        """Start the game."""
        if self.status != GameStatus.WAITING:
            raise ValueError("Game cannot be started from current status")

        if len(self.players) < 2:
            raise ValueError("Need at least 2 players to start")

        self.status = GameStatus.PLAYING
        self.started_at = time.time()

    def finish_game(self, winner_id: Optional[UUID] = None):
        """Finish the game."""
        self.status = GameStatus.FINISHED
        self.finished_at = time.time()
        if winner_id:
            self.winner_id = winner_id

    def abandon_game(self):
        """Mark game as abandoned."""
        self.status = GameStatus.ABANDONED
        self.finished_at = time.time()

    def get_game_duration(self) -> Optional[float]:
        """Get game duration in seconds."""
        if not self.started_at:
            return None

        end_time = self.finished_at or time.time()
        return end_time - self.started_at

    def to_dict(self) -> Dict[str, Any]:
        """Convert game to dictionary representation."""
        return {
            "id": str(self.id),
            "status": self.status.value,
            "player_count": self.player_count,
            "current_player_index": self.current_player_index,
            "consecutive_sixes": self.consecutive_sixes,
            "winner_id": str(self.winner_id) if self.winner_id else None,
            "created_by": str(self.created_by) if self.created_by else None,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "settings": self.settings,
            "players": [player.to_dict() for player in self.players]
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Game":
        """Create game from dictionary representation."""
        from .player import Player

        # Convert string IDs back to UUID
        game_id = UUID(data["id"])
        winner_id = UUID(data["winner_id"]) if data.get("winner_id") else None
        created_by = UUID(data["created_by"]) if data.get("created_by") else None

        # Create players
        players = [Player.from_dict(p_data) for p_data in data.get("players", [])]

        return cls(
            id=game_id,
            status=GameStatus(data["status"]),
            player_count=data["player_count"],
            current_player_index=data["current_player_index"],
            consecutive_sixes=data["consecutive_sixes"],
            winner_id=winner_id,
            created_by=created_by,
            created_at=data["created_at"],
            started_at=data.get("started_at"),
            finished_at=data.get("finished_at"),
            settings=data.get("settings", {}),
            players=players
        )