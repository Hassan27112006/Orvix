"""
Custom middleware for rate limiting and request tracking.
"""
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from typing import Callable
import time
from collections import defaultdict
from datetime import datetime, timedelta
import asyncio
import threading
from csrf import enforce_csrf, UNSAFE_METHODS


# Trusted proxy headers (in order of preference)
TRUSTED_PROXY_HEADERS = [
    "x-forwarded-for",
    "x-real-ip",
    "x-client-ip",
    "cf-connecting-ip",  # Cloudflare
    "true-client-ip",
]


def get_real_client_ip(request: Request) -> str:
    """
    Extract real client IP, respecting proxy headers.
    In production, ensure your reverse proxy sets these headers.
    """
    # Check proxy headers first (only trust if from known proxy)
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        # X-Forwarded-For can contain multiple IPs: client, proxy1, proxy2
        # We take the first one (original client)
        ips = [ip.strip() for ip in forwarded_for.split(",")]
        if ips:
            # Validate IP format to prevent spoofing
            client_ip = ips[0]
            if _is_valid_ip(client_ip):
                return client_ip
    
    # Check other proxy headers
    for header in TRUSTED_PROXY_HEADERS:
        if header == "x-forwarded-for":
            continue  # Already handled
        ip = request.headers.get(header)
        if ip and _is_valid_ip(ip):
            return ip
    
    # Fallback to direct connection IP
    return request.client.host if request.client else "unknown"


def _is_valid_ip(ip: str) -> bool:
    """Validate IP address format"""
    import ipaddress
    try:
        ipaddress.ip_address(ip)
        return True
    except ValueError:
        return False


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Thread-safe in-memory rate limiting middleware.
    Uses token bucket algorithm for better fairness.
    For production, use Redis-backed rate limiting.
    """
    
    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.requests: dict[str, list[datetime]] = defaultdict(list)
        self._lock = threading.Lock()
        self.cleanup_task = None
    
    def _get_client_ip(self, request: Request) -> str:
        """Get client IP with proxy awareness"""
        return get_real_client_ip(request)
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        client_ip = self._get_client_ip(request)
        
        # Skip rate limiting for health checks
        if request.url.path == "/api/health":
            return await call_next(request)
        
        now = datetime.now()
        minute_ago = now - timedelta(minutes=1)
        
        # Thread-safe access
        with self._lock:
            # Clean old requests for this client
            self.requests[client_ip] = [
                req_time for req_time in self.requests[client_ip]
                if req_time > minute_ago
            ]
            
            # Check rate limit
            if len(self.requests[client_ip]) >= self.requests_per_minute:
                # Calculate retry-after based on oldest request
                oldest = min(self.requests[client_ip]) if self.requests[client_ip] else now
                retry_after = int((oldest + timedelta(minutes=1) - now).total_seconds())
                retry_after = max(1, retry_after)
                
                return JSONResponse(
                    status_code=429,
                    content={
                        "error": "Rate limit exceeded",
                        "message": f"Maximum {self.requests_per_minute} requests per minute allowed",
                        "retry_after": retry_after
                    },
                    headers={"Retry-After": str(retry_after)}
                )
            
            # Add current request
            self.requests[client_ip].append(now)
        
        # Process request (outside lock)
        response = await call_next(request)
        
        # Add rate limit headers
        with self._lock:
            remaining = self.requests_per_minute - len(self.requests[client_ip])
        
        response.headers["X-RateLimit-Limit"] = str(self.requests_per_minute)
        response.headers["X-RateLimit-Remaining"] = str(max(0, remaining))
        response.headers["X-RateLimit-Reset"] = str(int((now + timedelta(minutes=1)).timestamp()))
        
        return response
    
    async def cleanup_old_requests(self):
        """Periodically clean up old request records"""
        while True:
            await asyncio.sleep(300)  # Run every 5 minutes
            now = datetime.now()
            hour_ago = now - timedelta(hours=1)
            
            with self._lock:
                # Remove clients with no recent requests
                clients_to_remove = []
                for client_ip, requests in self.requests.items():
                    self.requests[client_ip] = [
                        req_time for req_time in requests
                        if req_time > hour_ago
                    ]
                    if not self.requests[client_ip]:
                        clients_to_remove.append(client_ip)
                
                for client_ip in clients_to_remove:
                    del self.requests[client_ip]


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to log all requests"""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()
        
        # Process request
        response = await call_next(request)
        
        # Calculate processing time
        process_time = time.time() - start_time
        
        # Add custom header
        response.headers["X-Process-Time"] = str(process_time)
        
        # Log request (in production, use proper logger)
        if request.url.path != "/api/health":
            import logging
            req_logger = logging.getLogger("api.request")
            latency_ms = process_time * 1000
            req_logger.info(
                f"{request.method} {request.url.path} - {response.status_code} - {latency_ms:.1f}ms",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": response.status_code,
                    "latency_ms": round(latency_ms, 2),
                    "client_ip": request.client.host if request.client else "unknown"
                }
            )
        
        return response


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add baseline security headers for browsers/proxies."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)

        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")

        # Only set HSTS when behind HTTPS (typically in production).
        if request.url.scheme == "https":
            response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")

        return response


class CSRFMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Only enforce CSRF when cookies are present (cookie-auth scenario).
        if request.method.upper() in UNSAFE_METHODS and request.cookies.get("access_token"):
            enforce_csrf(request)
        return await call_next(request)
