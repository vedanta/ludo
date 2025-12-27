"""
Rate Limiting Utilities

Rate limiting decorators for API endpoint protection.
"""

import functools
import time
from typing import Callable, Any, Dict
from collections import defaultdict

from fastapi import HTTPException, status

# Simple in-memory rate limiter for development
_rate_limit_store: Dict[str, list] = defaultdict(list)


def rate_limit(requests: int = 60, window: int = 60, key_func: Callable = None):
    """
    Rate limiting decorator.

    Args:
        requests: Number of requests allowed
        window: Time window in seconds
        key_func: Optional function to generate rate limit key
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs) -> Any:
            # Get rate limit key (simplified for development)
            if key_func:
                rate_key = key_func(*args, **kwargs)
            else:
                rate_key = f"{func.__name__}:default"

            current_time = time.time()

            # Clean old requests
            _rate_limit_store[rate_key] = [
                timestamp for timestamp in _rate_limit_store[rate_key]
                if current_time - timestamp < window
            ]

            # Check rate limit
            if len(_rate_limit_store[rate_key]) >= requests:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Rate limit exceeded",
                    headers={
                        "Retry-After": str(window),
                        "X-RateLimit-Limit": str(requests),
                        "X-RateLimit-Remaining": "0",
                        "X-RateLimit-Reset": str(int(current_time + window))
                    }
                )

            # Add current request
            _rate_limit_store[rate_key].append(current_time)

            # Execute function
            return await func(*args, **kwargs)

        return async_wrapper

    return decorator