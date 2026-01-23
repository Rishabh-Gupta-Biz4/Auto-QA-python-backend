from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    NODE_ENV: str = "development"
    PORT: int = 8000
    API_URL: str = "http://localhost:8000"
    FRONTEND_URL: str = "http://localhost:3001"

    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "root"
    DB_NAME: str = "auto_qa_db"
    DB_CONNECTION_LIMIT: int = 10
    DB_ACQUIRE_TIMEOUT: int = 60000
    DB_TIMEOUT: int = 60000

    JWT_SECRET: str = "your-super-secret-jwt-key-change-this-in-production"
    JWT_SECRET_KEY: str = "your-super-secret-jwt-key-change-this-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRES_IN: str = "24h"
    JWT_REFRESH_EXPIRES_IN: str = "7d"
    JWT_ISSUER: str = "auto-qa-backend"
    JWT_AUDIENCE: str = "auto-qa-frontend"

    MAX_FILE_SIZE: int = 10485760
    UPLOAD_PATH: str = "./uploads"

    RATE_LIMIT_WINDOW_MS: int = 900000
    RATE_LIMIT_MAX_REQUESTS: int = 100

    LOG_LEVEL: str = "info"
    LOG_FORMAT: str = "combined"

    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None
    GOOGLE_CALLBACK_URL: str = "http://localhost:8000/api/v1/auth/google/callback"

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def database_url(self) -> str:
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def is_google_oauth_configured(self) -> bool:
        return bool(self.GOOGLE_CLIENT_ID and self.GOOGLE_CLIENT_SECRET)


@lru_cache()
def get_settings() -> Settings:
    return Settings()
