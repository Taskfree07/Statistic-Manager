"""
Redis connection and caching utilities.
"""

import json
from typing import Any, Optional

import redis.asyncio as aioredis
from redis.asyncio import Redis

from app.core.config import settings

# Global redis client
_redis_client: Optional[Redis] = None


async def get_redis() -> Redis:
    """
    Get Redis client instance.
    
    Returns:
        Redis: Async Redis client
    """
    global _redis_client
    
    if _redis_client is None:
        _redis_client = await aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
            max_connections=10,
        )
    
    return _redis_client


async def close_redis() -> None:
    """Close Redis connection."""
    global _redis_client
    
    if _redis_client:
        await _redis_client.close()
        _redis_client = None


class Cache:
    """Redis cache utility class."""

    def __init__(self, redis_client: Redis):
        self.redis = redis_client

    async def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found
        """
        value = await self.redis.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None

    async def set(
        self, key: str, value: Any, ttl: Optional[int] = None
    ) -> None:
        """
        Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds (default: settings.redis_cache_ttl)
        """
        ttl = ttl or settings.redis_cache_ttl
        
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        
        await self.redis.setex(key, ttl, value)

    async def delete(self, key: str) -> None:
        """
        Delete value from cache.
        
        Args:
            key: Cache key
        """
        await self.redis.delete(key)

    async def delete_pattern(self, pattern: str) -> None:
        """
        Delete all keys matching pattern.
        
        Args:
            pattern: Key pattern (e.g., "analytics:*")
        """
        cursor = 0
        while True:
            cursor, keys = await self.redis.scan(cursor, match=pattern, count=100)
            if keys:
                await self.redis.delete(*keys)
            if cursor == 0:
                break

    async def exists(self, key: str) -> bool:
        """
        Check if key exists in cache.
        
        Args:
            key: Cache key
            
        Returns:
            True if key exists
        """
        return await self.redis.exists(key) > 0


async def get_cache() -> Cache:
    """
    Dependency to get cache instance.
    
    Returns:
        Cache: Cache utility instance
    """
    redis_client = await get_redis()
    return Cache(redis_client)
