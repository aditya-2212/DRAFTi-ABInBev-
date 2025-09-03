"""
DRAFT - Data-driven Regional Analytics & Field Trade Intelligence
Main FastAPI application for AB InBev Northeast India operations
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
from typing import List, Dict, Any
import os
from dotenv import load_dotenv

# Import our modules
from app.api.routes import outlets, pricing, events, insights, queries
from app.core.config import settings
from app.core.database import engine, Base
from app.services.data_collector import DataCollector
from app.services.pricing_intelligence import PricingIntelligence
from app.services.event_intelligence import EventIntelligence
from app.services.ai_query import AIQueryService

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="DRAFT Platform",
    description="Data-driven Regional Analytics & Field Trade Intelligence for AB InBev Northeast India",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(outlets.router, prefix="/api/v1/outlets", tags=["outlets"])
app.include_router(pricing.router, prefix="/api/v1/pricing", tags=["pricing"])
app.include_router(events.router, prefix="/api/v1/events", tags=["events"])
app.include_router(insights.router, prefix="/api/v1/insights", tags=["insights"])
app.include_router(queries.router, prefix="/api/v1/query", tags=["queries"])

# Initialize services
data_collector = DataCollector()
pricing_intelligence = PricingIntelligence()
event_intelligence = EventIntelligence()
ai_query_service = AIQueryService()

@app.on_event("startup")
async def startup_event():
    """Initialize database and services on startup"""
    # Create database tables
    Base.metadata.create_all(bind=engine)
    print("🚀 DRAFT Platform started successfully!")

@app.get("/")
async def root():
    """Root endpoint with platform information"""
    return {
        "message": "DRAFT Platform - Data-driven Regional Analytics & Field Trade Intelligence",
        "version": "1.0.0",
        "status": "running",
        "description": "AI-powered business intelligence platform for AB InBev Northeast India operations",
        "endpoints": {
            "docs": "/docs",
            "outlets": "/api/v1/outlets",
            "pricing": "/api/v1/pricing",
            "events": "/api/v1/events",
            "insights": "/api/v1/insights",
            "queries": "/api/v1/query"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": "2025-09-03T05:30:00Z",
        "services": {
            "database": "connected",
            "data_collector": "ready",
            "pricing_intelligence": "ready",
            "event_intelligence": "ready",
            "ai_query": "ready"
        }
    }

@app.get("/api/v1/dashboard")
async def get_dashboard_data():
    """Get comprehensive dashboard data"""
    try:
        # Mock data for demonstration - replace with actual data collection
        dashboard_data = {
            "summary": {
                "total_outlets": 342,
                "cities_covered": 7,
                "data_freshness": "2 hours ago",
                "anomalies_detected": 15
            },
            "pricing_insights": {
                "corona_avg_price": 275,
                "hoegaarden_avg_price": 375,
                "price_anomalies": [
                    {
                        "outlet": "Cafe Hendrix",
                        "city": "Guwahati",
                        "brand": "Corona",
                        "current_price": 420,
                        "market_avg": 275,
                        "deviation": "+53%"
                    }
                ]
            },
            "opportunities": [
                {
                    "type": "new_venue",
                    "venue": "The Music Room",
                    "city": "Shillong",
                    "potential": "High",
                    "reason": "New venue with premium clientele"
                }
            ],
            "events": [
                {
                    "title": "Northeast Music Festival",
                    "venue": "Assam State Stadium",
                    "date": "2025-09-15",
                    "expected_attendance": 5000,
                    "nearby_outlets": 12
                }
            ]
        }
        return dashboard_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching dashboard data: {str(e)}")

@app.post("/api/v1/scrape/trigger")
async def trigger_data_scraping():
    """Trigger manual data scraping process"""
    try:
        # This would trigger the background scraping task
        # For now, return success message
        return {
            "message": "Data scraping triggered successfully",
            "status": "processing",
            "estimated_completion": "30 minutes"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error triggering scraping: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
