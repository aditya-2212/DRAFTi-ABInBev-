"""
Pricing API Routes for DRAFT Platform
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db, PricingData, Outlet
from app.services.pricing_intelligence import PricingIntelligence

router = APIRouter()

@router.get("/anomalies")
async def get_pricing_anomalies(
    city: Optional[str] = Query(None, description="Filter by city"),
    brand: Optional[str] = Query(None, description="Filter by brand"),
    severity: Optional[str] = Query(None, description="Filter by severity (low, medium, high)"),
    limit: int = Query(50, description="Number of results to return"),
    db: Session = Depends(get_db)
):
    """Get pricing anomalies with optional filtering"""
    try:
        pricing_intelligence = PricingIntelligence()
        anomalies = pricing_intelligence.detect_pricing_anomalies(city)
        
        # Apply additional filters
        if brand:
            anomalies = [a for a in anomalies if a['brand'] == brand]
        
        if severity:
            anomalies = [a for a in anomalies if a['severity'] == severity]
        
        # Apply limit
        anomalies = anomalies[:limit]
        
        return {
            "anomalies": anomalies,
            "total_count": len(anomalies),
            "filters_applied": {
                "city": city,
                "brand": brand,
                "severity": severity
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching pricing anomalies: {str(e)}")

@router.get("/trends")
async def get_pricing_trends(
    city: Optional[str] = Query(None, description="Filter by city"),
    brand: Optional[str] = Query(None, description="Filter by brand"),
    days: int = Query(30, description="Number of days to analyze"),
    db: Session = Depends(get_db)
):
    """Get pricing trends over time"""
    try:
        pricing_intelligence = PricingIntelligence()
        trends = pricing_intelligence.get_pricing_trends(city, days)
        
        # Filter by brand if specified
        if brand and brand in trends:
            trends = {brand: trends[brand]}
        
        return {
            "trends": trends,
            "analysis_period_days": days,
            "city": city,
            "brand": brand
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching pricing trends: {str(e)}")

@router.get("/competitive/{city}")
async def get_competitive_analysis(city: str, db: Session = Depends(get_db)):
    """Get competitive pricing analysis for a city"""
    try:
        pricing_intelligence = PricingIntelligence()
        analysis = pricing_intelligence.get_competitive_analysis(city)
        
        return {
            "city": city,
            "analysis": analysis,
            "timestamp": "2025-09-03T05:30:00Z"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching competitive analysis: {str(e)}")

@router.get("/recommendations/{outlet_id}")
async def get_pricing_recommendations(outlet_id: int, db: Session = Depends(get_db)):
    """Get pricing recommendations for a specific outlet"""
    try:
        pricing_intelligence = PricingIntelligence()
        recommendations = pricing_intelligence.get_pricing_recommendations(outlet_id)
        
        if not recommendations:
            raise HTTPException(status_code=404, detail="No pricing data found for this outlet")
        
        return {
            "outlet_id": outlet_id,
            "recommendations": recommendations,
            "timestamp": "2025-09-03T05:30:00Z"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching pricing recommendations: {str(e)}")

@router.get("/summary")
async def get_pricing_summary(
    city: Optional[str] = Query(None, description="Filter by city"),
    db: Session = Depends(get_db)
):
    """Get pricing summary statistics"""
    try:
        query = db.query(PricingData).join(Outlet, PricingData.outlet_id == Outlet.id)
        
        if city:
            query = query.filter(Outlet.city == city)
        
        # Get all pricing data
        pricing_data = query.all()
        
        if not pricing_data:
            return {
                "message": "No pricing data available",
                "summary": {}
            }
        
        # Calculate summary statistics
        corona_prices = [p.price for p in pricing_data if p.brand == 'corona']
        hoegaarden_prices = [p.price for p in pricing_data if p.brand == 'hoegaarden']
        
        summary = {
            "total_records": len(pricing_data),
            "corona": {
                "count": len(corona_prices),
                "average_price": round(sum(corona_prices) / len(corona_prices), 2) if corona_prices else 0,
                "min_price": min(corona_prices) if corona_prices else 0,
                "max_price": max(corona_prices) if corona_prices else 0
            },
            "hoegaarden": {
                "count": len(hoegaarden_prices),
                "average_price": round(sum(hoegaarden_prices) / len(hoegaarden_prices), 2) if hoegaarden_prices else 0,
                "min_price": min(hoegaarden_prices) if hoegaarden_prices else 0,
                "max_price": max(hoegaarden_prices) if hoegaarden_prices else 0
            }
        }
        
        return {
            "city": city,
            "summary": summary,
            "timestamp": "2025-09-03T05:30:00Z"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching pricing summary: {str(e)}")

@router.get("/outlets/{outlet_id}/pricing")
async def get_outlet_pricing(outlet_id: int, db: Session = Depends(get_db)):
    """Get all pricing data for a specific outlet"""
    try:
        # Verify outlet exists
        outlet = db.query(Outlet).filter(Outlet.id == outlet_id).first()
        if not outlet:
            raise HTTPException(status_code=404, detail="Outlet not found")
        
        # Get pricing data
        pricing_data = db.query(PricingData).filter(
            PricingData.outlet_id == outlet_id
        ).all()
        
        return {
            "outlet_id": outlet_id,
            "outlet_name": outlet.name,
            "city": outlet.city,
            "pricing_data": [
                {
                    "id": price.id,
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
            "total_records": len(pricing_data)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching outlet pricing: {str(e)}")

@router.get("/platforms/summary")
async def get_platform_pricing_summary(db: Session = Depends(get_db)):
    """Get pricing summary by platform"""
    try:
        # Get pricing data grouped by platform
        platform_data = db.query(
            PricingData.source_platform,
            PricingData.brand,
            db.func.count(PricingData.id).label('count'),
            db.func.avg(PricingData.price).label('avg_price'),
            db.func.min(PricingData.price).label('min_price'),
            db.func.max(PricingData.price).label('max_price')
        ).group_by(PricingData.source_platform, PricingData.brand).all()
        
        summary = {}
        for row in platform_data:
            platform = row.source_platform
            brand = row.brand
            
            if platform not in summary:
                summary[platform] = {}
            
            summary[platform][brand] = {
                "count": row.count,
                "average_price": round(row.avg_price, 2),
                "min_price": row.min_price,
                "max_price": row.max_price
            }
        
        return {
            "platform_summary": summary,
            "timestamp": "2025-09-03T05:30:00Z"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching platform summary: {str(e)}")
