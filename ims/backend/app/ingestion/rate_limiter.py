import time
import asyncio

from app.core.config import settings


class TokenBucketLimiter:
    def __init__(self, rate: int):
        # rate = tokens per second
        self.rate = rate
        self.tokens = float(rate)
        self.last_refill = time.monotonic()
        self._lock = asyncio.Lock()

    async def acquire(self) -> bool:
        async with self._lock:
            now = time.monotonic()
            elapsed = now - self.last_refill

            self.tokens = min(
                self.rate,
                self.tokens + elapsed * self.rate
            )

            self.last_refill = now

            if self.tokens >= 1:
                self.tokens -= 1
                return True   # allowed

            return False      # rate limited


rate_limiter = TokenBucketLimiter(
    rate=settings.RATE_LIMIT_RPS
)
