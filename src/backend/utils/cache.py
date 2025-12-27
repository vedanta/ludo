"""
Cache Utilities

Caching decorators and utilities for response optimization.
"""

import functools
import hashlib
import json
import logging
import time
from typing import Callable, Any, Optional

logger = logging.getLogger(__name__)

# Simple in-memory cache for development
_cache_store = {}


def cache_response(ttl: int = 300, key_generator: Optional[Callable] = None):
    """
    Decorator for caching API responses.

    Args:
        ttl: Time to live in seconds
        key_generator: Optional custom key generation function
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs) -> Any:
            # Generate cache key
            if key_generator:
                cache_key = key_generator(*args, **kwargs)
            else:
                # Create key from function name and arguments
                func_name = func.__name__
                args_str = str(args) + str(kwargs)
                cache_key = f"{func_name}:{hashlib.md5(args_str.encode()).hexdigest()}"

            # Check cache
            cached_entry = _cache_store.get(cache_key)
            current_time = time.time()

            if cached_entry and current_time - cached_entry["timestamp"] < ttl:
                logger.debug(f"Cache hit: {cache_key}")
                return cached_entry["data"]

            # Execute function and cache result
            result = await func(*args, **kwargs)

            _cache_store[cache_key] = {
                "data": result,
                "timestamp": current_time
            }

            logger.debug(f"Cache set: {cache_key}")
            return result

        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs) -> Any:
            # Generate cache key
            if key_generator:
                cache_key = key_generator(*args, **kwargs)
            else:
                func_name = func.__name__
                args_str = str(args) + str(kwargs)
                cache_key = f"{func_name}:{hashlib.md5(args_str.encode()).hexdigest()}"

            # Check cache
            cached_entry = _cache_store.get(cache_key)
            current_time = time.time()

            if cached_entry and current_time - cached_entry["timestamp"] < ttl:
                logger.debug(f"Cache hit: {cache_key}")
                return cached_entry["data"]

            # Execute function and cache result
            result = func(*args, **kwargs)

            _cache_store[cache_key] = {
                "data": result,
                "timestamp": current_time
            }

            logger.debug(f"Cache set: {cache_key}")
            return result

        # Return appropriate wrapper
        if hasattr(func, '__code__') and 'await' in func.__code__.co_names:
            return async_wrapper
        else:
            return sync_wrapper

    return decorator


def cache_clear(pattern: Optional[str] = None):
    """
    Clear cache entries.

    Args:
        pattern: Optional pattern to match keys
    """
    if pattern:
        keys_to_remove = [key for key in _cache_store.keys() if pattern in key]
        for key in keys_to_remove:
            del _cache_store[key]
        logger.info(f"Cleared {len(keys_to_remove)} cache entries matching: {pattern}")
    else:
        count = len(_cache_store)
        _cache_store.clear()
        logger.info(f"Cleared {count} cache entries")


def cache_stats():
    """Get cache statistics."""
    current_time = time.time()
    total_entries = len(_cache_store)
    expired_entries = 0

    for entry in _cache_store.values():
        # Check entries that would be expired with default TTL
        if current_time - entry["timestamp"] > 300:
            expired_entries += 1

    return {
        "total_entries": total_entries,
        "expired_entries": expired_entries,
        "memory_usage_estimate": len(str(_cache_store))
    }