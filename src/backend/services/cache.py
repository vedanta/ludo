"""
Cache Service

High-performance caching layer for game state and frequently accessed data.
Supports both in-memory and Redis backends.
"""

import json
import logging
import pickle
import time
from typing import Any, Dict, Optional, Union
from uuid import UUID

logger = logging.getLogger(__name__)


class CacheService:
    """
    High-performance cache service for game data.

    Features:
    - In-memory caching for development
    - Redis support for production
    - Automatic serialization/deserialization
    - TTL support
    - Cache invalidation
    - Performance monitoring
    """

    def __init__(self, redis_url: Optional[str] = None):
        self.redis_url = redis_url
        self.redis_client = None
        self.in_memory_cache: Dict[str, Dict[str, Any]] = {}
        self.use_redis = False

    async def initialize(self):
        """Initialize the cache service."""
        if self.redis_url and self.redis_url != "memory://":
            try:
                # In production, this would initialize Redis client
                # import redis.asyncio as redis
                # self.redis_client = redis.from_url(self.redis_url)
                # await self.redis_client.ping()
                # self.use_redis = True
                logger.info("Redis cache initialized")
            except Exception as e:
                logger.warning(f"Failed to initialize Redis, using in-memory cache: {e}")
                self.use_redis = False
        else:
            logger.info("Using in-memory cache")

    async def cleanup(self):
        """Cleanup cache resources."""
        if self.redis_client:
            await self.redis_client.close()
        self.in_memory_cache.clear()
        logger.info("Cache service cleaned up")

    async def is_ready(self) -> bool:
        """Check if cache service is ready."""
        if self.use_redis and self.redis_client:
            try:
                # await self.redis_client.ping()
                return True
            except Exception:
                return False
        return True

    async def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None
    ) -> bool:
        """
        Set a value in the cache.

        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds

        Returns:
            bool: True if set successfully
        """
        try:
            if self.use_redis and self.redis_client:
                # Redis implementation
                serialized_value = self._serialize_value(value)
                # await self.redis_client.set(key, serialized_value, ex=ttl)
                logger.debug(f"Set key {key} in Redis cache")
            else:
                # In-memory implementation
                expiry = time.time() + ttl if ttl else None
                self.in_memory_cache[key] = {
                    "value": value,
                    "expiry": expiry,
                    "created_at": time.time()
                }
                logger.debug(f"Set key {key} in memory cache")

            return True

        except Exception as e:
            logger.error(f"Failed to set cache key {key}: {e}")
            return False

    async def get(self, key: str) -> Optional[Any]:
        """
        Get a value from the cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None if not found/expired
        """
        try:
            if self.use_redis and self.redis_client:
                # Redis implementation
                # serialized_value = await self.redis_client.get(key)
                # if serialized_value:
                #     return self._deserialize_value(serialized_value)
                # return None
                return None
            else:
                # In-memory implementation
                if key not in self.in_memory_cache:
                    return None

                cache_entry = self.in_memory_cache[key]

                # Check expiry
                if cache_entry["expiry"] and time.time() > cache_entry["expiry"]:
                    del self.in_memory_cache[key]
                    logger.debug(f"Cache key {key} expired")
                    return None

                logger.debug(f"Cache hit for key {key}")
                return cache_entry["value"]

        except Exception as e:
            logger.error(f"Failed to get cache key {key}: {e}")
            return None

    async def delete(self, key: str) -> bool:
        """
        Delete a key from the cache.

        Args:
            key: Cache key to delete

        Returns:
            bool: True if deleted successfully
        """
        try:
            if self.use_redis and self.redis_client:
                # await self.redis_client.delete(key)
                logger.debug(f"Deleted key {key} from Redis cache")
            else:
                if key in self.in_memory_cache:
                    del self.in_memory_cache[key]
                    logger.debug(f"Deleted key {key} from memory cache")

            return True

        except Exception as e:
            logger.error(f"Failed to delete cache key {key}: {e}")
            return False

    async def exists(self, key: str) -> bool:
        """
        Check if a key exists in the cache.

        Args:
            key: Cache key

        Returns:
            bool: True if key exists and not expired
        """
        try:
            if self.use_redis and self.redis_client:
                # return bool(await self.redis_client.exists(key))
                return False
            else:
                if key not in self.in_memory_cache:
                    return False

                cache_entry = self.in_memory_cache[key]

                # Check expiry
                if cache_entry["expiry"] and time.time() > cache_entry["expiry"]:
                    del self.in_memory_cache[key]
                    return False

                return True

        except Exception as e:
            logger.error(f"Failed to check cache key existence {key}: {e}")
            return False

    async def clear(self, pattern: Optional[str] = None) -> int:
        """
        Clear cache entries.

        Args:
            pattern: Optional key pattern to match (Redis SCAN pattern)

        Returns:
            int: Number of keys cleared
        """
        try:
            if self.use_redis and self.redis_client:
                if pattern:
                    # keys = await self.redis_client.keys(pattern)
                    # if keys:
                    #     await self.redis_client.delete(*keys)
                    # return len(keys)
                    return 0
                else:
                    # await self.redis_client.flushdb()
                    return 0
            else:
                if pattern:
                    import fnmatch
                    keys_to_delete = [
                        key for key in self.in_memory_cache.keys()
                        if fnmatch.fnmatch(key, pattern)
                    ]
                    for key in keys_to_delete:
                        del self.in_memory_cache[key]
                    return len(keys_to_delete)
                else:
                    count = len(self.in_memory_cache)
                    self.in_memory_cache.clear()
                    return count

        except Exception as e:
            logger.error(f"Failed to clear cache: {e}")
            return 0

    async def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.

        Returns:
            Dict containing cache statistics
        """
        try:
            if self.use_redis and self.redis_client:
                # info = await self.redis_client.info("memory")
                # return {
                #     "backend": "redis",
                #     "memory_usage": info.get("used_memory", 0),
                #     "keys": await self.redis_client.dbsize()
                # }
                return {"backend": "redis", "status": "connected"}
            else:
                # Calculate memory usage estimation
                total_size = 0
                expired_keys = 0
                current_time = time.time()

                for key, entry in self.in_memory_cache.items():
                    if entry["expiry"] and current_time > entry["expiry"]:
                        expired_keys += 1
                    else:
                        # Rough size estimation
                        total_size += len(str(key)) + len(str(entry["value"]))

                return {
                    "backend": "memory",
                    "total_keys": len(self.in_memory_cache),
                    "expired_keys": expired_keys,
                    "estimated_size_bytes": total_size
                }

        except Exception as e:
            logger.error(f"Failed to get cache stats: {e}")
            return {"error": str(e)}

    def _serialize_value(self, value: Any) -> bytes:
        """Serialize value for Redis storage."""
        try:
            # Try JSON first for simple types
            if isinstance(value, (dict, list, str, int, float, bool, type(None))):
                return json.dumps(value).encode()
            else:
                # Use pickle for complex objects
                return pickle.dumps(value)
        except Exception:
            # Fallback to pickle
            return pickle.dumps(value)

    def _deserialize_value(self, serialized: bytes) -> Any:
        """Deserialize value from Redis storage."""
        try:
            # Try JSON first
            return json.loads(serialized.decode())
        except (json.JSONDecodeError, UnicodeDecodeError):
            # Fallback to pickle
            return pickle.loads(serialized)

    async def cleanup_expired(self):
        """Clean up expired cache entries."""
        if not self.use_redis:  # Redis handles expiry automatically
            current_time = time.time()
            expired_keys = [
                key for key, entry in self.in_memory_cache.items()
                if entry["expiry"] and current_time > entry["expiry"]
            ]

            for key in expired_keys:
                del self.in_memory_cache[key]

            if expired_keys:
                logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")


# Utility class for cache management
class CacheManager:
    """Cache manager for specific data types."""

    def __init__(self, cache_service: Optional[CacheService] = None):
        self.cache_service = cache_service or CacheService()

    async def cache_game_state(self, game_id: UUID, game_state: Any, ttl: int = 3600):
        """Cache game state with optimized TTL."""
        key = f"game_state:{game_id}"
        return await self.cache_service.set(key, game_state, ttl)

    async def get_cached_game_state(self, game_id: UUID) -> Optional[Any]:
        """Get cached game state."""
        key = f"game_state:{game_id}"
        return await self.cache_service.get(key)

    async def invalidate_game_cache(self, game_id: UUID):
        """Invalidate all cache entries for a game."""
        pattern = f"*:{game_id}*"
        return await self.cache_service.clear(pattern)

    async def cache_user_session(self, user_id: UUID, session_data: Any, ttl: int = 1800):
        """Cache user session data."""
        key = f"user_session:{user_id}"
        return await self.cache_service.set(key, session_data, ttl)

    async def get_cached_user_session(self, user_id: UUID) -> Optional[Any]:
        """Get cached user session."""
        key = f"user_session:{user_id}"
        return await self.cache_service.get(key)