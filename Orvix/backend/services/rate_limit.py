"""
Per-user + per-IP AI rate limiter.
Prevents OpenAI API abuse and cost overruns.
"""
import threading
from collections import defaultdict
from datetime import datetime, timedelta
from fastapi import HTTPException, status
import logging

logger = logging.getLogger(__name__)


class AIRateLimiter:
    """
    In-memory rate limiter for AI endpoints.
    Tracks both per-user and per-IP limits.

    - Per user: max_user_per_hour (default 10)
    - Per IP:   max_ip_per_hour   (default 20)
    """

    def __init__(self, max_user_per_hour: int = 10, max_ip_per_hour: int = 20):
        self.max_user_per_hour = max_user_per_hour
        self.max_ip_per_hour = max_ip_per_hour
        self._user_requests: dict[int, list[datetime]] = defaultdict(list)
        self._ip_requests: dict[str, list[datetime]] = defaultdict(list)
        self._lock = threading.Lock()

    def _clean_old(self, entries: list[datetime], window: timedelta) -> list[datetime]:
        cutoff = datetime.now() - window
        return [t for t in entries if t > cutoff]

    async def check_limit(self, user_id: int, client_ip: str) -> None:
        """
        Check both per-user and per-IP rate limits.
        Raises HTTPException(429) if either limit is exceeded.
        """
        now = datetime.now()
        window = timedelta(hours=1)

        with self._lock:
            # Clean and check user limit
            self._user_requests[user_id] = self._clean_old(
                self._user_requests[user_id], window
            )
            if len(self._user_requests[user_id]) >= self.max_user_per_hour:
                oldest = min(self._user_requests[user_id])
                retry_after = int((oldest + window - now).total_seconds())
                logger.warning(
                    "AI rate limit exceeded for user %d (IP: %s)", user_id, client_ip
                )
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail={
                        "error": "AI rate limit exceeded",
                        "message": f"Maximum {self.max_user_per_hour} AI requests per hour allowed",
                        "retry_after": max(1, retry_after),
                    },
                )

            # Clean and check IP limit
            self._ip_requests[client_ip] = self._clean_old(
                self._ip_requests[client_ip], window
            )
            if len(self._ip_requests[client_ip]) >= self.max_ip_per_hour:
                oldest = min(self._ip_requests[client_ip])
                retry_after = int((oldest + window - now).total_seconds())
                logger.warning(
                    "AI rate limit exceeded for IP %s (user: %d)", client_ip, user_id
                )
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail={
                        "error": "AI rate limit exceeded from this IP",
                        "message": f"Maximum {self.max_ip_per_hour} AI requests per hour per IP",
                        "retry_after": max(1, retry_after),
                    },
                )

            # Record this request
            self._user_requests[user_id].append(now)
            self._ip_requests[client_ip].append(now)

    def get_remaining(self, user_id: int) -> int:
        """Return remaining AI calls for this user in the current window."""
        with self._lock:
            self._user_requests[user_id] = self._clean_old(
                self._user_requests[user_id], timedelta(hours=1)
            )
            return max(0, self.max_user_per_hour - len(self._user_requests[user_id]))


# Global singleton
ai_rate_limiter = AIRateLimiter()


class AuthRateLimiter:
    """Strict per-IP limiter for authentication routes (login/register)."""
    def __init__(self, max_ip_per_minute: int = 30):
        self.max_ip_per_minute = max_ip_per_minute
        self._ip_requests: dict[str, list[datetime]] = defaultdict(list)
        self._lock = threading.Lock()

    def _clean_old(self, entries: list[datetime], window: timedelta) -> list[datetime]:
        cutoff = datetime.now() - window
        return [t for t in entries if t > cutoff]

    async def check_limit(self, client_ip: str) -> None:
        now = datetime.now()
        window = timedelta(minutes=1)
        with self._lock:
            self._ip_requests[client_ip] = self._clean_old(self._ip_requests[client_ip], window)
            if len(self._ip_requests[client_ip]) >= self.max_ip_per_minute:
                oldest = min(self._ip_requests[client_ip])
                retry_after = int((oldest + window - now).total_seconds())
                logger.warning("Auth brute-force limit reached for IP: %s", client_ip)
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail={
                        "error": "Rate limit exceeded",
                        "message": "Too many authentication attempts. Please try again later.",
                        "retry_after": max(1, retry_after)
                    }
                )
            self._ip_requests[client_ip].append(now)

auth_rate_limiter = AuthRateLimiter()
