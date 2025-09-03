"""
Database configuration and models for DRAFT Platform
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from app.core.config import settings

# Create database engine
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create base class for models
Base = declarative_base()

# Database dependency
def get_db():
    """Database dependency for FastAPI"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Models
class Outlet(Base):
    """Outlet model"""
    __tablename__ = "outlets"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    city = Column(String(100), nullable=False)
    address = Column(Text)
    latitude = Column(Float)
    longitude = Column(Float)
    phone = Column(String(20))
    rating = Column(Float)
    license_status = Column(String(50))
    platform_data = Column(JSON)  # Store platform-specific data
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class PricingData(Base):
    """Pricing data model"""
    __tablename__ = "pricing_data"
    
    id = Column(Integer, primary_key=True, index=True)
    outlet_id = Column(Integer, nullable=False)
    brand = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)
    currency = Column(String(3), default="INR")
    source_platform = Column(String(50))
    scraped_at = Column(DateTime, default=datetime.utcnow)
    is_anomaly = Column(Boolean, default=False)
    anomaly_reason = Column(Text)

class Event(Base):
    """Event model"""
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    venue = Column(String(255))
    city = Column(String(100), nullable=False)
    event_date = Column(DateTime, nullable=False)
    category = Column(String(100))
    expected_attendance = Column(Integer)
    nearby_outlets = Column(JSON)  # List of nearby outlet IDs
    source_platform = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

class ScrapingLog(Base):
    """Scraping log model"""
    __tablename__ = "scraping_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    platform = Column(String(50), nullable=False)
    city = Column(String(100), nullable=False)
    status = Column(String(20), nullable=False)  # success, failed, partial
    records_scraped = Column(Integer, default=0)
    error_message = Column(Text)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)

class UserQuery(Base):
    """User query log model"""
    __tablename__ = "user_queries"
    
    id = Column(Integer, primary_key=True, index=True)
    query_text = Column(Text, nullable=False)
    user_context = Column(JSON)
    response = Column(JSON)
    confidence_score = Column(Float)
    processing_time = Column(Float)  # seconds
    created_at = Column(DateTime, default=datetime.utcnow)
