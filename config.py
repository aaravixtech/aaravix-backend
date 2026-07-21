"""
Application Configuration
Loads settings from .env file with sensible defaults.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env from backend directory
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)


class Settings:
    """Application settings loaded from environment variables."""

    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", "sqlite:///./admin_dashboard.db"
    )
    SECRET_KEY: str = os.getenv(
        "SECRET_KEY", "dev-secret-key-change-in-production-78f3a1b2c4d5e6"
    )
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
    )
    CORS_ORIGINS: list = os.getenv(
        "CORS_ORIGINS", "http://localhost:8000,http://127.0.0.1:8000,http://127.0.0.1:5500,http://localhost:5500,http://localhost:5173,http://127.0.0.1:5173,null"
    ).split(",")

    # Admin seed credentials
    ADMIN_USERNAME: str = os.getenv("ADMIN_USERNAME", "Admin@1")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "Admin2026@1")


settings = Settings()
