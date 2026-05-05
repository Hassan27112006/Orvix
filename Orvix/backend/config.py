"""
Centralized configuration management with validation.
All environment variables are loaded and validated here.
"""
import os
import secrets
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from pydantic import field_validator
from pydantic_core.core_schema import ValidationInfo


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    
    # Database Configuration (Docker Synchronization)
    POSTGRES_USER: Optional[str] = Field(default="postgres")
    POSTGRES_PASSWORD: Optional[str] = Field(default=None)
    POSTGRES_PASSWORD_ENCODED: Optional[str] = Field(default=None)
    POSTGRES_DB: Optional[str] = Field(default="pathfinder")
    REDIS_URL: Optional[str] = Field(default=None, description="Redis connection url")

    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres:password@pathfinder_db:5432/pathfinder",
        description="PostgreSQL database URL"
    )
    
    # JWT Authentication - Generate a secure default for development
    JWT_SECRET_KEY: str = Field(
        default_factory=lambda: secrets.token_urlsafe(64),
        description="Secret key for JWT tokens (min 32 chars)"
    )
    JWT_ALGORITHM: str = Field(default="HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=60)  # 1 hour — use refresh tokens for long sessions
    ALLOWED_HOSTS: str = Field(default="localhost,127.0.0.1,pathfinder_db", description="Comma-separated allowed hosts for TrustedHostMiddleware")
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=30)
    
    # API Keys
    GEMINI_API_KEY: Optional[str] = Field(default=None, description="Google Gemini API key")
    OPENAI_API_KEY: Optional[str] = Field(default=None, description="OpenAI API key for AI features")
    STRIPE_SECRET_KEY: Optional[str] = Field(default=None, description="Stripe secret key")
    STRIPE_WEBHOOK_SECRET: Optional[str] = Field(default=None, description="Stripe webhook secret")
    CLOUDINARY_CLOUD_NAME: Optional[str] = Field(default=None, description="Cloudinary cloud name")
    CLOUDINARY_API_KEY: Optional[str] = Field(default=None, description="Cloudinary API key")
    CLOUDINARY_API_SECRET: Optional[str] = Field(default=None, description="Cloudinary API secret")
    RESEND_API_KEY: Optional[str] = Field(default=None, description="Resend API key for emails")

    # CORS
    CORS_ORIGINS: str = Field(
        default="*",
        description="Comma-separated list of allowed origins or *"
    )
    
    # Application
    APP_NAME: str = Field(default="Orvix")
    APP_VERSION: str = Field(default="1.0.0")
    DEBUG: bool = Field(default=False)
    ENVIRONMENT: str = Field(default="development")  # development, staging, production
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = Field(default=60)
    AI_RATE_LIMIT_PER_HOUR: int = Field(default=10)
    
    # Email
    FROM_EMAIL: str = Field(default="noreply@orvix.ai")
    FRONTEND_URL: str = Field(default="http://localhost:3000")
    
    @field_validator("JWT_SECRET_KEY")
    @classmethod
    def validate_jwt_secret(cls, v: str, info: ValidationInfo):
        """Block insecure JWT secrets in production-like environments."""
        insecure_defaults = [
            "your-super-secret-key-change-in-prod",
            "replace_this_with_a_highly_secure_random_string",
            "changeme",
            "secret"
        ]
        env = (info.data.get("ENVIRONMENT") or "development").lower() if info.data else "development"
        if env in {"production", "prod"} and v.lower() in insecure_defaults:
            raise ValueError(
                "JWT_SECRET_KEY must be changed from default value! "
                "Generate a secure key using: openssl rand -hex 32"
            )
        return v
    
    def get_cors_origins(self) -> list[str]:
        """Get CORS origins as a list"""
        if self.CORS_ORIGINS == "*":
            return ["*"]
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]


# Global settings instance
settings = Settings()
