"""
Authentication Schema Definitions

Pydantic schemas for authentication and user management API operations.
JWT token handling and user account validation.
"""

from typing import Optional
from uuid import UUID
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, validator


class UserCreate(BaseModel):
    """Schema for user registration."""

    username: str = Field(
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_-]+$",
        description="Username (alphanumeric, underscore, hyphen only)"
    )
    email: EmailStr = Field(
        description="Valid email address"
    )
    password: str = Field(
        min_length=8,
        max_length=128,
        description="Password (minimum 8 characters)"
    )
    display_name: Optional[str] = Field(
        None,
        max_length=100,
        description="Optional display name"
    )

    @validator('username')
    def validate_username(cls, v):
        """Validate username format."""
        if v.lower() in ['admin', 'root', 'system', 'api', 'www']:
            raise ValueError('Username is reserved')
        return v.lower()

    @validator('password')
    def validate_password_strength(cls, v):
        """Validate password strength."""
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v

    class Config:
        schema_extra = {
            "example": {
                "username": "alice_smith",
                "email": "alice@example.com",
                "password": "SecurePass123",
                "display_name": "Alice Smith"
            }
        }


class UserLogin(BaseModel):
    """Schema for user login."""

    username_or_email: str = Field(
        min_length=3,
        description="Username or email address"
    )
    password: str = Field(
        min_length=1,
        description="Password"
    )

    class Config:
        schema_extra = {
            "example": {
                "username_or_email": "alice_smith",
                "password": "SecurePass123"
            }
        }


class TokenResponse(BaseModel):
    """Schema for authentication token response."""

    access_token: str = Field(description="JWT access token")
    refresh_token: str = Field(description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(description="Access token expiration in seconds")
    user: "UserResponse" = Field(description="User information")

    class Config:
        schema_extra = {
            "example": {
                "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                "token_type": "bearer",
                "expires_in": 1800,
                "user": {
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "username": "alice_smith",
                    "email": "alice@example.com",
                    "display_name": "Alice Smith"
                }
            }
        }


class RefreshTokenRequest(BaseModel):
    """Schema for token refresh request."""

    refresh_token: str = Field(description="Valid refresh token")

    class Config:
        schema_extra = {
            "example": {
                "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
            }
        }


class UserResponse(BaseModel):
    """Schema for user information in responses."""

    id: UUID
    username: str
    email: str
    display_name: Optional[str] = None
    is_active: bool = True
    is_verified: bool = False
    created_at: datetime
    last_login: Optional[datetime] = None

    @classmethod
    def from_orm(cls, user) -> "UserResponse":
        """Create response from user model."""
        return cls(
            id=user.id,
            username=user.username,
            email=user.email,
            display_name=user.display_name,
            is_active=user.is_active,
            is_verified=user.is_verified,
            created_at=user.created_at,
            last_login=user.last_login
        )

    class Config:
        orm_mode = True
        schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "username": "alice_smith",
                "email": "alice@example.com",
                "display_name": "Alice Smith",
                "is_active": True,
                "is_verified": False,
                "created_at": "2024-01-01T12:00:00Z",
                "last_login": "2024-01-02T10:30:00Z"
            }
        }


class PasswordChangeRequest(BaseModel):
    """Schema for password change request."""

    current_password: str = Field(description="Current password")
    new_password: str = Field(
        min_length=8,
        max_length=128,
        description="New password"
    )

    @validator('new_password')
    def validate_new_password_strength(cls, v):
        """Validate new password strength."""
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v

    class Config:
        schema_extra = {
            "example": {
                "current_password": "OldPassword123",
                "new_password": "NewSecurePass456"
            }
        }


class PasswordResetRequest(BaseModel):
    """Schema for password reset request."""

    email: EmailStr = Field(description="Email address for password reset")

    class Config:
        schema_extra = {
            "example": {
                "email": "alice@example.com"
            }
        }


class PasswordResetConfirm(BaseModel):
    """Schema for password reset confirmation."""

    token: str = Field(description="Password reset token")
    new_password: str = Field(
        min_length=8,
        max_length=128,
        description="New password"
    )

    @validator('new_password')
    def validate_password_strength(cls, v):
        """Validate password strength."""
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v

    class Config:
        schema_extra = {
            "example": {
                "token": "abc123def456...",
                "new_password": "NewSecurePass456"
            }
        }


class EmailVerificationRequest(BaseModel):
    """Schema for email verification request."""

    token: str = Field(description="Email verification token")

    class Config:
        schema_extra = {
            "example": {
                "token": "abc123def456..."
            }
        }


class UserUpdateRequest(BaseModel):
    """Schema for user profile update."""

    display_name: Optional[str] = Field(
        None,
        max_length=100,
        description="Display name"
    )
    email: Optional[EmailStr] = Field(
        None,
        description="Email address"
    )

    class Config:
        schema_extra = {
            "example": {
                "display_name": "Alice Johnson",
                "email": "alice.johnson@example.com"
            }
        }


class SessionResponse(BaseModel):
    """Schema for session information."""

    id: str
    device_info: Optional[str] = None
    ip_address: Optional[str] = None
    location: Optional[str] = None
    created_at: datetime
    last_activity: datetime
    is_current: bool = False

    class Config:
        schema_extra = {
            "example": {
                "id": "session_123",
                "device_info": "Chrome 96.0.4664.110 on macOS",
                "ip_address": "192.168.1.100",
                "location": "San Francisco, CA",
                "created_at": "2024-01-01T12:00:00Z",
                "last_activity": "2024-01-02T10:30:00Z",
                "is_current": True
            }
        }


class TokenValidationResponse(BaseModel):
    """Schema for token validation response."""

    is_valid: bool
    user_id: Optional[UUID] = None
    username: Optional[str] = None
    expires_at: Optional[datetime] = None
    scopes: Optional[list] = Field(default_factory=list)

    class Config:
        schema_extra = {
            "example": {
                "is_valid": True,
                "user_id": "123e4567-e89b-12d3-a456-426614174000",
                "username": "alice_smith",
                "expires_at": "2024-01-02T12:00:00Z",
                "scopes": ["read", "write"]
            }
        }


# Forward reference updates
TokenResponse.model_rebuild()