"""
Outlets API Routes for DRAFT Platform
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db, Outlet, PricingData
from app.services.data_collector import DataCollector

router = APIRouter()

@router.get("/")
async def get_outlets(
    city: Optional[str] = Query(None, description="Filter by city"),
    brand: Optional[str] = Query(None, description="Filter by brand availability"),
    limit: int = Query(100, description="Number of results to return"),
    offset: int = Query(0, description="Number of results to skip"),
    db: Session = Depends(get_db)
):
    """Get list of outlets with optional filtering"""
    try:
        query = db.query(Outlet)
        
        if city:
            query = query.filter(Outlet.city == city)
        
        if brand:
            # Join with pricing data to filter by brand availability
            query = query.join(PricingData, Outlet.id == PricingData.outlet_id)
            query = query.filter(PricingData.brand == brand)
        
        total_count = query.count()
        outlets = query.offset(offset).limit(limit).all()
        
        return {
            "outlets": [
                {
                    "id": outlet.id,
                    "name": outlet.name,
                    "city": outlet.city,
                    "address": outlet.address,
                    "latitude": outlet.latitude,
                    "longitude": outlet.longitude,
                    "phone": outlet.phone,
                    "rating": outlet.rating,
                    "license_status": outlet.license_status,
                    "created_at": outlet.created_at.isoformat(),
                    "updated_at": outlet.updated_at.isoformat()
                }
                for outlet in outlets
            ],
            "total_count": total_count,
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching outlets: {str(e)}")

@router.get("/{outlet_id}")
async def get_outlet(outlet_id: int, db: Session = Depends(get_db)):
    """Get specific outlet details"""
    try:
        outlet = db.query(Outlet).filter(Outlet.id == outlet_id).first()
        
        if not outlet:
            raise HTTPException(status_code=404, detail="Outlet not found")
        
        # Get pricing data for this outlet
        pricing_data = db.query(PricingData).filter(
            PricingData.outlet_id == outlet_id
        ).all()
        
        return {
            "id": outlet.id,
            "name": outlet.name,
            "city": outlet.city,
            "address": outlet.address,
            "latitude": outlet.latitude,
            "longitude": outlet.longitude,
            "phone": outlet.phone,
            "rating": outlet.rating,
            "license_status": outlet.license_status,
            "pricing": [
                {
                    "brand": price.brand,
                    "price": price.price,
                    "currency": price.currency,
                    "source_platform": price.source_platform,
                    "scraped_at": price.scraped_at.isoformat(),
                    "is_anomaly": price.is_anomaly,
                    "anomaly_reason": price.anomaly_reason
                }
                for price in pricing_data
            ],
            "created_at": outlet.created_at.isoformat(),
            "updated_at": outlet.updated_at.isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching outlet: {str(e)}")

@router.get("/cities/{city}/summary")
async def get_city_summary(city: str, db: Session = Depends(get_db)):
    """Get summary statistics for a specific city"""
    try:
        # Get outlet count
        outlet_count = db.query(Outlet).filter(Outlet.city == city).count()
        
        # Get pricing data count
        pricing_count = db.query(PricingData).join(
            Outlet, PricingData.outlet_id == Outlet.id
        ).filter(Outlet.city == city).count()
        
        # Get average rating
        avg_rating = db.query(db.func.avg(Outlet.rating)).filter(
            Outlet.city == city
        ).scalar()
        
        # Get brand availability
        brand_availability = db.query(
            PricingData.brand,
            db.func.count(PricingData.id).label('count')
        ).join(
            Outlet, PricingData.outlet_id == Outlet.id
        ).filter(
            Outlet.city == city
        ).group_by(PricingData.brand).all()
        
        return {
            "city": city,
            "total_outlets": outlet_count,
            "total_pricing_records": pricing_count,
            "average_rating": round(avg_rating, 2) if avg_rating else None,
            "brand_availability": {
                brand: count for brand, count in brand_availability
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching city summary: {str(e)}")

@router.get("/stats/overview")
async def get_outlets_overview(db: Session = Depends(get_db)):
    """Get overview statistics for all outlets"""
    try:
        # Total outlets
        total_outlets = db.query(Outlet).count()
        
        # Outlets by city
        outlets_by_city = db.query(
            Outlet.city,
            db.func.count(Outlet.id).label('count')
        ).group_by(Outlet.city).all()
        
        # Average rating by city
        avg_rating_by_city = db.query(
            Outlet.city,
            db.func.avg(Outlet.rating).label('avg_rating')
        ).group_by(Outlet.city).all()
        
        # Brand availability
        brand_availability = db.query(
            PricingData.brand,
            db.func.count(db.func.distinct(PricingData.outlet_id)).label('outlet_count')
        ).group_by(PricingData.brand).all()
        
        return {
            "total_outlets": total_outlets,
            "outlets_by_city": {
                city: count for city, count in outlets_by_city
            },
            "average_rating_by_city": {
                city: round(avg_rating, 2) if avg_rating else None
                for city, avg_rating in avg_rating_by_city
            },
            "brand_availability": {
                brand: outlet_count for brand, outlet_count in brand_availability
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching overview: {str(e)}")

@router.post("/refresh")
async def refresh_outlets_data():
    """Trigger refresh of outlets data from all platforms"""
    try:
        data_collector = DataCollector()
        
        # This would trigger the actual scraping in production
        # For now, return a mock response
        return {
            "message": "Outlets data refresh triggered",
            "status": "processing",
            "estimated_completion": "30 minutes",
            "platforms": ["zomato", "swiggy", "google_maps", "justdial"],
            "cities": ["guwahati", "shillong", "imphal", "aizawl", "itanagar", "kohima", "agartala"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error triggering refresh: {str(e)}")
