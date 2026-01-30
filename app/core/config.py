from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str
    
    # Redis
    REDIS_URL: str
    
    # JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Application
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "Social Care Daily Check-in API"
    DEBUG: bool = False
    
    # Monitoring Rules
    MAX_CHECKIN_DELAY_HOURS: int = 6
    MAX_MISSED_DAYS: int = 2
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # Notification
    WEBHOOK_URL: Optional[str] = None
    EMAIL_GATEWAY_URL: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()