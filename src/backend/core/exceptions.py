"""
Custom Exception Classes

Application-specific exceptions for error handling.
"""


class LudoGameError(Exception):
    """Base exception for Ludo game errors."""
    pass


class GameNotFoundError(LudoGameError):
    """Raised when a game is not found."""
    pass


class PlayerNotFoundError(LudoGameError):
    """Raised when a player is not found."""
    pass


class InvalidMoveError(LudoGameError):
    """Raised when an invalid move is attempted."""
    pass


class GameFullError(LudoGameError):
    """Raised when trying to add a player to a full game."""
    pass


class GameCompletedError(LudoGameError):
    """Raised when trying to modify a completed game."""
    pass


class InvalidGameStateError(LudoGameError):
    """Raised when game state is invalid."""
    pass


# Authentication exceptions
class AuthenticationError(Exception):
    """Base exception for authentication errors."""
    pass


class InvalidTokenError(AuthenticationError):
    """Raised when JWT token is invalid."""
    pass


class TokenExpiredError(AuthenticationError):
    """Raised when JWT token is expired."""
    pass


class InvalidCredentialsError(AuthenticationError):
    """Raised when user credentials are invalid."""
    pass


class UserNotFoundError(AuthenticationError):
    """Raised when user is not found."""
    pass


class UserAlreadyExistsError(AuthenticationError):
    """Raised when trying to create a user that already exists."""
    pass


# API exceptions
class APIError(Exception):
    """Base exception for API errors."""
    pass


class ValidationError(APIError):
    """Raised when request validation fails."""
    pass


class RateLimitExceededError(APIError):
    """Raised when rate limit is exceeded."""
    pass


class ServiceUnavailableError(APIError):
    """Raised when service is unavailable."""
    pass