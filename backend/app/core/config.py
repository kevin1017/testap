import logging

from pydantic_settings import BaseSettings

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    DATABASE_URL: str = "sqlite:///./testplatform.db"
    ACCESS_TOKEN_EXPIRE_HOURS: int = 24
    ALGORITHM: str = "HS256"
    DEFAULT_ADMIN_USERNAME: str = "admin"
    DEFAULT_ADMIN_PASSWORD: str = "admin123"
    STORAGE_DIR: str = "./storage"

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()

# Warn if using default secrets in production
if settings.SECRET_KEY == "dev-secret-key-change-in-production":
    logger.warning(
        "SECURITY WARNING: Using default SECRET_KEY. "
        "Set SECRET_KEY environment variable for production deployments!"
    )
if settings.DEFAULT_ADMIN_PASSWORD == "admin123":
    logger.warning(
        "SECURITY WARNING: Using default admin password. "
        "Set DEFAULT_ADMIN_PASSWORD environment variable for production!"
    )
