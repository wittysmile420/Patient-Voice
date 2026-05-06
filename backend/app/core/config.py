"""
Application Configuration.
Uses pydantic-settings for type-safe env-based configuration.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "Patient Voice API"
    API_V1_STR: str = "/api"
    SECRET_KEY: str = "patient-voice-capstone-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    DATABASE_URL: str = "sqlite:///./patient_voice.db"

    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    # Attachment settings
    MAX_ATTACHMENT_SIZE_MB: int = 10
    ALLOWED_ATTACHMENT_TYPES: str = ".pdf,.jpg,.jpeg,.png,.doc,.docx,.txt"

    # Data retention
    DATA_RETENTION_DAYS: int = 2555  # ~7 years

    class Config:
        env_file = ".env"


settings = Settings()
