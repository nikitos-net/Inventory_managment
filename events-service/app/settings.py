from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
import os


class Settings(BaseSettings):
    # Database
    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASS: str
    DB_NAME: str
    
    # CORS
    ALLOWED_ORIGINS: str

    # JWT
    JWT_SECRET: str 
    JWT_ALG: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 30

    # Email Service
    NOTIFICATION_SERVICE_URL: str
    NOTIFICATION_SERVICE_TIMEOUT: int = 30
    
    # Email event types
    EMAIL_EVENT_TYPES: List[str] = [
        "user_registered", 
        "order_created", 
        "password_reset", 
        "payment_received",
        "support_request_created",
        "support_request_responded"
    ]

    APP_DEBUG: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="",
        extra='ignore'
    )
    
    @property
    def cors_origins(self) -> List[str]:
        """Преобразует строку ALLOWED_ORIGINS в список"""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]


settings = Settings()