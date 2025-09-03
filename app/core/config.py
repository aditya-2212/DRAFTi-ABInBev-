"""
Configuration settings for DRAFT Platform
"""

import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "DRAFT Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./draft.db")
    
    # API Keys
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    PINECONE_API_KEY: str = os.getenv("PINECONE_API_KEY", "")
    
    # Scraping Configuration
    SCRAPING_DELAY: int = 2  # seconds between requests
    MAX_RETRIES: int = 3
    USER_AGENT: str = "DRAFT-Platform/1.0 (AB InBev Research Tool)"
    
    # Target Cities (Northeast India)
    TARGET_CITIES: List[str] = [
        "guwahati", "shillong", "imphal", "aizawl", 
        "itanagar", "kohima", "agartala"
    ]
    
    # Target Platforms
    TARGET_PLATFORMS: List[str] = [
        "zomato", "swiggy", "google_maps", "justdial", "facebook"
    ]
    
    # Brand Configuration
    TARGET_BRANDS: List[str] = ["corona", "hoegaarden"]
    
    # Pricing Thresholds
    CORONA_PRICE_RANGE: tuple = (250, 300)  # INR
    HOEGAARDEN_PRICE_RANGE: tuple = (350, 400)  # INR
    ANOMALY_THRESHOLD: float = 0.3  # 30% deviation
    
    # Event Configuration
    EVENT_LOOKAHEAD_DAYS: int = 30
    MIN_EVENT_ATTENDANCE: int = 100
    
    # AI Configuration
    OPENAI_MODEL: str = "gpt-4"
    MAX_TOKENS: int = 2000
    TEMPERATURE: float = 0.7
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "draft.log"
    
    class Config:
        env_file = ".env"

# Create settings instance
settings = Settings()
