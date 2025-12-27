"""
User Model

User entity for authentication and profile management.
"""

import time
from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID


@dataclass
class User:
    """
    User entity for authentication and profile management.

    Attributes:
        id: Unique user identifier
        username: User's unique username
        email: User's email address
        display_name: Optional display name
        is_active: Whether the user account is active
        is_verified: Whether the user's email is verified
        created_at: Account creation timestamp
        last_login: Last login timestamp
    """

    id: UUID
    username: str
    email: str
    display_name: Optional[str] = None
    is_active: bool = True
    is_verified: bool = False
    created_at: datetime = None
    last_login: Optional[datetime] = None

    def __post_init__(self):
        """Post-initialization setup."""
        if self.created_at is None:
            self.created_at = datetime.utcnow()

        # Validate required fields
        if not self.username or len(self.username.strip()) == 0:
            raise ValueError("Username cannot be empty")

        if not self.email or len(self.email.strip()) == 0:
            raise ValueError("Email cannot be empty")

        # Basic email validation
        if "@" not in self.email:
            raise ValueError("Invalid email format")

    def update_last_login(self):
        """Update last login timestamp to now."""
        self.last_login = datetime.utcnow()

    def deactivate(self):
        """Deactivate the user account."""
        self.is_active = False

    def activate(self):
        """Activate the user account."""
        self.is_active = True

    def verify_email(self):
        """Mark user's email as verified."""
        self.is_verified = True

    def to_dict(self) -> Dict[str, Any]:
        """Convert user to dictionary representation."""
        return {
            "id": str(self.id),
            "username": self.username,
            "email": self.email,
            "display_name": self.display_name,
            "is_active": self.is_active,
            "is_verified": self.is_verified,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_login": self.last_login.isoformat() if self.last_login else None
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "User":
        """Create user from dictionary representation."""
        # Convert string ID back to UUID
        user_id = UUID(data["id"])

        # Parse datetime strings
        created_at = None
        if data.get("created_at"):
            created_at = datetime.fromisoformat(data["created_at"])

        last_login = None
        if data.get("last_login"):
            last_login = datetime.fromisoformat(data["last_login"])

        return cls(
            id=user_id,
            username=data["username"],
            email=data["email"],
            display_name=data.get("display_name"),
            is_active=data["is_active"],
            is_verified=data["is_verified"],
            created_at=created_at,
            last_login=last_login
        )