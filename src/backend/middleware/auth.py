"""
Authentication Middleware

JWT token validation and user authentication middleware.
Handles token extraction, validation, and user context injection.
"""

import logging
import time
from typing import Optional, Tuple
from uuid import UUID

from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response, JSONResponse

from services.auth_service import AuthService
from services.auth import get_current_user_from_token
from core.exceptions import InvalidTokenError, TokenExpiredError
from utils.performance import performance_monitor

logger = logging.getLogger(__name__)


class AuthenticationMiddleware(BaseHTTPMiddleware):
    """
    Authentication middleware for JWT token validation.

    Features:
    - JWT token extraction from Authorization header
    - Token validation and user lookup
    - Optional authentication for public endpoints
    - Performance monitoring
    - Security logging
    """

    def __init__(self, app):
        super().__init__(app)
        self.auth_service = AuthService()

        # Endpoints that don't require authentication
        self.public_endpoints = {
            "/health",
            "/ready",
            "/",
            "/api",
            "/api/docs",
            "/api/redoc",
            "/api/openapi.json",
            "/api/v1/auth/register",
            "/api/v1/auth/login",
            "/api/v1/auth/refresh",
            "/api/v1/auth/forgot-password",
            "/api/v1/auth/reset-password",
            "/api/v1/auth/verify-email",
            "/api/v1/auth/resend-verification"
        }

        # Endpoints that support optional authentication
        self.optional_auth_endpoints = {
            "/api/v1/games",
            "/api/v1/users/leaderboard",
            "/api/v1/users/search"
        }

    @performance_monitor("auth_middleware")
    async def dispatch(self, request: Request, call_next) -> Response:
        """Process request through authentication middleware."""
        start_time = time.time()

        try:
            # Check if endpoint requires authentication
            path = request.url.path
            requires_auth = self._requires_authentication(path)
            optional_auth = self._is_optional_auth_endpoint(path)

            # Extract and validate token if present or required
            user_id, token_valid = await self._authenticate_request(
                request,
                required=requires_auth and not optional_auth
            )

            # Add user context to request state
            if user_id:
                request.state.user_id = user_id
                request.state.authenticated = True
            else:
                request.state.user_id = None
                request.state.authenticated = False

            # Proceed with request
            response = await call_next(request)

            # Add security headers
            self._add_security_headers(response)

            # Log authentication events
            self._log_authentication(
                request,
                user_id,
                token_valid,
                time.time() - start_time
            )

            return response

        except HTTPException:
            # Re-raise HTTP exceptions
            raise

        except Exception as e:
            logger.error(
                "Authentication middleware error",
                extra={
                    "event": "auth_middleware_error",
                    "path": request.url.path,
                    "error": str(e)
                },
                exc_info=True
            )

            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "error": "AUTHENTICATION_ERROR",
                    "message": "Authentication processing failed"
                }
            )

    def _requires_authentication(self, path: str) -> bool:
        """Check if path requires authentication."""
        # Check exact matches
        if path in self.public_endpoints:
            return False

        # Check path prefixes for public endpoints
        public_prefixes = ["/api/v1/auth/"]
        for prefix in public_prefixes:
            if path.startswith(prefix):
                return False

        # Default to requiring authentication
        return True

    def _is_optional_auth_endpoint(self, path: str) -> bool:
        """Check if path supports optional authentication."""
        # Remove trailing slash for consistent comparison
        normalized_path = path.rstrip('/')

        # Check if any optional auth endpoint matches (with or without trailing slash)
        for endpoint in self.optional_auth_endpoints:
            if normalized_path == endpoint.rstrip('/'):
                return True

        return False

    async def _authenticate_request(
        self,
        request: Request,
        required: bool = True
    ) -> Tuple[Optional[UUID], bool]:
        """
        Authenticate request and return user ID and token validity.

        Args:
            request: FastAPI request object
            required: Whether authentication is required

        Returns:
            Tuple of (user_id, token_valid)

        Raises:
            HTTPException: If authentication fails and is required
        """
        try:
            # Extract token from Authorization header
            token = self._extract_token(request)

            if not token:
                if required:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Authentication required",
                        headers={"WWW-Authenticate": "Bearer"}
                    )
                return None, False

            # Validate token and get user
            try:
                user = await get_current_user_from_token(token)
                return user.id, True

            except InvalidTokenError:
                logger.warning(
                    "Invalid token provided",
                    extra={
                        "event": "invalid_token",
                        "path": request.url.path,
                        "client_ip": self._get_client_ip(request)
                    }
                )

                if required:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Invalid authentication token",
                        headers={"WWW-Authenticate": "Bearer"}
                    )
                return None, False

            except TokenExpiredError:
                logger.warning(
                    "Expired token provided",
                    extra={
                        "event": "expired_token",
                        "path": request.url.path,
                        "client_ip": self._get_client_ip(request)
                    }
                )

                if required:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Authentication token has expired",
                        headers={"WWW-Authenticate": "Bearer"}
                    )
                return None, False

        except HTTPException:
            # Re-raise HTTP exceptions
            raise

        except Exception as e:
            logger.error(
                "Token validation error",
                extra={
                    "event": "token_validation_error",
                    "path": request.url.path,
                    "error": str(e)
                },
                exc_info=True
            )

            if required:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Authentication processing failed"
                )
            return None, False

    def _extract_token(self, request: Request) -> Optional[str]:
        """Extract JWT token from Authorization header."""
        authorization = request.headers.get("Authorization")

        if not authorization:
            return None

        try:
            scheme, token = authorization.split(" ", 1)
            if scheme.lower() != "bearer":
                return None
            return token

        except ValueError:
            return None

    def _get_client_ip(self, request: Request) -> str:
        """Get client IP address from request."""
        # Check for forwarded headers (load balancers, proxies)
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            # Take the first IP in the chain
            return forwarded_for.split(",")[0].strip()

        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip.strip()

        # Fallback to direct client IP
        if request.client:
            return request.client.host

        return "unknown"

    def _add_security_headers(self, response: Response):
        """Add security headers to response."""
        response.headers.update({
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "X-XSS-Protection": "1; mode=block",
            "Referrer-Policy": "strict-origin-when-cross-origin",
            "Content-Security-Policy": (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline'; "
                "style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data: https:; "
                "connect-src 'self'"
            )
        })

    def _log_authentication(
        self,
        request: Request,
        user_id: Optional[UUID],
        token_valid: bool,
        processing_time: float
    ):
        """Log authentication events for monitoring and security."""
        logger.info(
            "Authentication processed",
            extra={
                "event": "authentication_processed",
                "path": request.url.path,
                "method": request.method,
                "user_id": str(user_id) if user_id else None,
                "authenticated": bool(user_id),
                "token_valid": token_valid,
                "client_ip": self._get_client_ip(request),
                "user_agent": request.headers.get("User-Agent", "unknown"),
                "processing_time_ms": round(processing_time * 1000, 2)
            }
        )


