from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from threading import Lock


@dataclass
class RateLimitDecision:
    allowed: bool
    remaining: int
    reset_at: datetime


class SlidingWindowRateLimiter:
    def __init__(self) -> None:
        self._hits: dict[str, deque[datetime]] = defaultdict(deque)
        self._lock = Lock()

    def check(self, key: str, *, limit: int, window_seconds: int = 60) -> RateLimitDecision:
        now = datetime.now(timezone.utc)
        window_start = now - timedelta(seconds=window_seconds)

        with self._lock:
            bucket = self._hits[key]
            while bucket and bucket[0] < window_start:
                bucket.popleft()

            if len(bucket) >= limit:
                reset_at = bucket[0] + timedelta(seconds=window_seconds)
                return RateLimitDecision(allowed=False, remaining=0, reset_at=reset_at)

            bucket.append(now)
            reset_at = bucket[0] + timedelta(seconds=window_seconds)
            remaining = max(limit - len(bucket), 0)
            return RateLimitDecision(allowed=True, remaining=remaining, reset_at=reset_at)


rate_limiter = SlidingWindowRateLimiter()
