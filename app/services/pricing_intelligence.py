"""
Pricing Intelligence Service for DRAFT Platform
Analyzes pricing data and detects anomalies
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import logging
from sqlalchemy import func
from app.core.config import settings
from app.core.database import SessionLocal, Outlet, PricingData

logger = logging.getLogger(__name__)

class PricingIntelligence:
    """Pricing analysis and anomaly detection service"""
    
    def __init__(self):
        self.corona_range = settings.CORONA_PRICE_RANGE
        self.hoegaarden_range = settings.HOEGAARDEN_PRICE_RANGE
        self.anomaly_threshold = settings.ANOMALY_THRESHOLD
    
    def detect_pricing_anomalies(self, city: Optional[str] = None) -> List[Dict[str, Any]]:
        """Detect pricing anomalies across all outlets or for a specific city"""
        db = SessionLocal()
        try:
            # Get pricing data with outlet information
            query = db.query(
                PricingData, Outlet.name, Outlet.city, Outlet.address
            ).join(Outlet, PricingData.outlet_id == Outlet.id)
            
            if city:
                query = query.filter(Outlet.city == city)
            
            results = query.all()
            
            if not results:
                return []
            
            # Convert to DataFrame for analysis
            df = pd.DataFrame([
                {
                    'outlet_id': result[0].outlet_id,
                    'outlet_name': result[1],
                    'city': result[2],
                    'address': result[3],
                    'brand': result[0].brand,
                    'price': result[0].price,
                    'source_platform': result[0].source_platform,
                    'scraped_at': result[0].scraped_at
                }
                for result in results
            ])
            
            anomalies = []
            
            # Analyze each brand separately
            for brand in ['corona', 'hoegaarden']:
                brand_data = df[df['brand'] == brand]
                
                if len(brand_data) == 0:
                    continue
                
                # Calculate regional statistics
                regional_stats = self._calculate_regional_stats(brand_data, brand)
                
                # Detect anomalies
                brand_anomalies = self._detect_brand_anomalies(brand_data, regional_stats, brand)
                anomalies.extend(brand_anomalies)
            
            return anomalies
            
        except Exception as e:
            logger.error(f"Error detecting pricing anomalies: {str(e)}")
            return []
        finally:
            db.close()
    
    def _calculate_regional_stats(self, df: pd.DataFrame, brand: str) -> Dict[str, float]:
        """Calculate regional pricing statistics"""
        if brand == 'corona':
            expected_range = self.corona_range
        else:
            expected_range = self.hoegaarden_range
        
        stats = {
            'mean': df['price'].mean(),
            'median': df['price'].median(),
            'std': df['price'].std(),
            'min': df['price'].min(),
            'max': df['price'].max(),
            'expected_min': expected_range[0],
            'expected_max': expected_range[1],
            'expected_mean': (expected_range[0] + expected_range[1]) / 2
        }
        
        return stats
    
    def _detect_brand_anomalies(self, df: pd.DataFrame, stats: Dict[str, float], brand: str) -> List[Dict[str, Any]]:
        """Detect anomalies for a specific brand"""
        anomalies = []
        
        for _, row in df.iterrows():
            price = row['price']
            mean_price = stats['mean']
            expected_mean = stats['expected_mean']
            
            # Calculate deviation from regional mean
            deviation_from_mean = abs(price - mean_price) / mean_price
            
            # Calculate deviation from expected range
            if price < stats['expected_min']:
                deviation_type = 'underpriced'
                deviation_percent = ((stats['expected_min'] - price) / stats['expected_min']) * 100
            elif price > stats['expected_max']:
                deviation_type = 'overpriced'
                deviation_percent = ((price - stats['expected_max']) / stats['expected_max']) * 100
            else:
                deviation_type = 'normal'
                deviation_percent = 0
            
            # Check if it's an anomaly
            is_anomaly = (
                deviation_from_mean > self.anomaly_threshold or
                deviation_type != 'normal'
            )
            
            if is_anomaly:
                anomaly = {
                    'outlet_id': row['outlet_id'],
                    'outlet_name': row['outlet_name'],
                    'city': row['city'],
                    'address': row['address'],
                    'brand': brand,
                    'current_price': price,
                    'regional_mean': round(mean_price, 2),
                    'expected_range': f"{stats['expected_min']}-{stats['expected_max']}",
                    'deviation_type': deviation_type,
                    'deviation_percent': round(deviation_percent, 1),
                    'deviation_from_mean': round(deviation_from_mean * 100, 1),
                    'source_platform': row['source_platform'],
                    'scraped_at': row['scraped_at'].isoformat(),
                    'severity': self._calculate_severity(deviation_percent, deviation_from_mean)
                }
                anomalies.append(anomaly)
        
        return anomalies
    
    def _calculate_severity(self, deviation_percent: float, deviation_from_mean: float) -> str:
        """Calculate anomaly severity"""
        if deviation_percent > 50 or deviation_from_mean > 0.5:
            return 'high'
        elif deviation_percent > 25 or deviation_from_mean > 0.3:
            return 'medium'
        else:
            return 'low'
    
    def get_pricing_trends(self, city: Optional[str] = None, days: int = 30) -> Dict[str, Any]:
        """Get pricing trends over time"""
        db = SessionLocal()
        try:
            # Get recent pricing data
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            query = db.query(
                PricingData.brand,
                PricingData.price,
                PricingData.scraped_at,
                Outlet.city
            ).join(Outlet, PricingData.outlet_id == Outlet.id).filter(
                PricingData.scraped_at >= cutoff_date
            )
            
            if city:
                query = query.filter(Outlet.city == city)
            
            results = query.all()
            
            if not results:
                return {}
            
            # Convert to DataFrame
            df = pd.DataFrame([
                {
                    'brand': result[0],
                    'price': result[1],
                    'scraped_at': result[2],
                    'city': result[3]
                }
                for result in results
            ])
            
            # Group by brand and date
            df['date'] = pd.to_datetime(df['scraped_at']).dt.date
            trends = {}
            
            for brand in ['corona', 'hoegaarden']:
                brand_data = df[df['brand'] == brand]
                if len(brand_data) > 0:
                    daily_avg = brand_data.groupby('date')['price'].mean().reset_index()
                    trends[brand] = {
                        'daily_averages': daily_avg.to_dict('records'),
                        'trend_direction': self._calculate_trend_direction(daily_avg['price']),
                        'price_volatility': daily_avg['price'].std()
                    }
            
            return trends
            
        except Exception as e:
            logger.error(f"Error getting pricing trends: {str(e)}")
            return {}
        finally:
            db.close()
    
    def _calculate_trend_direction(self, prices: pd.Series) -> str:
        """Calculate price trend direction"""
        if len(prices) < 2:
            return 'stable'
        
        # Simple linear regression slope
        x = np.arange(len(prices))
        slope = np.polyfit(x, prices, 1)[0]
        
        if slope > 0.5:
            return 'increasing'
        elif slope < -0.5:
            return 'decreasing'
        else:
            return 'stable'
    
    def get_competitive_analysis(self, city: str) -> Dict[str, Any]:
        """Get competitive pricing analysis for a city"""
        db = SessionLocal()
        try:
            # Get all pricing data for the city
            results = db.query(
                PricingData.brand,
                PricingData.price,
                Outlet.name,
                Outlet.rating
            ).join(Outlet, PricingData.outlet_id == Outlet.id).filter(
                Outlet.city == city
            ).all()
            
            if not results:
                return {}
            
            df = pd.DataFrame([
                {
                    'brand': result[0],
                    'price': result[1],
                    'outlet_name': result[2],
                    'rating': result[3]
                }
                for result in results
            ])
            
            analysis = {}
            
            for brand in ['corona', 'hoegaarden']:
                brand_data = df[df['brand'] == brand]
                if len(brand_data) > 0:
                    analysis[brand] = {
                        'price_range': {
                            'min': brand_data['price'].min(),
                            'max': brand_data['price'].max(),
                            'mean': brand_data['price'].mean(),
                            'median': brand_data['price'].median()
                        },
                        'outlet_count': len(brand_data),
                        'price_distribution': brand_data['price'].value_counts().to_dict(),
                        'top_outlets': brand_data.nlargest(5, 'rating')[['outlet_name', 'price', 'rating']].to_dict('records')
                    }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error getting competitive analysis: {str(e)}")
            return {}
        finally:
            db.close()
    
    def get_pricing_recommendations(self, outlet_id: int) -> Dict[str, Any]:
        """Get pricing recommendations for a specific outlet"""
        db = SessionLocal()
        try:
            # Get outlet's current pricing
            outlet_pricing = db.query(PricingData).filter(
                PricingData.outlet_id == outlet_id
            ).all()
            
            if not outlet_pricing:
                return {}
            
            outlet = db.query(Outlet).filter(Outlet.id == outlet_id).first()
            if not outlet:
                return {}
            
            # Get regional averages for comparison
            regional_pricing = db.query(
                PricingData.brand,
                func.avg(PricingData.price).label('avg_price'),
                func.std(PricingData.price).label('std_price')
            ).join(Outlet, PricingData.outlet_id == Outlet.id).filter(
                Outlet.city == outlet.city,
                PricingData.outlet_id != outlet_id
            ).group_by(PricingData.brand).all()
            
            regional_avg = {row.brand: {'avg': row.avg_price, 'std': row.std_price} for row in regional_pricing}
            
            recommendations = {}
            
            for pricing in outlet_pricing:
                brand = pricing.brand
                current_price = pricing.price
                
                if brand in regional_avg:
                    avg_price = regional_avg[brand]['avg']
                    std_price = regional_avg[brand]['std']
                    
                    # Calculate optimal price range
                    optimal_min = max(avg_price - std_price, 
                                    self.corona_range[0] if brand == 'corona' else self.hoegaarden_range[0])
                    optimal_max = min(avg_price + std_price,
                                    self.corona_range[1] if brand == 'corona' else self.hoegaarden_range[1])
                    
                    recommendations[brand] = {
                        'current_price': current_price,
                        'regional_average': round(avg_price, 2),
                        'optimal_range': f"{round(optimal_min, 2)} - {round(optimal_max, 2)}",
                        'recommended_price': round(avg_price, 2),
                        'price_adjustment': round(avg_price - current_price, 2),
                        'adjustment_percent': round(((avg_price - current_price) / current_price) * 100, 1)
                    }
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error getting pricing recommendations: {str(e)}")
            return {}
        finally:
            db.close()