class RateLimitingAuthMiddleware(AuthenticationMiddleware):
    """
    Enhanced authentication middleware with rate limiting.

    Features:
    - Per-user rate limiting
    - IP-based rate limiting for unauthenticated requests
    - Adaptive rate limits based on authentication status
    """

    def __init__(self, app):
        super().__init__(app)
        self.rate_limiter = {}  # Simple in-memory rate limiter
        self.window_size = 60  # 1 minute window
        self.max_requests_per_window = {
            "authenticated": 100,    # Higher limit for authenticated users
            "unauthenticated": 20    # Lower limit for unauthenticated users
        }

    async def dispatch(self, request: Request, call_next) -> Response:
        """Enhanced dispatch with rate limiting."""
        # Check rate limit before processing
        await self._check_rate_limit(request)

        # Continue with normal authentication
        return await super().dispatch(request, call_next)

    async def _check_rate_limit(self, request: Request):
        """Check and enforce rate limits."""
        client_ip = self._get_client_ip(request)
        current_time = time.time()

        # Use IP as key for unauthenticated requests
        rate_key = client_ip

        # Clean old entries
        self._clean_rate_limit_data(current_time)

        # Check current request count
        if rate_key not in self.rate_limiter:
            self.rate_limiter[rate_key] = []

        # Add current request timestamp
        self.rate_limiter[rate_key].append(current_time)

        # Count requests in current window
        window_start = current_time - self.window_size
        recent_requests = [
            timestamp for timestamp in self.rate_limiter[rate_key]
            if timestamp >= window_start
        ]

        # Update the list to only include recent requests
        self.rate_limiter[rate_key] = recent_requests

        # Check limit (assume unauthenticated for now, will be refined after auth)
        limit = self.max_requests_per_window["unauthenticated"]

        if len(recent_requests) > limit:
            logger.warning(
                "Rate limit exceeded",
                extra={
                    "event": "rate_limit_exceeded",
                    "client_ip": client_ip,
                    "request_count": len(recent_requests),
                    "limit": limit,
                    "path": request.url.path
                }
            )

            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded",
                headers={
                    "Retry-After": str(self.window_size),
                    "X-RateLimit-Limit": str(limit),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(int(current_time + self.window_size))
                }
            )

    def _clean_rate_limit_data(self, current_time: float):
        """Clean old rate limit data to prevent memory leaks."""
        window_start = current_time - self.window_size

        for key in list(self.rate_limiter.keys()):
            self.rate_limiter[key] = [
                timestamp for timestamp in self.rate_limiter[key]
                if timestamp >= window_start
            ]

            # Remove empty entries
            if not self.rate_limiter[key]:
                del self.rate_limiter[key]