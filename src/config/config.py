import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    REDIS_HOST: str = os.getenv("REDIS_HOST", "redis")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", 6379))
    FAILURE_RATE: float = float(os.getenv("EXTERNAL_SERVICE_FAILURE_RATE", 0.2))
    
    # Rate Limit Settings
    RATE_LIMIT_THRESHOLD: int = 5
    RATE_LIMIT_WINDOW: int = 60
    
    # Circuit Breaker Settings
    CB_FAILURE_THRESHOLD: int = 3
    CB_RESET_TIMEOUT: int = 30

settings = Settings()
