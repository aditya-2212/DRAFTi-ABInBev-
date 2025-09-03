"""
Queries API Routes for DRAFT Platform
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from app.services.ai_query import AIQueryService

router = APIRouter()

class QueryRequest(BaseModel):
    query: str
    user_context: Optional[Dict[str, Any]] = None

class QueryResponse(BaseModel):
    query: str
    response: Dict[str, Any]
    confidence: float
    processing_time: float
    timestamp: str

@router.post("/")
async def process_query(request: QueryRequest):
    """Process natural language query and return intelligent response"""
    try:
        ai_service = AIQueryService()
        
        # Process the query
        result = await ai_service.process_query(
            request.query, 
            request.user_context
        )
        
        return QueryResponse(
            query=result["query"],
            response=result["response"],
            confidence=result["confidence"],
            processing_time=result["processing_time"],
            timestamp=result["timestamp"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@router.get("/history")
async def get_query_history(limit: int = 10):
    """Get recent query history"""
    try:
        ai_service = AIQueryService()
        history = await ai_service.get_query_history(limit)
        
        return {
            "queries": history,
            "total_count": len(history)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching query history: {str(e)}")

@router.get("/popular")
async def get_popular_queries():
    """Get most popular query patterns"""
    try:
        ai_service = AIQueryService()
        popular_queries = await ai_service.get_popular_queries()
        
        return {
            "popular_queries": popular_queries
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching popular queries: {str(e)}")

@router.get("/examples")
async def get_query_examples():
    """Get example queries for users"""
    examples = [
        {
            "category": "Pricing Analysis",
            "examples": [
                "Show me Corona pricing anomalies in Guwahati",
                "What are the pricing trends for Hoegaarden in Shillong?",
                "Find overpriced outlets in Northeast India",
                "Compare pricing across different cities"
            ]
        },
        {
            "category": "Market Opportunities",
            "examples": [
                "Find new partnership opportunities in Imphal",
                "Show me high-rated venues without premium beer",
                "Identify potential new outlets in Aizawl",
                "Find venues with high footfall but no Corona"
            ]
        },
        {
            "category": "Event Intelligence",
            "examples": [
                "Show me upcoming events in Kohima",
                "Find high-attendance events for brand activation",
                "What events are happening near our outlets?",
                "Identify music festivals in Northeast India"
            ]
        },
        {
            "category": "Competitive Analysis",
            "examples": [
                "How does our pricing compare to competitors?",
                "Show me market share analysis by city",
                "Find competitive gaps in Itanagar",
                "Analyze brand penetration across cities"
            ]
        },
        {
            "category": "Strategic Insights",
            "examples": [
                "What are the top opportunities this month?",
                "Show me areas with low market coverage",
                "Find venues with pricing optimization potential",
                "Identify cities needing more attention"
            ]
        }
    ]
    
    return {
        "query_examples": examples,
        "total_categories": len(examples)
    }

@router.get("/suggestions")
async def get_query_suggestions(query: str):
    """Get query suggestions based on partial input"""
    try:
        # Simple suggestion logic based on query keywords
        query_lower = query.lower()
        suggestions = []
        
        if "price" in query_lower or "pricing" in query_lower:
            suggestions.extend([
                "Show me pricing anomalies in {city}",
                "What are the pricing trends for {brand}?",
                "Find overpriced outlets",
                "Compare pricing across cities"
            ])
        
        if "opportunity" in query_lower or "new" in query_lower:
            suggestions.extend([
                "Find new partnership opportunities in {city}",
                "Show me high-rated venues without premium beer",
                "Identify potential new outlets"
            ])
        
        if "event" in query_lower or "festival" in query_lower:
            suggestions.extend([
                "Show me upcoming events in {city}",
                "Find high-attendance events for brand activation",
                "What events are happening near our outlets?"
            ])
        
        if "competition" in query_lower or "market" in query_lower:
            suggestions.extend([
                "How does our pricing compare to competitors?",
                "Show me market share analysis by city",
                "Find competitive gaps"
            ])
        
        # If no specific suggestions, provide general ones
        if not suggestions:
            suggestions = [
                "Show me pricing anomalies in {city}",
                "Find new partnership opportunities",
                "What are the top opportunities this month?",
                "Show me market coverage by city"
            ]
        
        return {
            "query": query,
            "suggestions": suggestions[:5]  # Limit to 5 suggestions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating suggestions: {str(e)}")

@router.get("/stats")
async def get_query_stats():
    """Get query processing statistics"""
    try:
        # Mock statistics - in production, these would come from actual usage data
        stats = {
            "total_queries_processed": 1250,
            "average_processing_time": 2.3,
            "success_rate": 98.5,
            "most_popular_query_type": "pricing_analysis",
            "queries_by_category": {
                "pricing_analysis": 450,
                "market_opportunities": 320,
                "event_intelligence": 280,
                "competitive_analysis": 150,
                "strategic_insights": 50
            },
            "average_confidence_score": 0.87,
            "top_cities_queried": [
                "guwahati",
                "shillong", 
                "imphal",
                "aizawl",
                "kohima"
            ]
        }
        
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching query stats: {str(e)}")
