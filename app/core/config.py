"""Configuration settings for the News Automation API."""

from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings."""
    
    # API Configuration
    api_v1_str: str = "/api/v1"
    project_name: str = "News Automation API"
    version: str = "1.0.0"
    debug: bool = False
    
    # Database
    database_url: str = "postgresql://postgresql:123456x@X@localhost:5432/news_automation"
    database_url_async: str = "postgresql+asyncpg://postgresql:123456x@X@localhost:5432/news_automation"
    
    # Security
    secret_key: str = "your-secret-key-change-this-in-production"
    access_token_expire_minutes: int = 30
    
    # External APIs
    figma_api_token: Optional[str] = None
    google_drive_credentials_path: str = "./credentials/google-drive.json"
    huggingface_api_token: Optional[str] = None
    
    # RSS Configuration
    rss_update_interval: int = 1800  # 30 minutes
    max_articles_per_source: int = 5
    max_total_articles: int = 20
    
    # AI Configuration
    summarization_model: str = "facebook/bart-large-cnn"
    translation_model: str = "facebook/mbart-large-50-many-to-many-mmt"
    
    # Image Processing
    tiktok_width: int = 1080
    tiktok_height: int = 1920
    image_quality: int = 95
    blur_radius: int = 6
    
    # Storage
    upload_dir: str = "./uploads"
    output_dir: str = "./outputs"
    temp_dir: str = "./temp"
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "json"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
