"""
User Schema Definitions

Schemas for user management, profiles, and statistics.
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from uuid import UUID

from pydantic import BaseModel, Field


class UserProfileResponse(BaseModel):
    """Schema for user profile response."""

    id: UUID
    username: str
    display_name: Optional[str] = None
    created_at: datetime
    games_played: int = 0
    games_won: int = 0
    win_rate: float = 0.0

    class Config:
        schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "username": "alice_smith",
                "display_name": "Alice Smith",
                "created_at": "2024-01-01T12:00:00Z",
                "games_played": 25,
                "games_won": 15,
                "win_rate": 0.6
            }
        }


class UserStatsResponse(BaseModel):
    """Schema for user statistics response."""

    games_played: int = 0
    games_won: int = 0
    games_lost: int = 0
    win_rate: float = 0.0
    total_playtime_minutes: int = 0
    average_game_duration_minutes: float = 0.0
    longest_game_minutes: int = 0
    fastest_win_minutes: Optional[int] = None
    pieces_finished: int = 0
    pieces_captured: int = 0
    pieces_lost: int = 0

    class Config:
        schema_extra = {
            "example": {
                "games_played": 50,
                "games_won": 32,
                "games_lost": 18,
                "win_rate": 0.64,
                "total_playtime_minutes": 750,
                "average_game_duration_minutes": 15.0,
                "longest_game_minutes": 45,
                "fastest_win_minutes": 8,
                "pieces_finished": 128,
                "pieces_captured": 45,
                "pieces_lost": 23
            }
        }


class UserPreferencesUpdate(BaseModel):
    """Schema for updating user preferences."""

    preferred_color: Optional[str] = None
    animation_speed: Optional[str] = Field(None, pattern="^(slow|normal|fast)$")
    sound_enabled: Optional[bool] = None
    music_enabled: Optional[bool] = None
    notifications_enabled: Optional[bool] = None

    class Config:
        schema_extra = {
            "example": {
                "preferred_color": "red",
                "animation_speed": "fast",
                "sound_enabled": True,
                "music_enabled": False,
                "notifications_enabled": True
            }
        }


class UserPreferencesResponse(BaseModel):
    """Schema for user preferences response."""

    preferred_color: str = "red"
    animation_speed: str = "normal"
    sound_enabled: bool = True
    music_enabled: bool = True
    notifications_enabled: bool = True

    class Config:
        schema_extra = {
            "example": {
                "preferred_color": "red",
                "animation_speed": "normal",
                "sound_enabled": True,
                "music_enabled": True,
                "notifications_enabled": True
            }
        }


class UserGameHistoryResponse(BaseModel):
    """Schema for user game history entry."""

    game_id: UUID
    status: str
    duration_minutes: Optional[int] = None
    player_count: int
    position: Optional[int] = None  # Final position (1st, 2nd, etc.)
    won: bool = False
    pieces_finished: int = 0
    created_at: datetime
    finished_at: Optional[datetime] = None

    class Config:
        schema_extra = {
            "example": {
                "game_id": "123e4567-e89b-12d3-a456-426614174001",
                "status": "finished",
                "duration_minutes": 12,
                "player_count": 4,
                "position": 1,
                "won": True,
                "pieces_finished": 4,
                "created_at": "2024-01-01T12:00:00Z",
                "finished_at": "2024-01-01T12:12:00Z"
            }
        }


class UserAchievementResponse(BaseModel):
    """Schema for user achievement response."""

    id: UUID
    name: str
    description: str
    category: str
    rarity: str  # common, rare, epic, legendary
    unlocked_at: Optional[datetime] = None
    progress: float = 0.0  # 0.0 to 1.0

    class Config:
        schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174002",
                "name": "First Victory",
                "description": "Win your first game of Ludo",
                "category": "beginner",
                "rarity": "common",
                "unlocked_at": "2024-01-01T12:15:00Z",
                "progress": 1.0
            }
        }