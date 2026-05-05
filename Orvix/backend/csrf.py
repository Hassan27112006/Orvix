import hashlib
import hmac
import os
from fastapi import HTTPException, Request


UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}

# Derive CSRF secret from JWT_SECRET_KEY for consistency across restarts.
# Falls back to a stable env-based value so tokens survive process restarts.
CSRF_SECRET_KEY = os.getenv(
    "JWT_SECRET_KEY",
    "swn-Zie_3qdqIXc6Mxw10Fs5FZndJgqbvXGD-nHfr9Dwb5aPYdTntbRH4gVA2BtpNzVD0ZsuZH2Vyj1fSwyozQ",
)


def enforce_csrf(request: Request):
    """
    Double-submit CSRF protection with constant-time comparison.

    - Backend sets a `csrf_token` cookie (non-HttpOnly).
    - Browser must send `X-CSRF-Token` header with the same value.
    - Uses constant-time comparison to prevent timing attacks.
    """
    if request.method.upper() not in UNSAFE_METHODS:
        return

    cookie_token = request.cookies.get("csrf_token")
    header_token = request.headers.get("X-CSRF-Token")

    if not cookie_token or not header_token:
        raise HTTPException(status_code=403, detail="CSRF validation failed")

    # Constant-time comparison to prevent timing attacks
    if not hmac.compare_digest(cookie_token, header_token):
        raise HTTPException(status_code=403, detail="CSRF validation failed")
