"""
Events API Routes for DRAFT Platform
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from app.core.database import get_db, Event
from app.services.event_intelligence import EventIntelligence

router = APIRouter()

@router.get("/upcoming")
async def get_upcoming_events(
    city: Optional[str] = Query(None, description="Filter by city"),
    category: Optional[str] = Query(None, description="Filter by event category"),
    days: int = Query(30, description="Number of days to look ahead"),
    limit: int = Query(50, description="Number of results to return"),
    db: Session = Depends(get_db)
):
    """Get upcoming events with optional filtering"""
    try:
        query = db.query(Event).filter(
            Event.event_date >= datetime.utcnow(),
            Event.event_date <= datetime.utcnow() + timedelta(days=days)
        )
        
        if city:
            query = query.filter(Event.city == city)
        
        if category:
            query = query.filter(Event.category == category)
        
        events = query.order_by(Event.event_date).limit(limit).all()
        
        return {
            "events": [
                {
                    "id": event.id,
                    "title": event.title,
                    "venue": event.venue,
                    "city": event.city,
                    "event_date": event.event_date.isoformat(),
                    "category": event.category,
                    "expected_attendance": event.expected_attendance,
                    "nearby_outlets": event.nearby_outlets,
                    "source_platform": event.source_platform,
                    "created_at": event.created_at.isoformat()
                }
                for event in events
            ],
            "total_count": len(events),
            "lookahead_days": days,
            "filters_applied": {
                "city": city,
                "category": category
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching upcoming events: {str(e)}")

@router.get("/{event_id}")
async def get_event(event_id: int, db: Session = Depends(get_db)):
    """Get specific event details"""
    try:
        event = db.query(Event).filter(Event.id == event_id).first()
        
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        
        return {
            "id": event.id,
            "title": event.title,
            "venue": event.venue,
            "city": event.city,
            "event_date": event.event_date.isoformat(),
            "category": event.category,
            "expected_attendance": event.expected_attendance,
            "nearby_outlets": event.nearby_outlets,
            "source_platform": event.source_platform,
            "created_at": event.created_at.isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching event: {str(e)}")

@router.get("/cities/{city}/summary")
async def get_city_events_summary(city: str, db: Session = Depends(get_db)):
    """Get events summary for a specific city"""
    try:
        # Get total events
        total_events = db.query(Event).filter(Event.city == city).count()
        
        # Get upcoming events
        upcoming_events = db.query(Event).filter(
            Event.city == city,
            Event.event_date >= datetime.utcnow()
        ).count()
        
        # Get events by category
        events_by_category = db.query(
            Event.category,
            db.func.count(Event.id).label('count')
        ).filter(
            Event.city == city,
            Event.event_date >= datetime.utcnow()
        ).group_by(Event.category).all()
        
        # Get total expected attendance
        total_attendance = db.query(
            db.func.sum(Event.expected_attendance)
        ).filter(
            Event.city == city,
            Event.event_date >= datetime.utcnow()
        ).scalar() or 0
        
        return {
            "city": city,
            "total_events": total_events,
            "upcoming_events": upcoming_events,
            "events_by_category": {
                category: count for category, count in events_by_category
            },
            "total_expected_attendance": total_attendance
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching city events summary: {str(e)}")

@router.get("/opportunities")
async def get_event_opportunities(
    city: Optional[str] = Query(None, description="Filter by city"),
    min_attendance: int = Query(100, description="Minimum expected attendance"),
    limit: int = Query(20, description="Number of results to return"),
    db: Session = Depends(get_db)
):
    """Get event opportunities for brand activations"""
    try:
        query = db.query(Event).filter(
            Event.event_date >= datetime.utcnow(),
            Event.expected_attendance >= min_attendance
        )
        
        if city:
            query = query.filter(Event.city == city)
        
        events = query.order_by(Event.expected_attendance.desc()).limit(limit).all()
        
        opportunities = []
        for event in events:
            # Calculate opportunity score based on attendance and nearby outlets
            nearby_outlet_count = len(event.nearby_outlets) if event.nearby_outlets else 0
            opportunity_score = min(100, (event.expected_attendance / 1000) * 50 + nearby_outlet_count * 10)
            
            opportunities.append({
                "event_id": event.id,
                "title": event.title,
                "venue": event.venue,
                "city": event.city,
                "event_date": event.event_date.isoformat(),
                "category": event.category,
                "expected_attendance": event.expected_attendance,
                "nearby_outlets": nearby_outlet_count,
                "opportunity_score": round(opportunity_score, 1),
                "recommendation": _generate_opportunity_recommendation(event, opportunity_score)
            })
        
        return {
            "opportunities": opportunities,
            "total_count": len(opportunities),
            "filters_applied": {
                "city": city,
                "min_attendance": min_attendance
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching event opportunities: {str(e)}")

def _generate_opportunity_recommendation(event, opportunity_score):
    """Generate recommendation based on opportunity score"""
    if opportunity_score >= 80:
        return "High priority - Consider premium brand activation"
    elif opportunity_score >= 60:
        return "Medium priority - Good opportunity for brand presence"
    elif opportunity_score >= 40:
        return "Low priority - Consider basic brand visibility"
    else:
        return "Limited opportunity - Focus on other events"

@router.get("/calendar")
async def get_events_calendar(
    city: Optional[str] = Query(None, description="Filter by city"),
    month: Optional[int] = Query(None, description="Month (1-12)"),
    year: Optional[int] = Query(None, description="Year"),
    db: Session = Depends(get_db)
):
    """Get events calendar view"""
    try:
        # Set date range
        if month and year:
            start_date = datetime(year, month, 1)
            if month == 12:
                end_date = datetime(year + 1, 1, 1)
            else:
                end_date = datetime(year, month + 1, 1)
        else:
            start_date = datetime.utcnow()
            end_date = start_date + timedelta(days=30)
        
        query = db.query(Event).filter(
            Event.event_date >= start_date,
            Event.event_date < end_date
        )
        
        if city:
            query = query.filter(Event.city == city)
        
        events = query.order_by(Event.event_date).all()
        
        # Group events by date
        calendar = {}
        for event in events:
            date_key = event.event_date.strftime("%Y-%m-%d")
            if date_key not in calendar:
                calendar[date_key] = []
            
            calendar[date_key].append({
                "id": event.id,
                "title": event.title,
                "venue": event.venue,
                "category": event.category,
                "expected_attendance": event.expected_attendance
            })
        
        return {
            "calendar": calendar,
            "date_range": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat()
            },
            "city": city,
            "total_events": len(events)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching events calendar: {str(e)}")

@router.get("/stats/overview")
async def get_events_overview(db: Session = Depends(get_db)):
    """Get overview statistics for all events"""
    try:
        # Total events
        total_events = db.query(Event).count()
        
        # Upcoming events
        upcoming_events = db.query(Event).filter(
            Event.event_date >= datetime.utcnow()
        ).count()
        
        # Events by city
        events_by_city = db.query(
            Event.city,
            db.func.count(Event.id).label('count')
        ).group_by(Event.city).all()
        
        # Events by category
        events_by_category = db.query(
            Event.category,
            db.func.count(Event.id).label('count')
        ).group_by(Event.category).all()
        
        # Total expected attendance
        total_attendance = db.query(
            db.func.sum(Event.expected_attendance)
        ).filter(
            Event.event_date >= datetime.utcnow()
        ).scalar() or 0
        
        return {
            "total_events": total_events,
            "upcoming_events": upcoming_events,
            "events_by_city": {
                city: count for city, count in events_by_city
            },
            "events_by_category": {
                category: count for category, count in events_by_category
            },
            "total_expected_attendance": total_attendance
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching events overview: {str(e)}")
