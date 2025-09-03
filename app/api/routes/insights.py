"""
Insights API Routes for DRAFT Platform
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from app.core.database import get_db, Outlet, PricingData, Event, ScrapingLog
from app.services.pricing_intelligence import PricingIntelligence
from app.services.data_collector import DataCollector

router = APIRouter()

@router.get("/dashboard")
async def get_dashboard_data(db: Session = Depends(get_db)):
    """Get comprehensive dashboard data"""
    try:
        # Get basic statistics
        total_outlets = db.query(Outlet).count()
        total_pricing_records = db.query(PricingData).count()
        total_events = db.query(Event).filter(Event.event_date >= datetime.utcnow()).count()
        
        # Get pricing insights
        pricing_intelligence = PricingIntelligence()
        recent_anomalies = pricing_intelligence.detect_pricing_anomalies()
        recent_anomalies = recent_anomalies[:5]  # Top 5 anomalies
        
        # Get recent scraping activity
        recent_scraping = db.query(ScrapingLog).order_by(
            ScrapingLog.started_at.desc()
        ).limit(5).all()
        
        # Calculate average prices
        corona_avg = db.query(db.func.avg(PricingData.price)).filter(
            PricingData.brand == 'corona'
        ).scalar() or 0
        
        hoegaarden_avg = db.query(db.func.avg(PricingData.price)).filter(
            PricingData.brand == 'hoegaarden'
        ).scalar() or 0
        
        # Get top opportunities
        opportunities = await _get_top_opportunities(db)
        
        return {
            "summary": {
                "total_outlets": total_outlets,
                "cities_covered": 7,
                "data_freshness": "2 hours ago",
                "anomalies_detected": len(recent_anomalies)
            },
            "pricing_insights": {
                "corona_avg_price": round(corona_avg, 2),
                "hoegaarden_avg_price": round(hoegaarden_avg, 2),
                "price_anomalies": recent_anomalies
            },
            "opportunities": opportunities,
            "recent_activity": [
                {
                    "platform": log.platform,
                    "city": log.city,
                    "status": log.status,
                    "records_scraped": log.records_scraped,
                    "started_at": log.started_at.isoformat()
                }
                for log in recent_scraping
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching dashboard data: {str(e)}")

@router.get("/analytics/pricing")
async def get_pricing_analytics(
    city: Optional[str] = Query(None, description="Filter by city"),
    days: int = Query(30, description="Analysis period in days"),
    db: Session = Depends(get_db)
):
    """Get detailed pricing analytics"""
    try:
        pricing_intelligence = PricingIntelligence()
        
        # Get pricing trends
        trends = pricing_intelligence.get_pricing_trends(city, days)
        
        # Get competitive analysis
        if city:
            competitive = pricing_intelligence.get_competitive_analysis(city)
        else:
            competitive = {}
        
        # Get anomalies
        anomalies = pricing_intelligence.detect_pricing_anomalies(city)
        
        return {
            "trends": trends,
            "competitive_analysis": competitive,
            "anomalies": anomalies,
            "analysis_period_days": days,
            "city": city
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching pricing analytics: {str(e)}")

@router.get("/analytics/market-coverage")
async def get_market_coverage_analytics(db: Session = Depends(get_db)):
    """Get market coverage analytics"""
    try:
        data_collector = DataCollector()
        stats = await data_collector.get_scraping_stats()
        
        # Get coverage by city
        coverage_by_city = db.query(
            Outlet.city,
            db.func.count(Outlet.id).label('outlet_count'),
            db.func.count(db.func.distinct(PricingData.outlet_id)).label('pricing_outlets')
        ).outerjoin(
            PricingData, Outlet.id == PricingData.outlet_id
        ).group_by(Outlet.city).all()
        
        # Get brand penetration
        brand_penetration = db.query(
            PricingData.brand,
            db.func.count(db.func.distinct(PricingData.outlet_id)).label('outlet_count')
        ).group_by(PricingData.brand).all()
        
        return {
            "scraping_stats": stats,
            "coverage_by_city": {
                city: {
                    "total_outlets": outlet_count,
                    "pricing_outlets": pricing_outlets,
                    "coverage_percentage": round((pricing_outlets / outlet_count) * 100, 1) if outlet_count > 0 else 0
                }
                for city, outlet_count, pricing_outlets in coverage_by_city
            },
            "brand_penetration": {
                brand: outlet_count for brand, outlet_count in brand_penetration
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching market coverage analytics: {str(e)}")

@router.get("/analytics/events")
async def get_events_analytics(
    city: Optional[str] = Query(None, description="Filter by city"),
    days: int = Query(30, description="Analysis period in days"),
    db: Session = Depends(get_db)
):
    """Get events analytics"""
    try:
        start_date = datetime.utcnow()
        end_date = start_date + timedelta(days=days)
        
        query = db.query(Event).filter(
            Event.event_date >= start_date,
            Event.event_date <= end_date
        )
        
        if city:
            query = query.filter(Event.city == city)
        
        events = query.all()
        
        # Analyze events
        events_by_category = {}
        events_by_city = {}
        total_attendance = 0
        
        for event in events:
            # By category
            category = event.category or "Uncategorized"
            if category not in events_by_category:
                events_by_category[category] = 0
            events_by_category[category] += 1
            
            # By city
            if event.city not in events_by_city:
                events_by_city[event.city] = 0
            events_by_city[event.city] += 1
            
            # Total attendance
            total_attendance += event.expected_attendance or 0
        
        return {
            "total_events": len(events),
            "total_expected_attendance": total_attendance,
            "events_by_category": events_by_category,
            "events_by_city": events_by_city,
            "analysis_period_days": days,
            "city": city
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching events analytics: {str(e)}")

@router.get("/recommendations")
async def get_strategic_recommendations(
    city: Optional[str] = Query(None, description="Filter by city"),
    limit: int = Query(10, description="Number of recommendations to return"),
    db: Session = Depends(get_db)
):
    """Get strategic recommendations"""
    try:
        recommendations = []
        
        # Pricing recommendations
        pricing_intelligence = PricingIntelligence()
        anomalies = pricing_intelligence.detect_pricing_anomalies(city)
        
        for anomaly in anomalies[:3]:  # Top 3 pricing anomalies
            recommendations.append({
                "type": "pricing_anomaly",
                "priority": "high" if anomaly["severity"] == "high" else "medium",
                "title": f"Pricing Anomaly: {anomaly['outlet_name']}",
                "description": f"{anomaly['brand'].title()} priced at ₹{anomaly['current_price']} ({anomaly['deviation_type']})",
                "recommendation": f"Review pricing strategy for {anomaly['outlet_name']}",
                "impact": "Potential revenue optimization",
                "city": anomaly["city"]
            })
        
        # Market coverage recommendations
        if not city:
            cities = ["guwahati", "shillong", "imphal", "aizawl", "itanagar", "kohima", "agartala"]
        else:
            cities = [city]
        
        for city_name in cities:
            outlet_count = db.query(Outlet).filter(Outlet.city == city_name).count()
            if outlet_count < 50:  # Low coverage threshold
                recommendations.append({
                    "type": "market_coverage",
                    "priority": "medium",
                    "title": f"Expand Coverage: {city_name.title()}",
                    "description": f"Only {outlet_count} outlets mapped in {city_name.title()}",
                    "recommendation": f"Increase data collection efforts in {city_name.title()}",
                    "impact": "Better market intelligence",
                    "city": city_name
                })
        
        # Event opportunities
        upcoming_events = db.query(Event).filter(
            Event.event_date >= datetime.utcnow(),
            Event.expected_attendance >= 500
        ).order_by(Event.expected_attendance.desc()).limit(3).all()
        
        for event in upcoming_events:
            recommendations.append({
                "type": "event_opportunity",
                "priority": "medium",
                "title": f"Event Opportunity: {event.title}",
                "description": f"High-attendance event in {event.city.title()}",
                "recommendation": f"Consider brand activation at {event.venue}",
                "impact": "Brand visibility and sales opportunity",
                "city": event.city
            })
        
        return {
            "recommendations": recommendations[:limit],
            "total_count": len(recommendations),
            "city": city
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching recommendations: {str(e)}")

async def _get_top_opportunities(db: Session):
    """Get top business opportunities"""
    opportunities = []
    
    # New venues without premium beer
    new_venues = db.query(Outlet).filter(
        Outlet.rating >= 4.0,
        ~Outlet.id.in_(
            db.query(PricingData.outlet_id).distinct()
        )
    ).limit(3).all()
    
    for venue in new_venues:
        opportunities.append({
            "type": "new_venue",
            "venue": venue.name,
            "city": venue.city,
            "potential": "High",
            "reason": f"High-rated venue ({venue.rating}) without premium beer menu"
        })
    
    # High-attendance events
    high_attendance_events = db.query(Event).filter(
        Event.event_date >= datetime.utcnow(),
        Event.expected_attendance >= 1000
    ).order_by(Event.expected_attendance.desc()).limit(2).all()
    
    for event in high_attendance_events:
        opportunities.append({
            "type": "event_opportunity",
            "venue": event.venue,
            "city": event.city,
            "potential": "High",
            "reason": f"High-attendance event ({event.expected_attendance} expected)"
        })
    
    return opportunities

@router.get("/kpis")
async def get_kpis(db: Session = Depends(get_db)):
    """Get Key Performance Indicators"""
    try:
        # Data coverage KPI
        total_outlets = db.query(Outlet).count()
        outlets_with_pricing = db.query(db.func.count(db.func.distinct(PricingData.outlet_id))).scalar()
        data_coverage = round((outlets_with_pricing / total_outlets) * 100, 1) if total_outlets > 0 else 0
        
        # Pricing accuracy KPI (mock - would be calculated from manual verification)
        pricing_accuracy = 95.2
        
        # Anomaly detection KPI
        pricing_intelligence = PricingIntelligence()
        anomalies = pricing_intelligence.detect_pricing_anomalies()
        anomaly_count = len(anomalies)
        
        # User engagement KPI (mock - would come from actual usage data)
        user_engagement = 8.5  # Average daily active users
        
        return {
            "data_coverage_percentage": data_coverage,
            "pricing_accuracy_percentage": pricing_accuracy,
            "anomalies_detected": anomaly_count,
            "user_engagement_score": user_engagement,
            "last_updated": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching KPIs: {str(e)}")
