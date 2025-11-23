from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://pupsar:pupsar_password@localhost:5432/pupsar_db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"
    
    # Master API
    MASTER_HOST: str = "0.0.0.0"
    MASTER_PORT: int = 8000
    
    # Agent
    AGENT_NAME: Optional[str] = None
    AGENT_HEARTBEAT_INTERVAL: int = 30  # seconds
    
    # Git
    GIT_REPOS_PATH: str = "./repos"
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

