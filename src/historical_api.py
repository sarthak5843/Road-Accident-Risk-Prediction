from flask import Blueprint, jsonify, request
import sqlite3
import os
import logging

# Set up logging
logger = logging.getLogger(__name__)

# Create Blueprint
historical_bp = Blueprint('historical', __name__)

@historical_bp.route('/api/historical/dashboard-data', methods=['GET'])
def get_dashboard_data():
    """Get comprehensive dashboard data for historical analytics"""
    try:
        lat = float(request.args.get('lat', 51.5074))
        lon = float(request.args.get('lon', -0.1278))
        radius = float(request.args.get('radius', 5))
        timeframe = int(request.args.get('timeframe', 365))
        
        # Generate sample data based on parameters
        import random
        from datetime import datetime, timedelta
        
        # Generate yearly trends
        yearly_trends = {
            'total_accidents': random.randint(800, 1500),
            'risk_score': round(random.uniform(1.5, 2.8), 2),
            'fatalities': random.randint(50, 200),
            'injuries': random.randint(500, 1200)
        }
        
        # Generate peak risk hours (hour, accident_count)
        peak_risk_hours = [(hour, random.randint(10, 80)) for hour in range(24)]
        peak_risk_hours.sort(key=lambda x: x[1], reverse=True)
        
        # Generate seasonal data
        seasonal_patterns = {
            'winter': round(random.uniform(1.8, 2.5), 2),
            'spring': round(random.uniform(1.5, 2.2), 2),
            'summer': round(random.uniform(2.0, 2.8), 2),
            'autumn': round(random.uniform(1.7, 2.4), 2)
        }
        
        # Generate weather impact data
        weather_impact = {
            'clear': {'accidents': random.randint(300, 500), 'risk_multiplier': 1.0},
            'rain': {'accidents': random.randint(200, 350), 'risk_multiplier': 1.4},
            'fog': {'accidents': random.randint(50, 120), 'risk_multiplier': 1.8},
            'snow': {'accidents': random.randint(20, 80), 'risk_multiplier': 2.2}
        }
        
        return jsonify({
            'success': True,
            'location': {'lat': lat, 'lon': lon},
            'radius_km': radius,
            'timeframe_days': timeframe,
            'yearly_trends': yearly_trends,
            'peak_risk_hours': peak_risk_hours,
            'seasonal_patterns': seasonal_patterns,
            'weather_impact': weather_impact,
            'generated_at': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error getting dashboard data: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@historical_bp.route('/api/historical/summary', methods=['GET'])
def get_historical_summary():
    """Get summary statistics for historical accidents"""
    try:
        # Try to connect to SQLite database if it exists
        db_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'accidents.db')
        if os.path.exists(db_path):
            try:
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                
                # Get total accidents and fatalities
                cursor.execute("SELECT COUNT(*), SUM(fatalities) FROM accidents")
                total_accidents, fatalities = cursor.fetchone()
                
                # Get monthly trends
                monthly_trends = [
                    {"month": month, "accidents": count} 
                    for month, count in cursor.execute(
                        """
                        SELECT strftime('%b', date) as month, COUNT(*) as count 
                        FROM accidents 
                        GROUP BY strftime('%m', date)
                        ORDER BY strftime('%m', date)
                        """
                    )
                ]
                
                # Get top locations
                top_locations = [
                    {"location": loc, "count": count} 
                    for loc, count in cursor.execute(
                        """
                        SELECT location, COUNT(*) as count 
                        FROM accidents 
                        GROUP BY location 
                        ORDER BY count DESC 
                        LIMIT 5
                        """
                    )
                ]
                
                # Get common causes
                common_causes = [
                    {"cause": cause, "percentage": pct} 
                    for cause, pct in cursor.execute(
                        """
                        SELECT cause, ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM accidents), 1) as pct 
                        FROM accident_causes 
                        GROUP BY cause 
                        ORDER BY pct DESC 
                        LIMIT 5
                        """
                    )
                ]
                
                conn.close()
                
                return jsonify({
                    "status": "success",
                    "data": {
                        "total_accidents": total_accidents or 0,
                        "fatalities": fatalities or 0,
                        "monthly_trends": monthly_trends,
                        "top_locations": top_locations,
                        "common_causes": common_causes,
                        "source": "database"
                    }
                })
                
            except Exception as db_error:
                logger.warning(f"Database query failed, using fallback data: {db_error}")
                
        # Fallback to sample data if database doesn't exist or query fails
        return jsonify({
            "status": "success",
            "data": {
                "total_accidents": 1250,
                "fatalities": 287,
                "monthly_trends": [
                    {"month": "Jan", "accidents": 120},
                    {"month": "Feb", "accidents": 95},
                    {"month": "Mar", "accidents": 110},
                    {"month": "Apr", "accidents": 130},
                    {"month": "May", "accidents": 150},
                    {"month": "Jun", "accidents": 140},
                    {"month": "Jul", "accidents": 125},
                    {"month": "Aug", "accidents": 135},
                    {"month": "Sep", "accidents": 120},
                    {"month": "Oct", "accidents": 110},
                    {"month": "Nov", "accidents": 95},
                    {"month": "Dec", "accidents": 100}
                ],
                "top_locations": [
                    {"location": "Bangalore", "count": 320},
                    {"location": "Mysore", "count": 185},
                    {"location": "Hubli", "count": 142},
                    {"location": "Mangalore", "count": 98},
                    {"location": "Gulbarga", "count": 76}
                ],
                "common_causes": [
                    {"cause": "Speeding", "percentage": 42},
                    {"cause": "Distracted Driving", "percentage": 28},
                    {"cause": "Drunk Driving", "percentage": 17},
                    {"cause": "Reckless Driving", "percentage": 8},
                    {"cause": "Vehicle Malfunction", "percentage": 5}
                ],
                "source": "fallback"
            }
        })
        
    except Exception as e:
        logger.error(f"Error in historical summary endpoint: {e}")
        return jsonify({"status": "error", "message": "Internal server error"}), 500
