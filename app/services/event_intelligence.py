"""
Event Intelligence Service for DRAFT Platform
Analyzes events and identifies opportunities
"""

import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import logging
from app.core.database import SessionLocal, Event, Outlet
from app.core.config import settings

logger = logging.getLogger(__name__)

class EventIntelligence:
    """Event analysis and opportunity detection service"""
    
    def __init__(self):
        self.lookahead_days = settings.EVENT_LOOKAHEAD_DAYS
        self.min_attendance = settings.MIN_EVENT_ATTENDANCE
    
    async def analyze_upcoming_events(self, city: Optional[str] = None) -> Dict[str, Any]:
        """Analyze upcoming events for opportunities"""
        db = SessionLocal()
        try:
            # Get upcoming events
            start_date = datetime.utcnow()
            end_date = start_date + timedelta(days=self.lookahead_days)
            
            query = db.query(Event).filter(
                Event.event_date >= start_date,
                Event.event_date <= end_date
            )
            
            if city:
                query = query.filter(Event.city == city)
            
            events = query.all()
            
            # Analyze events
            analysis = {
                "total_events": len(events),
                "events_by_category": {},
                "high_priority_events": [],
                "opportunity_score": 0,
                "recommendations": []
            }
            
            total_attendance = 0
            for event in events:
                # Count by category
                category = event.category or "Uncategorized"
                if category not in analysis["events_by_category"]:
                    analysis["events_by_category"][category] = 0
                analysis["events_by_category"][category] += 1
                
                # Calculate opportunity score
                attendance = event.expected_attendance or 0
                total_attendance += attendance
                
                if attendance >= 1000:  # High priority threshold
                    nearby_outlets = len(event.nearby_outlets) if event.nearby_outlets else 0
                    opportunity_score = min(100, (attendance / 1000) * 50 + nearby_outlets * 10)
                    
                    analysis["high_priority_events"].append({
                        "id": event.id,
                        "title": event.title,
                        "venue": event.venue,
                        "city": event.city,
                        "date": event.event_date.isoformat(),
                        "category": event.category,
                        "expected_attendance": attendance,
                        "nearby_outlets": nearby_outlets,
                        "opportunity_score": round(opportunity_score, 1)
                    })
            
            # Calculate overall opportunity score
            if events:
                analysis["opportunity_score"] = min(100, (total_attendance / 10000) * 100)
            
            # Generate recommendations
            analysis["recommendations"] = self._generate_event_recommendations(events, total_attendance)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing upcoming events: {str(e)}")
            return {}
        finally:
            db.close()
    
    def _generate_event_recommendations(self, events: List[Event], total_attendance: int) -> List[Dict[str, Any]]:
        """Generate recommendations based on events analysis"""
        recommendations = []
        
        # High attendance events
        high_attendance_events = [e for e in events if e.expected_attendance and e.expected_attendance >= 2000]
        if high_attendance_events:
            recommendations.append({
                "type": "high_attendance",
                "priority": "high",
                "title": "High-Attendance Event Opportunities",
                "description": f"{len(high_attendance_events)} events with 2000+ expected attendees",
                "recommendation": "Prioritize brand activation at these high-visibility events",
                "impact": "Maximum brand exposure and potential sales"
            })
        
        # Events with low nearby outlet coverage
        low_coverage_events = [e for e in events if not e.nearby_outlets or len(e.nearby_outlets) < 5]
        if low_coverage_events:
            recommendations.append({
                "type": "low_coverage",
                "priority": "medium",
                "title": "Events in Low-Coverage Areas",
                "description": f"{len(low_coverage_events)} events in areas with limited outlet presence",
                "recommendation": "Consider expanding outlet network near these event venues",
                "impact": "Market expansion opportunity"
            })
        
        # Music and entertainment events
        music_events = [e for e in events if e.category and "music" in e.category.lower()]
        if music_events:
            recommendations.append({
                "type": "music_events",
                "priority": "medium",
                "title": "Music Event Opportunities",
                "description": f"{len(music_events)} music/entertainment events identified",
                "recommendation": "Target music events for premium beer activations",
                "impact": "Premium brand positioning"
            })
        
        return recommendations
    
    async def find_nearby_outlets(self, event_id: int, radius_km: float = 5.0) -> List[Dict[str, Any]]:
        """Find outlets near a specific event"""
        db = SessionLocal()
        try:
            event = db.query(Event).filter(Event.id == event_id).first()
            if not event:
                return []
            
            # Mock implementation - in production, this would use actual geospatial queries
            # For now, return outlets in the same city
            nearby_outlets = db.query(Outlet).filter(
                Outlet.city == event.city
            ).limit(10).all()
            
            return [
                {
                    "id": outlet.id,
                    "name": outlet.name,
                    "address": outlet.address,
                    "rating": outlet.rating,
                    "distance_km": 2.5  # Mock distance
                }
                for outlet in nearby_outlets
            ]
            
        except Exception as e:
            logger.error(f"Error finding nearby outlets: {str(e)}")
            return []
        finally:
            db.close()
    
    async def get_event_opportunities_by_city(self, city: str) -> Dict[str, Any]:
        """Get event opportunities for a specific city"""
        db = SessionLocal()
        try:
            # Get upcoming events in the city
            upcoming_events = db.query(Event).filter(
                Event.city == city,
                Event.event_date >= datetime.utcnow(),
                Event.expected_attendance >= self.min_attendance
            ).order_by(Event.expected_attendance.desc()).all()
            
            opportunities = []
            total_attendance = 0
            
            for event in upcoming_events:
                attendance = event.expected_attendance or 0
                total_attendance += attendance
                
                # Calculate opportunity score
                nearby_outlet_count = len(event.nearby_outlets) if event.nearby_outlets else 0
                opportunity_score = min(100, (attendance / 1000) * 50 + nearby_outlet_count * 10)
                
                opportunities.append({
                    "event_id": event.id,
                    "title": event.title,
                    "venue": event.venue,
                    "date": event.event_date.isoformat(),
                    "category": event.category,
                    "expected_attendance": attendance,
                    "nearby_outlets": nearby_outlet_count,
                    "opportunity_score": round(opportunity_score, 1),
                    "recommendation": self._get_opportunity_recommendation(opportunity_score)
                })
            
            return {
                "city": city,
                "total_events": len(upcoming_events),
                "total_expected_attendance": total_attendance,
                "opportunities": opportunities,
                "average_opportunity_score": round(sum(o["opportunity_score"] for o in opportunities) / len(opportunities), 1) if opportunities else 0
            }
            
        except Exception as e:
            logger.error(f"Error getting event opportunities for {city}: {str(e)}")
            return {}
        finally:
            db.close()
    
    def _get_opportunity_recommendation(self, opportunity_score: float) -> str:
        """Get recommendation based on opportunity score"""
        if opportunity_score >= 80:
            return "High priority - Premium brand activation recommended"
        elif opportunity_score >= 60:
            return "Medium priority - Good opportunity for brand presence"
        elif opportunity_score >= 40:
            return "Low priority - Consider basic brand visibility"
        else:
            return "Limited opportunity - Focus on other events"
    
    async def get_event_trends(self, city: Optional[str] = None, months: int = 6) -> Dict[str, Any]:
        """Get event trends over time"""
        db = SessionLocal()
        try:
            # Get events from the past months
            start_date = datetime.utcnow() - timedelta(days=months * 30)
            end_date = datetime.utcnow() + timedelta(days=self.lookahead_days)
            
            query = db.query(Event).filter(
                Event.event_date >= start_date,
                Event.event_date <= end_date
            )
            
            if city:
                query = query.filter(Event.city == city)
            
            events = query.all()
            
            # Analyze trends
            trends = {
                "total_events": len(events),
                "events_by_month": {},
                "attendance_trends": {},
                "category_trends": {}
            }
            
            for event in events:
                # Group by month
                month_key = event.event_date.strftime("%Y-%m")
                if month_key not in trends["events_by_month"]:
                    trends["events_by_month"][month_key] = 0
                trends["events_by_month"][month_key] += 1
                
                # Attendance trends
                if month_key not in trends["attendance_trends"]:
                    trends["attendance_trends"][month_key] = 0
                trends["attendance_trends"][month_key] += event.expected_attendance or 0
                
                # Category trends
                category = event.category or "Uncategorized"
                if category not in trends["category_trends"]:
                    trends["category_trends"][category] = 0
                trends["category_trends"][category] += 1
            
            return trends
            
        except Exception as e:
            logger.error(f"Error getting event trends: {str(e)}")
            return {}
        finally:
            db.close()
    
    async def get_event_insights(self, event_id: int) -> Dict[str, Any]:
        """Get detailed insights for a specific event"""
        db = SessionLocal()
        try:
            event = db.query(Event).filter(Event.id == event_id).first()
            if not event:
                return {}
            
            # Get nearby outlets
            nearby_outlets = await self.find_nearby_outlets(event_id)
            
            # Calculate insights
            attendance = event.expected_attendance or 0
            nearby_outlet_count = len(nearby_outlets)
            
            # Opportunity score
            opportunity_score = min(100, (attendance / 1000) * 50 + nearby_outlet_count * 10)
            
            # Brand activation potential
            activation_potential = "High" if opportunity_score >= 70 else "Medium" if opportunity_score >= 40 else "Low"
            
            insights = {
                "event_details": {
                    "id": event.id,
                    "title": event.title,
                    "venue": event.venue,
                    "city": event.city,
                    "date": event.event_date.isoformat(),
                    "category": event.category,
                    "expected_attendance": attendance
                },
                "opportunity_analysis": {
                    "opportunity_score": round(opportunity_score, 1),
                    "activation_potential": activation_potential,
                    "nearby_outlets": nearby_outlet_count,
                    "recommendation": self._get_opportunity_recommendation(opportunity_score)
                },
                "nearby_outlets": nearby_outlets,
                "strategic_insights": self._generate_strategic_insights(event, opportunity_score, nearby_outlets)
            }
            
            return insights
            
        except Exception as e:
            logger.error(f"Error getting event insights: {str(e)}")
            return {}
        finally:
            db.close()
    
    def _generate_strategic_insights(self, event: Event, opportunity_score: float, nearby_outlets: List[Dict[str, Any]]) -> List[str]:
        """Generate strategic insights for an event"""
        insights = []
        
        attendance = event.expected_attendance or 0
        
        if attendance >= 2000:
            insights.append("High-visibility event with significant brand exposure potential")
        
        if len(nearby_outlets) < 5:
            insights.append("Limited outlet presence - opportunity for market expansion")
        elif len(nearby_outlets) >= 10:
            insights.append("Strong outlet network - leverage existing partnerships")
        
        if event.category and "music" in event.category.lower():
            insights.append("Music event - ideal for premium brand positioning")
        
        if opportunity_score >= 80:
            insights.append("Exceptional opportunity - prioritize resource allocation")
        
        return insights
