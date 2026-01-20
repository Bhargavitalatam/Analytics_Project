import time
from redis import Redis

class RateLimiter:
    def __init__(self, redis_client: Redis, threshold: int, window_seconds: int):
        self.redis = redis_client
        self.threshold = threshold
        self.window = window_seconds

    async def allow_request(self, client_key: str) -> bool:
        # Create a unique key for the current window [cite: 216]
        current_window = int(time.time() // self.window)
        key = f"ratelimit:{client_key}:{current_window}"
        
        count = self.redis.incr(key)
        if count == 1:
            self.redis.expire(key, self.window)
        
        return count <= self.threshold

    async def get_retry_after(self, client_key: str) -> int:
        current_window = int(time.time() // self.window)
        key = f"ratelimit:{client_key}:{current_window}"
        ttl = self.redis.ttl(key)
        return max(0, ttl) if ttl > 0 else self.window
