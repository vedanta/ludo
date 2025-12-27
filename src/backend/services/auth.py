"""
Authentication Service Stub

Basic authentication service for JWT token handling.
Future implementation will include full user management.
"""

import logging
from typing import Optional
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer

from core.exceptions import InvalidTokenError, TokenExpiredError

logger = logging.getLogger(__name__)
security = HTTPBearer(auto_error=False)


class User:
    """Basic user model for authentication."""

    def __init__(self, id: UUID, username: str, email: str):
        self.id = id
        self.username = username
        self.email = email


async def get_current_user_from_token(token: str) -> User:
    """
    Get user from JWT token (stub implementation).

    Args:
        token: JWT access token

    Returns:
        User: Authenticated user

    Raises:
        InvalidTokenError: If token is invalid
        TokenExpiredError: If token is expired
    """
    # Stub implementation - in production this would:
    # 1. Decode and validate JWT token
    # 2. Check token expiration
    # 3. Look up user in database
    # 4. Validate user is active

    if not token or token == "invalid":
        raise InvalidTokenError("Invalid token")

    if token == "expired":
        raise TokenExpiredError("Token expired")

    # Return a dummy user for testing
    from uuid import uuid4
    return User(
        id=uuid4(),
        username="test_user",
        email="test@example.com"
    )


async def get_current_user(
    credentials = Depends(security)
) -> User:
    """
    Dependency to get current authenticated user.

    Returns:
        User: Current authenticated user

    Raises:
        HTTPException: If not authenticated
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )

    try:
        return await get_current_user_from_token(credentials.credentials)
    except (InvalidTokenError, TokenExpiredError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )


async def get_current_user_optional(
    credentials = Depends(security)
) -> Optional[User]:
    """
    Dependency to get current user (optional authentication).

    Returns:
        Optional[User]: Current user if authenticated, None otherwise
    """
    if not credentials:
        return None

    try:
        return await get_current_user_from_token(credentials.credentials)
    except (InvalidTokenError, TokenExpiredError):
        return None


async def get_current_user_from_websocket(websocket) -> User:
    """
    Get current user from WebSocket connection.

    Args:
        websocket: WebSocket connection

    Returns:
        User: Authenticated user

    Raises:
        InvalidTokenError: If authentication fails
    """
    # Extract token from query params or headers
    token = websocket.query_params.get("token")

    if not token:
        # Try to get from headers if available
        auth_header = websocket.headers.get("authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header[7:]

    if not token:
        raise InvalidTokenError("No authentication token provided")

    return await get_current_user_from_token(token)