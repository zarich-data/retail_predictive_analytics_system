import os
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://postgres:postgres@localhost:5432/retailpredict"
    
    # Security
    api_secret_key: str = "change-this-in-production"
    
    # Environment
    environment: str = "development"
    log_level: str = "INFO"
    render_deploy: bool = False
    
    # Business
    currency: str = "GHS"
    default_service_level: float = 0.95  # 95% service level
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()