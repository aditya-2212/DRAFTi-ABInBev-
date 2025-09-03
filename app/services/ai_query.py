"""
AI Query Service for DRAFT Platform
Handles natural language queries and provides intelligent insights
"""

import openai
import json
import time
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime
from app.core.config import settings
from app.core.database import SessionLocal, UserQuery
from app.services.pricing_intelligence import PricingIntelligence
from app.services.data_collector import DataCollector

logger = logging.getLogger(__name__)

class AIQueryService:
    """AI-powered query processing service"""
    
    def __init__(self):
        self.openai_client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        self.pricing_intelligence = PricingIntelligence()
        self.data_collector = DataCollector()
        
        # Define query templates
        self.query_templates = {
            "pricing_anomaly": {
                "prompt": "Find pricing anomalies for {brand} in {city}. Current data shows average price of {avg_price} INR.",
                "context": "pricing_analysis"
            },
            "opportunity": {
                "prompt": "Identify new partnership opportunities in {city} for {brand} based on current market coverage.",
                "context": "market_opportunity"
            },
            "trend": {
                "prompt": "Analyze pricing trends for {brand} in {city} over the last {days} days.",
                "context": "trend_analysis"
            },
            "competitive": {
                "prompt": "Provide competitive analysis for {brand} in {city} compared to market standards.",
                "context": "competitive_intelligence"
            }
        }
    
    async def process_query(self, query_text: str, user_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process natural language query and return intelligent response"""
        start_time = time.time()
        
        try:
            # Extract query intent and parameters
            intent_analysis = self._analyze_query_intent(query_text)
            
            # Gather relevant data based on intent
            data_context = await self._gather_data_context(intent_analysis)
            
            # Generate AI response
            ai_response = await self._generate_ai_response(query_text, intent_analysis, data_context, user_context)
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Log the query
            await self._log_query(query_text, user_context, ai_response, processing_time)
            
            return {
                "query": query_text,
                "intent": intent_analysis,
                "response": ai_response,
                "data_sources": data_context.get("sources", []),
                "confidence": ai_response.get("confidence", 0.8),
                "processing_time": round(processing_time, 2),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            return {
                "error": str(e),
                "query": query_text,
                "response": "I apologize, but I encountered an error processing your query. Please try again."
            }
    
    def _analyze_query_intent(self, query_text: str) -> Dict[str, Any]:
        """Analyze the intent and extract parameters from the query"""
        query_lower = query_text.lower()
        
        intent = {
            "type": "general",
            "brands": [],
            "cities": [],
            "timeframe": None,
            "parameters": {}
        }
        
        # Extract brands
        if "corona" in query_lower:
            intent["brands"].append("corona")
        if "hoegaarden" in query_lower:
            intent["brands"].append("hoegaarden")
        
        # Extract cities
        cities = settings.TARGET_CITIES
        for city in cities:
            if city in query_lower:
                intent["cities"].append(city)
        
        # Determine query type
        if any(word in query_lower for word in ["price", "pricing", "cost", "expensive", "cheap"]):
            intent["type"] = "pricing"
        elif any(word in query_lower for word in ["opportunity", "new", "partnership", "venue"]):
            intent["type"] = "opportunity"
        elif any(word in query_lower for word in ["trend", "change", "increase", "decrease"]):
            intent["type"] = "trend"
        elif any(word in query_lower for word in ["competition", "competitive", "market"]):
            intent["type"] = "competitive"
        elif any(word in query_lower for word in ["anomaly", "unusual", "different"]):
            intent["type"] = "anomaly"
        
        # Extract timeframe
        if "week" in query_lower:
            intent["timeframe"] = 7
        elif "month" in query_lower:
            intent["timeframe"] = 30
        elif "quarter" in query_lower:
            intent["timeframe"] = 90
        
        return intent
    
    async def _gather_data_context(self, intent_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Gather relevant data based on query intent"""
        context = {
            "sources": [],
            "data": {},
            "summary": {}
        }
        
        try:
            if intent_analysis["type"] == "pricing":
                # Get pricing anomalies
                cities = intent_analysis.get("cities", settings.TARGET_CITIES[:1])
                for city in cities:
                    anomalies = self.pricing_intelligence.detect_pricing_anomalies(city)
                    context["data"][f"pricing_anomalies_{city}"] = anomalies
                    context["sources"].append(f"pricing_data_{city}")
                
                # Get pricing trends
                trends = self.pricing_intelligence.get_pricing_trends(
                    city=cities[0] if cities else None,
                    days=intent_analysis.get("timeframe", 30)
                )
                context["data"]["pricing_trends"] = trends
                context["sources"].append("trend_analysis")
                
            elif intent_analysis["type"] == "competitive":
                # Get competitive analysis
                cities = intent_analysis.get("cities", settings.TARGET_CITIES[:1])
                for city in cities:
                    analysis = self.pricing_intelligence.get_competitive_analysis(city)
                    context["data"][f"competitive_analysis_{city}"] = analysis
                    context["sources"].append(f"competitive_data_{city}")
                
            elif intent_analysis["type"] == "opportunity":
                # Get market coverage data
                stats = await self.data_collector.get_scraping_stats()
                context["data"]["market_coverage"] = stats
                context["sources"].append("market_coverage")
                
            # Add summary statistics
            context["summary"] = self._generate_summary_statistics(context["data"])
            
        except Exception as e:
            logger.error(f"Error gathering data context: {str(e)}")
        
        return context
    
    def _generate_summary_statistics(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate summary statistics from gathered data"""
        summary = {}
        
        try:
            # Count anomalies
            total_anomalies = 0
            for key, value in data.items():
                if "anomalies" in key and isinstance(value, list):
                    total_anomalies += len(value)
            
            summary["total_anomalies"] = total_anomalies
            
            # Count outlets
            total_outlets = 0
            for key, value in data.items():
                if "market_coverage" in key and isinstance(value, dict):
                    total_outlets = value.get("total_outlets", 0)
            
            summary["total_outlets"] = total_outlets
            
        except Exception as e:
            logger.error(f"Error generating summary statistics: {str(e)}")
        
        return summary
    
    async def _generate_ai_response(self, query_text: str, intent_analysis: Dict[str, Any], 
                                   data_context: Dict[str, Any], user_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate AI response using OpenAI"""
        
        # Create system prompt
        system_prompt = self._create_system_prompt(intent_analysis, user_context)
        
        # Create user prompt with data context
        user_prompt = self._create_user_prompt(query_text, data_context)
        
        try:
            response = self.openai_client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=settings.MAX_TOKENS,
                temperature=settings.TEMPERATURE
            )
            
            ai_response = response.choices[0].message.content
            
            # Parse structured response
            structured_response = self._parse_ai_response(ai_response, data_context)
            
            return structured_response
            
        except Exception as e:
            logger.error(f"Error generating AI response: {str(e)}")
            return {
                "insights": [{"type": "error", "message": "Unable to generate AI response"}],
                "confidence": 0.0
            }
    
    def _create_system_prompt(self, intent_analysis: Dict[str, Any], user_context: Optional[Dict[str, Any]] = None) -> str:
        """Create system prompt for AI"""
        prompt = f"""
You are DRAFT (Data-driven Regional Analytics & Field Trade Intelligence), an AI assistant for AB InBev's Northeast India operations.

Your role is to provide intelligent insights about Corona and Hoegaarden beer pricing, market opportunities, and competitive intelligence in Northeast India.

Context:
- Target cities: {', '.join(settings.TARGET_CITIES)}
- Target brands: {', '.join(settings.TARGET_BRANDS)}
- Query intent: {intent_analysis['type']}
- User role: {user_context.get('role', 'trade_manager') if user_context else 'trade_manager'}

Provide responses that are:
1. Actionable and specific
2. Data-driven with clear citations
3. Focused on business impact
4. Structured with clear recommendations

Format your response as JSON with the following structure:
{{
    "insights": [
        {{
            "type": "pricing_opportunity|market_opportunity|competitive_insight|trend_analysis",
            "title": "Brief title",
            "description": "Detailed description",
            "recommendation": "Specific action to take",
            "impact": "Expected business impact",
            "confidence": 0.85
        }}
    ],
    "summary": "Overall summary of findings",
    "next_steps": ["Action 1", "Action 2"],
    "confidence": 0.9
}}
"""
        return prompt
    
    def _create_user_prompt(self, query_text: str, data_context: Dict[str, Any]) -> str:
        """Create user prompt with data context"""
        prompt = f"""
User Query: "{query_text}"

Available Data Context:
{json.dumps(data_context, indent=2)}

Please analyze this data and provide intelligent insights based on the user's query.
"""
        return prompt
    
    def _parse_ai_response(self, ai_response: str, data_context: Dict[str, Any]) -> Dict[str, Any]:
        """Parse AI response into structured format"""
        try:
            # Try to parse as JSON
            parsed = json.loads(ai_response)
            return parsed
        except json.JSONDecodeError:
            # If not valid JSON, create structured response
            return {
                "insights": [
                    {
                        "type": "general_insight",
                        "title": "AI Analysis",
                        "description": ai_response,
                        "recommendation": "Review the provided analysis for actionable insights",
                        "impact": "Improved decision making",
                        "confidence": 0.7
                    }
                ],
                "summary": "AI-generated analysis provided",
                "next_steps": ["Review insights", "Take recommended actions"],
                "confidence": 0.7
            }
    
    async def _log_query(self, query_text: str, user_context: Optional[Dict[str, Any]], 
                        response: Dict[str, Any], processing_time: float) -> None:
        """Log user query for analytics"""
        db = SessionLocal()
        try:
            log_entry = UserQuery(
                query_text=query_text,
                user_context=user_context or {},
                response=response,
                confidence_score=response.get("confidence", 0.0),
                processing_time=processing_time
            )
            db.add(log_entry)
            db.commit()
        except Exception as e:
            logger.error(f"Error logging query: {str(e)}")
        finally:
            db.close()
    
    async def get_query_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent query history"""
        db = SessionLocal()
        try:
            recent_queries = db.query(UserQuery).order_by(
                UserQuery.created_at.desc()
            ).limit(limit).all()
            
            return [
                {
                    "id": query.id,
                    "query_text": query.query_text,
                    "user_context": query.user_context,
                    "confidence_score": query.confidence_score,
                    "processing_time": query.processing_time,
                    "created_at": query.created_at.isoformat()
                }
                for query in recent_queries
            ]
        finally:
            db.close()
    
    async def get_popular_queries(self) -> List[Dict[str, Any]]:
        """Get most popular query patterns"""
        # Mock implementation - in production, this would analyze query patterns
        return [
            {
                "query_pattern": "Show me Corona pricing anomalies in {city}",
                "frequency": 15,
                "last_used": "2025-09-03T05:30:00Z"
            },
            {
                "query_pattern": "Find new partnership opportunities in {city}",
                "frequency": 12,
                "last_used": "2025-09-03T04:45:00Z"
            },
            {
                "query_pattern": "Analyze pricing trends for {brand}",
                "frequency": 8,
                "last_used": "2025-09-03T03:20:00Z"
            }
        ]
