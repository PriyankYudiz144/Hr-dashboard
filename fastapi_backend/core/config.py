"""Application configuration settings."""
from pydantic_settings import BaseSettings
from pydantic import ConfigDict


class Settings(BaseSettings):
    """Application settings."""
    # Database - PostgreSQL configuration
    DATABASE_URL: str = ""
    POSTGRES_USER: str = "hr_dashboard"
    POSTGRES_PASSWORD: str = "secretkey144"
    POSTGRES_DB: str = "hr_system_db"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432

    # Database Pool Settings
    DB_POOL_SIZE: int = 20  # maintains 20 persistent connections
    DB_MAX_OVERFLOW: int = 10  # up to 10 connections can be created above the pool size
    DB_POOL_PRE_PING: bool = True  # verifies connections before using them
    DB_POOL_RECYCLE: int = 3600  # recycle connections after 1 hour of inactivity

    # Security
    SECRET_KEY: str = "secretkey144"  # used for JWT encoding
    ALGORITHM: str = "HS256"  # algorithm used for JWT encoding
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # token expires in 30 minutes
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # token expires in one week


    # Email Settings
    EMAIL_HOST: str = "smtp.gmail.com"
    EMAIL_PORT: int = 587
    EMAIL_USER: str = "yudiz.python@gmail.com"
    EMAIL_PASSWORD: str = "fudy ktux yfkc hdvr"
    EMAIL_FROM: str = "yudiz.python@gmail.com"

    # JWT Settings
    JWT_SECRET: str = "secretkey144"
    JWT_REFRESH_SECRET: str = "refresh_secretkey144"

    # Redis Settings
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379

    model_config = ConfigDict(
        env_file=".env",
        extra="ignore",
    )

    def model_post_init(self, __context: dict) -> None:
        """Populate DATABASE_URL when only POSTGRES_* values are provided."""
        if not self.DATABASE_URL:
            self.DATABASE_URL = (
                "postgresql+psycopg2://"
                f"{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
                f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
            )


settings = Settings()
