"""
Data Collector Service for DRAFT Platform
Handles scraping from multiple platforms
"""

import asyncio
import aiohttp
import time
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
import json
import logging
from datetime import datetime
from app.core.config import settings
from app.core.database import SessionLocal, Outlet, PricingData, ScrapingLog

logger = logging.getLogger(__name__)

class DataCollector:
    """Data collection service for multiple platforms"""
    
    def __init__(self):
        self.session = None
        self.platforms = settings.TARGET_PLATFORMS
        self.cities = settings.TARGET_CITIES
        self.brands = settings.TARGET_BRANDS
        
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(
            headers={"User-Agent": settings.USER_AGENT}
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def scrape_all_platforms(self) -> Dict[str, Any]:
        """Scrape data from all platforms for all cities"""
        results = {}
        
        for platform in self.platforms:
            platform_results = {}
            for city in self.cities:
                try:
                    logger.info(f"Scraping {platform} for {city}")
                    data = await self.scrape_platform(platform, city)
                    platform_results[city] = data
                    
                    # Log scraping activity
                    await self.log_scraping_activity(platform, city, "success", len(data.get("outlets", [])))
                    
                    # Add delay between requests
                    await asyncio.sleep(settings.SCRAPING_DELAY)
                    
                except Exception as e:
                    logger.error(f"Error scraping {platform} for {city}: {str(e)}")
                    await self.log_scraping_activity(platform, city, "failed", 0, str(e))
                    
            results[platform] = platform_results
            
        return results
    
    async def scrape_platform(self, platform: str, city: str) -> Dict[str, Any]:
        """Scrape data from a specific platform for a city"""
        
        if platform == "zomato":
            return await self.scrape_zomato(city)
        elif platform == "swiggy":
            return await self.scrape_swiggy(city)
        elif platform == "google_maps":
            return await self.scrape_google_maps(city)
        elif platform == "justdial":
            return await self.scrape_justdial(city)
        elif platform == "facebook":
            return await self.scrape_facebook_events(city)
        else:
            raise ValueError(f"Unsupported platform: {platform}")
    
    async def scrape_zomato(self, city: str) -> Dict[str, Any]:
        """Scrape Zomato for restaurant data"""
        # Mock implementation - replace with actual scraping logic
        mock_data = {
            "outlets": [
                {
                    "name": f"Restaurant {city.capitalize()} 1",
                    "address": f"Main Street, {city.capitalize()}",
                    "rating": 4.2,
                    "phone": "+91-9876543210",
                    "pricing": {
                        "corona": 280,
                        "hoegaarden": 380
                    }
                },
                {
                    "name": f"Restaurant {city.capitalize()} 2",
                    "address": f"Market Road, {city.capitalize()}",
                    "rating": 3.8,
                    "phone": "+91-9876543211",
                    "pricing": {
                        "corona": 320,
                        "hoegaarden": 420
                    }
                }
            ]
        }
        
        # Simulate network delay
        await asyncio.sleep(1)
        return mock_data
    
    async def scrape_swiggy(self, city: str) -> Dict[str, Any]:
        """Scrape Swiggy for restaurant data"""
        # Mock implementation
        mock_data = {
            "outlets": [
                {
                    "name": f"Swiggy Restaurant {city.capitalize()} 1",
                    "address": f"Swiggy Area, {city.capitalize()}",
                    "rating": 4.0,
                    "phone": "+91-9876543212",
                    "pricing": {
                        "corona": 275,
                        "hoegaarden": 375
                    }
                }
            ]
        }
        
        await asyncio.sleep(1)
        return mock_data
    
    async def scrape_google_maps(self, city: str) -> Dict[str, Any]:
        """Scrape Google Maps for business data"""
        # Mock implementation
        mock_data = {
            "outlets": [
                {
                    "name": f"Google Maps Restaurant {city.capitalize()} 1",
                    "address": f"Google Maps Location, {city.capitalize()}",
                    "rating": 4.5,
                    "phone": "+91-9876543213",
                    "pricing": {
                        "corona": 290,
                        "hoegaarden": 390
                    }
                }
            ]
        }
        
        await asyncio.sleep(1)
        return mock_data
    
    async def scrape_justdial(self, city: str) -> Dict[str, Any]:
        """Scrape Justdial for business data"""
        # Mock implementation
        mock_data = {
            "outlets": [
                {
                    "name": f"Justdial Restaurant {city.capitalize()} 1",
                    "address": f"Justdial Area, {city.capitalize()}",
                    "rating": 3.9,
                    "phone": "+91-9876543214",
                    "pricing": {
                        "corona": 285,
                        "hoegaarden": 385
                    }
                }
            ]
        }
        
        await asyncio.sleep(1)
        return mock_data
    
    async def scrape_facebook_events(self, city: str) -> Dict[str, Any]:
        """Scrape Facebook for events"""
        # Mock implementation
        mock_data = {
            "events": [
                {
                    "title": f"Music Festival {city.capitalize()}",
                    "venue": f"City Stadium, {city.capitalize()}",
                    "date": "2025-09-15",
                    "expected_attendance": 2000,
                    "category": "Music"
                },
                {
                    "title": f"Food Festival {city.capitalize()}",
                    "venue": f"City Park, {city.capitalize()}",
                    "date": "2025-09-20",
                    "expected_attendance": 1500,
                    "category": "Food"
                }
            ]
        }
        
        await asyncio.sleep(1)
        return mock_data
    
    async def store_data(self, data: Dict[str, Any]) -> None:
        """Store scraped data in database"""
        db = SessionLocal()
        try:
            for platform, platform_data in data.items():
                for city, city_data in platform_data.items():
                    # Store outlets
                    if "outlets" in city_data:
                        for outlet_data in city_data["outlets"]:
                            outlet = Outlet(
                                name=outlet_data["name"],
                                city=city,
                                address=outlet_data.get("address"),
                                rating=outlet_data.get("rating"),
                                phone=outlet_data.get("phone"),
                                platform_data={"platform": platform, "raw_data": outlet_data}
                            )
                            db.add(outlet)
                            db.flush()  # Get the ID
                            
                            # Store pricing data
                            if "pricing" in outlet_data:
                                for brand, price in outlet_data["pricing"].items():
                                    pricing = PricingData(
                                        outlet_id=outlet.id,
                                        brand=brand,
                                        price=price,
                                        source_platform=platform
                                    )
                                    db.add(pricing)
            
            db.commit()
            logger.info("Data stored successfully")
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error storing data: {str(e)}")
            raise
        finally:
            db.close()
    
    async def log_scraping_activity(self, platform: str, city: str, status: str, 
                                   records_scraped: int, error_message: str = None) -> None:
        """Log scraping activity"""
        db = SessionLocal()
        try:
            log = ScrapingLog(
                platform=platform,
                city=city,
                status=status,
                records_scraped=records_scraped,
                error_message=error_message,
                completed_at=datetime.utcnow()
            )
            db.add(log)
            db.commit()
        except Exception as e:
            logger.error(f"Error logging scraping activity: {str(e)}")
        finally:
            db.close()
    
    async def get_scraping_stats(self) -> Dict[str, Any]:
        """Get scraping statistics"""
        db = SessionLocal()
        try:
            # Get total outlets
            total_outlets = db.query(Outlet).count()
            
            # Get total pricing records
            total_pricing = db.query(PricingData).count()
            
            # Get recent scraping logs
            recent_logs = db.query(ScrapingLog).order_by(ScrapingLog.started_at.desc()).limit(10).all()
            
            return {
                "total_outlets": total_outlets,
                "total_pricing_records": total_pricing,
                "recent_scraping_activity": [
                    {
                        "platform": log.platform,
                        "city": log.city,
                        "status": log.status,
                        "records_scraped": log.records_scraped,
                        "started_at": log.started_at.isoformat()
                    }
                    for log in recent_logs
                ]
            }
        finally:
            db.close()
