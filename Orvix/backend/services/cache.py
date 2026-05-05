"""
Redis-backed TTL caching for AI responses.
Prevents redundant Mistral calls on page refreshes and duplicate goals.
"""
import json
import logging
import hashlib
import time
from typing import Optional
from redis import asyncio as aioredis
from config import settings

logger = logging.getLogger(__name__)

class AICache:
    def __init__(self):
        self._client = None
        self._memory_cache = {}

    def make_key(self, *args, **kwargs) -> str:
        """Create deterministic hash key from arguments."""
        key_items = [str(arg) for arg in args]
        key_items.extend([f"{k}={v}" for k, v in sorted(kwargs.items())])
        key_str = "_".join(key_items)
        return "ai_cache:" + hashlib.md5(key_str.encode("utf-8")).hexdigest()

    async def init(self):
        redis_url = getattr(settings, "REDIS_URL", None)
        if not redis_url:
            logger.warning("REDIS_URL not set. Redis caching disabled.")
            return

        try:
            self._client = aioredis.from_url(redis_url, decode_responses=True)
            await self._client.ping()
            logger.info("Connected to Redis successfully.")
        except Exception as e:
            logger.warning(f"Could not connect to Redis, caching disabled: {e}")
            self._client = None

    async def close(self):
        if self._client:
            await self._client.close()

    async def get(self, key: str) -> Optional[dict]:
        if not self._client:
            cached = self._memory_cache.get(key)
            if cached:
                if time.time() > cached["expires"]:
                    del self._memory_cache[key]
                    return None
                return cached["value"]
            return None
        try:
            val = await self._client.get(key)
            return json.loads(val) if val else None
        except Exception as e:
            logger.warning("Redis GET failed for %s: %s", key, e)
            return None

    async def set(self, key: str, value: dict, ttl_seconds: int = 3600) -> None:
        if not self._client:
            self._memory_cache[key] = {
                "value": value,
                "expires": time.time() + ttl_seconds
            }
            return
        try:
            await self._client.setex(key, ttl_seconds, json.dumps(value))
        except Exception as e:
            logger.warning("Redis SET failed for %s: %s", key, e)

    async def invalidate(self, key: str) -> None:
        """Delete a cached entry."""
        if not self._client:
            self._memory_cache.pop(key, None)
            return
        try:
            await self._client.delete(key)
        except Exception as e:
            logger.warning("Redis DELETE failed for %s: %s", key, e)

# Global singleton
ai_cache = AICache()
