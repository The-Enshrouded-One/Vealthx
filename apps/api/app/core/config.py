"""
Application Configuration and Secret Management
Loads environment variables securely using pydantic-settings.
"""

import os
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "Ancestral Land Discovery & Mapping — Karnataka"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "super-secret-default-key-change-in-production")
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://postgres:postgres@localhost:5432/vealthx_db"
    )

    # Allowed Government Domains for SSRF Protection
    ALLOWED_GOVT_DOMAINS: List[str] = [
        "karnataka.gov.in",
        "landrecords.karnataka.gov.in",
        "kaveri.karnataka.gov.in",
        "nadakacheri.karnataka.gov.in",
        "ajsk.karnataka.gov.in",
        "rdservices.karnataka.gov.in"
    ]

    # File Upload Restrictions
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_FILE_EXTENSIONS: List[str] = [".html", ".htm", ".json", ".pdf", ".txt"]


settings = Settings()
