"""
Rate Limiting Middleware

Advanced rate limiting with multiple strategies and storage backends.
"""

import logging
import time
from typing import Dict, Optional, Tuple
from enum import Enum

from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

logger = logging.getLogger(__name__)


class RateLimitStrategy(Enum):
    """Rate limiting strategies."""
    FIXED_WINDOW = "fixed_window"
    SLIDING_WINDOW = "sliding_window"
    TOKEN_BUCKET = "token_bucket"


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Advanced rate limiting middleware.

    Features:
    - Multiple rate limiting strategies
    - Per-endpoint rate limits
    - User-specific rate limits
    - IP-based rate limits
    - Graceful degradation
    - Rate limit headers
    """

    def __init__(
        self,
        app,
        default_rate_limit: int = 100,
        window_seconds: int = 60,
        strategy: RateLimitStrategy = RateLimitStrategy.SLIDING_WINDOW
    ):
        super().__init__(app)
        self.default_rate_limit = default_rate_limit
        self.window_seconds = window_seconds
        self.strategy = strategy

        # In-memory storage (use Redis in production)
        self.storage: Dict[str, Dict] = {}

        # Endpoint-specific rate limits
        self.endpoint_limits = {
            # Authentication endpoints
            "/api/v1/auth/register": {"limit": 5, "window": 300},  # 5 per 5 minutes
            "/api/v1/auth/login": {"limit": 10, "window": 300},    # 10 per 5 minutes
            "/api/v1/auth/refresh": {"limit": 20, "window": 300},  # 20 per 5 minutes

            # Game creation (expensive operations)
            "/api/v1/games": {"limit": 10, "window": 60},          # 10 games per minute

            # Move execution (frequent operations)
            "/api/v1/games/*/moves": {"limit": 30, "window": 60},  # 30 moves per minute

            # Search endpoints
            "/api/v1/users/search": {"limit": 20, "window": 60},   # 20 searches per minute
        }

    async def dispatch(self, request: Request, call_next) -> Response:
        """Process request through rate limiting."""
        try:
            # Skip rate limiting for certain endpoints
            if self._should_skip_rate_limiting(request):
                return await call_next(request)

            # Check rate limit
            await self._check_rate_limit(request)

            # Process request
            response = await call_next(request)

            # Add rate limit headers
            self._add_rate_limit_headers(request, response)

            return response

        except HTTPException:
            # Re-raise rate limit exceptions
            raise

        except Exception as e:
            logger.error(
                "Rate limiting error",
                extra={
                    "event": "rate_limit_error",
                    "path": request.url.path,
                    "error": str(e)
                },
                exc_info=True
            )
            # Continue without rate limiting on error
            return await call_next(request)

    def _should_skip_rate_limiting(self, request: Request) -> bool:
        """Check if rate limiting should be skipped for this request."""
        skip_paths = {
            "/health",
            "/ready",
            "/",
            "/api",
            "/api/docs",
            "/api/redoc",
            "/api/openapi.json"
        }
        return request.url.path in skip_paths

    async def _check_rate_limit(self, request: Request):
        """Check and enforce rate limits."""
        # Get rate limit key and limits
        rate_key = self._get_rate_limit_key(request)
        limit, window = self._get_rate_limits(request)

        current_time = time.time()

        # Clean old data
        self._cleanup_old_data(current_time)

        # Check rate limit based on strategy
        if self.strategy == RateLimitStrategy.SLIDING_WINDOW:
            await self._check_sliding_window_limit(rate_key, limit, window, current_time)
        elif self.strategy == RateLimitStrategy.FIXED_WINDOW:
            await self._check_fixed_window_limit(rate_key, limit, window, current_time)
        elif self.strategy == RateLimitStrategy.TOKEN_BUCKET:
            await self._check_token_bucket_limit(rate_key, limit, window, current_time)

    def _get_rate_limit_key(self, request: Request) -> str:
        """Generate rate limit key for the request."""
        # Use user ID if authenticated
        user_id = getattr(request.state, "user_id", None)
        if user_id:
            return f"user:{user_id}:{request.url.path}"

        # Fallback to IP address
        client_ip = self._get_client_ip(request)
        return f"ip:{client_ip}:{request.url.path}"

    def _get_rate_limits(self, request: Request) -> Tuple[int, int]:
        """Get rate limit and window for the request."""
        path = request.url.path

        # Check for exact path matches
        if path in self.endpoint_limits:
            config = self.endpoint_limits[path]
            return config["limit"], config["window"]

        # Check for wildcard matches
        for endpoint_pattern, config in self.endpoint_limits.items():
            if "*" in endpoint_pattern:
                pattern_prefix = endpoint_pattern.split("*")[0]
                if path.startswith(pattern_prefix):
                    return config["limit"], config["window"]

        # Use default limits
        return self.default_rate_limit, self.window_seconds

    async def _check_sliding_window_limit(
        self,
        rate_key: str,
        limit: int,
        window: int,
        current_time: float
    ):
        """Check sliding window rate limit."""
        if rate_key not in self.storage:
            self.storage[rate_key] = {"requests": [], "limit": limit, "window": window}

        storage_entry = self.storage[rate_key]

        # Remove requests outside the window
        window_start = current_time - window
        storage_entry["requests"] = [
            timestamp for timestamp in storage_entry["requests"]
            if timestamp >= window_start
        ]

        # Check if limit exceeded
        if len(storage_entry["requests"]) >= limit:
            await self._raise_rate_limit_error(rate_key, limit, window, current_time)

        # Add current request
        storage_entry["requests"].append(current_time)

    async def _check_fixed_window_limit(
        self,
        rate_key: str,
        limit: int,
        window: int,
        current_time: float
    ):
        """Check fixed window rate limit."""
        # Calculate current window
        current_window = int(current_time // window) * window

        window_key = f"{rate_key}:{current_window}"

        if window_key not in self.storage:
            self.storage[window_key] = {"count": 0, "window_start": current_window}

        storage_entry = self.storage[window_key]

        # Check if limit exceeded
        if storage_entry["count"] >= limit:
            await self._raise_rate_limit_error(rate_key, limit, window, current_time)

        # Increment counter
        storage_entry["count"] += 1

    async def _check_token_bucket_limit(
        self,
        rate_key: str,
        limit: int,
        window: int,
        current_time: float
    ):
        """Check token bucket rate limit."""
        if rate_key not in self.storage:
            self.storage[rate_key] = {
                "tokens": limit,
                "last_refill": current_time,
                "refill_rate": limit / window  # tokens per second
            }

        storage_entry = self.storage[rate_key]

        # Refill tokens based on elapsed time
        elapsed = current_time - storage_entry["last_refill"]
        tokens_to_add = elapsed * storage_entry["refill_rate"]
        storage_entry["tokens"] = min(limit, storage_entry["tokens"] + tokens_to_add)
        storage_entry["last_refill"] = current_time

        # Check if tokens available
        if storage_entry["tokens"] < 1:
            await self._raise_rate_limit_error(rate_key, limit, window, current_time)

        # Consume token
        storage_entry["tokens"] -= 1

    async def _raise_rate_limit_error(
        self,
        rate_key: str,
        limit: int,
        window: int,
        current_time: float
    ):
        """Raise rate limit exceeded error."""
        logger.warning(
            "Rate limit exceeded",
            extra={
                "event": "rate_limit_exceeded",
                "rate_key": rate_key,
                "limit": limit,
                "window": window,
                "strategy": self.strategy.value
            }
        )

        # Calculate retry after
        retry_after = window

        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded",
            headers={
                "Retry-After": str(retry_after),
                "X-RateLimit-Limit": str(limit),
                "X-RateLimit-Remaining": "0",
                "X-RateLimit-Reset": str(int(current_time + retry_after)),
                "X-RateLimit-Strategy": self.strategy.value
            }
        )

    def _add_rate_limit_headers(self, request: Request, response: Response):
        """Add rate limit headers to response."""
        try:
            rate_key = self._get_rate_limit_key(request)
            limit, window = self._get_rate_limits(request)

            if rate_key in self.storage:
                storage_entry = self.storage[rate_key]

                if self.strategy == RateLimitStrategy.SLIDING_WINDOW:
                    remaining = max(0, limit - len(storage_entry.get("requests", [])))
                elif self.strategy == RateLimitStrategy.FIXED_WINDOW:
                    remaining = max(0, limit - storage_entry.get("count", 0))
                elif self.strategy == RateLimitStrategy.TOKEN_BUCKET:
                    remaining = int(storage_entry.get("tokens", 0))
                else:
                    remaining = limit

                response.headers.update({
                    "X-RateLimit-Limit": str(limit),
                    "X-RateLimit-Remaining": str(remaining),
                    "X-RateLimit-Window": str(window),
                    "X-RateLimit-Strategy": self.strategy.value
                })

        except Exception as e:
            logger.debug(f"Failed to add rate limit headers: {e}")

    def _get_client_ip(self, request: Request) -> str:
        """Get client IP address."""
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()

        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip.strip()

        return request.client.host if request.client else "unknown"

    def _cleanup_old_data(self, current_time: float):
        """Clean up old rate limit data to prevent memory leaks."""
        # Only cleanup periodically to avoid performance impact
        if not hasattr(self, "_last_cleanup"):
            self._last_cleanup = current_time
        elif current_time - self._last_cleanup < 60:  # Cleanup every minute
            return

        self._last_cleanup = current_time

        # Clean sliding window data
        if self.strategy == RateLimitStrategy.SLIDING_WINDOW:
            for key in list(self.storage.keys()):
                if "requests" in self.storage[key]:
                    window = self.storage[key].get("window", self.window_seconds)
                    window_start = current_time - window
                    self.storage[key]["requests"] = [
                        timestamp for timestamp in self.storage[key]["requests"]
                        if timestamp >= window_start
                    ]

                    # Remove empty entries
                    if not self.storage[key]["requests"]:
                        del self.storage[key]

        # Clean fixed window data
        elif self.strategy == RateLimitStrategy.FIXED_WINDOW:
            cutoff_time = current_time - self.window_seconds * 2  # Keep 2 windows
            for key in list(self.storage.keys()):
                if "window_start" in self.storage[key]:
                    if self.storage[key]["window_start"] < cutoff_time:
                        del self.storage[key]