from collections import deque
from threading import Lock
from time import monotonic

from fastapi import HTTPException


class RateLimiter:

    def __init__(self, limit: int, window: int):
        self.limit = limit
        self.window = window
        self.requests = deque()
        self.lock = Lock()

    def check(self):
        with self.lock:
            now = monotonic()

            while (
                self.requests
                and now - self.requests[0] >= self.window
            ):
                self.requests.popleft()

            if len(self.requests) >= self.limit:
                retry_after = max(
                    1,
                    int(
                        self.window
                        - (now - self.requests[0])
                    ) + 1
                )

                raise HTTPException(
                    status_code=429,
                    detail="Too many requests. Please try again later.",
                    headers={
                        "Retry-After": str(retry_after)
                    }
                )

            self.requests.append(now)


general_limiter = RateLimiter(
    limit=60,
    window=60
)

ai_minute_limiter = RateLimiter(
    limit=5,
    window=60
)

ai_daily_limiter = RateLimiter(
    limit=100,
    window=86400
)
ai_execution_lock = Lock()


def enforce_general_limit():
    general_limiter.check()
