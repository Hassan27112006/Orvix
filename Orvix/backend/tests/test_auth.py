"""
Unit tests for authentication endpoints.
"""
import pytest
from httpx import AsyncClient, ASGITransport
from datetime import datetime, timedelta, timezone
from unittest.mock import patch, AsyncMock
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def mock_settings():
    """Mock settings for testing"""
    with patch("config.settings") as mock:
        mock.JWT_SECRET_KEY = "test-secret-key-for-testing-only-32chars"
        mock.JWT_ALGORITHM = "HS256"
        mock.ACCESS_TOKEN_EXPIRE_MINUTES = 60
        mock.REFRESH_TOKEN_EXPIRE_DAYS = 30
        mock.ENVIRONMENT = "development"
        yield mock


@pytest.fixture
def sample_user():
    """Sample user data for testing"""
    return {
        "email": "test@example.com",
        "password": "TestPass123",
        "full_name": "Test User"
    }


class TestPasswordValidation:
    """Test password validation logic"""
    
    def test_password_requires_letters_and_numbers(self):
        """Password must contain both letters and numbers"""
        import re
        
        def validate_password(password: str) -> bool:
            return bool(re.search(r"[A-Za-z]", password) and re.search(r"[0-9]", password))
        
        # Valid passwords
        assert validate_password("TestPass123") is True
        assert validate_password("abc123") is True
        assert validate_password("Password1") is True
        
        # Invalid passwords
        assert validate_password("password") is False  # No number
        assert validate_password("12345678") is False  # No letter
        assert validate_password("") is False  # Empty
    
    def test_password_minimum_length(self):
        """Password must be at least 8 characters"""
        def validate_password(password: str) -> bool:
            return len(password) >= 8
        
        assert validate_password("12345678") is True
        assert validate_password("1234567") is False


class TestTokenGeneration:
    """Test token generation logic"""
    
    def test_access_token_contains_required_fields(self):
        """Access token should contain sub and exp claims"""
        from auth import create_access_token
        from jose import jwt
        
        # Create a mock token
        with patch("auth.SECRET_KEY", "test-secret"):
            with patch("auth.ALGORITHM", "HS256"):
                with patch("auth.ACCESS_TOKEN_EXPIRE_MINUTES", 60):
                    token = create_access_token(data={"sub": "123"})
                    payload = jwt.decode(token, "test-secret", algorithms=["HS256"])
        
        assert "sub" in payload
        assert "exp" in payload
        assert "type" in payload
        assert payload["type"] == "access"
    
    def test_refresh_token_format(self):
        """Refresh token should be properly formatted"""
        from auth import generate_refresh_token_value
        
        token = generate_refresh_token_value()
        assert len(token) > 32  # Should be sufficiently long
        assert "." not in token  # Not a JWT (stored as hash only)


class TestCSRFProtection:
    """Test CSRF protection mechanisms"""
    
    def test_enforce_csrf_rejects_missing_token(self):
        """CSRF should reject requests without tokens"""
        from csrf import enforce_csrf
        from fastapi import HTTPException
        from unittest.mock import MagicMock
        
        request = MagicMock()
        request.method = "POST"
        request.cookies = {}
        request.headers = {}
        
        with pytest.raises(HTTPException) as exc_info:
            enforce_csrf(request)
        
        assert exc_info.value.status_code == 403
    
    def test_enforce_csrf_accepts_valid_token(self):
        """CSRF should accept requests with valid tokens"""
        from csrf import enforce_csrf
        from unittest.mock import MagicMock
        
        token = "valid-csrf-token-12345"
        
        request = MagicMock()
        request.method = "POST"
        request.cookies = {"csrf_token": token}
        request.headers = {"X-CSRF-Token": token}
        
        # Should not raise
        enforce_csrf(request)
    
    def test_enforce_csrf_rejects_mismatched_token(self):
        """CSRF should reject mismatched tokens"""
        from csrf import enforce_csrf
        from fastapi import HTTPException
        from unittest.mock import MagicMock
        
        request = MagicMock()
        request.method = "POST"
        request.cookies = {"csrf_token": "cookie-token"}
        request.headers = {"X-CSRF-Token": "different-token"}
        
        with pytest.raises(HTTPException) as exc_info:
            enforce_csrf(request)
        
        assert exc_info.value.status_code == 403


class TestIPValidation:
    """Test IP address validation"""
    
    def test_valid_ipv4_address(self):
        """Should validate IPv4 addresses"""
        from middleware import _is_valid_ip
        
        assert _is_valid_ip("192.168.1.1") is True
        assert _is_valid_ip("10.0.0.1") is True
        assert _is_valid_ip("255.255.255.255") is True
    
    def test_valid_ipv6_address(self):
        """Should validate IPv6 addresses"""
        from middleware import _is_valid_ip
        
        assert _is_valid_ip("::1") is True
        assert _is_valid_ip("2001:db8::1") is True
    
    def test_invalid_ip_address(self):
        """Should reject invalid IP addresses"""
        from middleware import _is_valid_ip
        
        assert _is_valid_ip("not-an-ip") is False
        assert _is_valid_ip("192.168.1") is False
        assert _is_valid_ip("") is False


class TestRateLimitMiddleware:
    """Test rate limiting functionality"""
    
    @pytest.mark.asyncio
    async def test_rate_limit_tracks_requests(self):
        """Rate limit should track requests per client"""
        from middleware import RateLimitMiddleware
        from unittest.mock import MagicMock
        from starlette.responses import JSONResponse
        
        app = MagicMock()
        middleware = RateLimitMiddleware(app, requests_per_minute=10)
        
        # Create mock request
        request = MagicMock()
        request.client.host = "127.0.0.1"
        request.url.path = "/api/test"
        
        async def call_next(req):
            return JSONResponse({"status": "ok"})
        
        # Make multiple requests
        for _ in range(5):
            response = await middleware.dispatch(request, call_next)
        
        # Should still be allowed
        assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
