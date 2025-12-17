"""
Configuration management for the FastAPI backend.
Handles environment variables and app settings.
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings from environment variables."""
    
    # App
    APP_NAME: str = "Interview Insight AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Server
    BACKEND_URL: str = "http://localhost:8000"
    FRONTEND_URL: str = "http://localhost:3000"
    ALLOWED_ORIGINS: list = ["http://localhost:3000", "http://localhost:8000"]
    
    # Database
    DATABASE_URL: str = "sqlite:///./interview_insight.db"
    # For PostgreSQL: postgresql://user:password@localhost:5432/interview_insight_db
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # AI Models
    LLM_MODEL_NAME: str = "gpt2"  # Can be "gpt2", "distilbert-base", or custom
    STT_MODEL_NAME: str = "base"  # Whisper model: tiny, base, small, medium, large
    USE_OPENAI_API: bool = False  # Set True to use OpenAI API instead of local
    OPENAI_API_KEY: Optional[str] = None
    
    # Interview Settings
    DEFAULT_QUESTION_TIME_LIMIT: int = 120  # seconds
    MIN_QUESTION_TIME: int = 30
    MAX_QUESTION_TIME: int = 300
    
    # Expression Detection
    ENABLE_EXPRESSION_TRACKING: bool = True
    EXPRESSION_UPDATE_INTERVAL: int = 500  # milliseconds
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


settings = Settings()
