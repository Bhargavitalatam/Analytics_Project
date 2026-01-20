import time
import asyncio
from enum import Enum

class CircuitState(Enum):
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"

class CircuitBreaker:
    def __init__(self, failure_threshold: int, reset_timeout: int):
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time = None

    async def call(self, func, *args, **kwargs):
        if self.state == CircuitState.OPEN:
            # Check if timeout has passed to move to HALF_OPEN [cite: 47, 92]
            if time.time() - self.last_failure_time > self.reset_timeout:
                self.state = CircuitState.HALF_OPEN
            else:
                # Immediate fallback [cite: 46, 91]
                return {"status": "error", "message": "Circuit is OPEN (Fallback)", "source": "circuit_breaker"}

        try:
            result = await func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            if self.state == CircuitState.HALF_OPEN:
                 # If test request fails in half-open, go back to open [cite: 48, 93]
                 self.state = CircuitState.OPEN
            raise e

    def _on_success(self):
        self.failure_count = 0
        self.state = CircuitState.CLOSED # [cite: 48, 93]

    def _on_failure(self):
        self.failure_count += 1
        self.last_failure_time = time.time()
        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN # [cite: 45, 238]
