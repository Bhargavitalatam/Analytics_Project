import json
from redis import Redis

class CacheService:
    def __init__(self, redis_client: Redis, default_ttl: int = 300):
        self.redis = redis_client
        self.default_ttl = default_ttl

    async def get_cached_summary(self, cache_key: str):
        data = self.redis.get(f"cache:{cache_key}")
        if data:
            return json.loads(data)
        return None

    async def set_cached_summary(self, cache_key: str, data: dict, ttl: int = None):
        ttl = ttl or self.default_ttl
        self.redis.setex(
            f"cache:{cache_key}",
            ttl,
            json.dumps(data)
        )
