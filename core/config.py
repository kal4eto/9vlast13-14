from pydantic_settings import BaseSettings
from functools import lru_cache
import warnings


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://user:password@localhost:5432/health_tracker"
    
    # JWT
    secret_key: str = "your-secret-key-here-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # API Keys
    usda_api_key: str = ""
    wger_api_key: str = ""
    firebase_api_key: str = ""
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    environment: str = "development"
    debug: bool = True
    
    class Config:
        env_file = ".env"
    
    def __init__(self, **data):
        super().__init__(**data)
        
        # Security warnings for production
        if self.environment == "production":
            if self.secret_key == "your-secret-key-here-change-in-production":
                warnings.warn(
                    "⚠️  SECURITY WARNING: SECRET_KEY not changed from default! "
                    "This is a critical security risk in production.",
                    UserWarning
                )
            if self.debug:
                warnings.warn(
                    "⚠️  SECURITY WARNING: Debug mode is enabled in production! "
                    "This exposes sensitive information.",
                    UserWarning
                )


@lru_cache()
def get_settings():
    return Settings()
