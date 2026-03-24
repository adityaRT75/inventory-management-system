"""Analytics and demand prediction utilities"""
from typing import List, Dict, Tuple
import math
from datetime import datetime, timedelta


def predict_demand(sales_history: List[Dict], days_ahead: int = 30) -> Dict[str, float]:
    """Predict future demand based on sales history using simple linear regression"""
    if not sales_history or len(sales_history) < 2:
        return {
            "predicted_demand": 0,
            "trend": "insufficient_data",
            "confidence": 0
        }
    
    # Extract data points (days since first sale, quantity sold)
    first_date = datetime.strptime(sales_history[0]['date'], '%Y-%m-%d')
    data_points = []
    
    for record in sales_history:
        date = datetime.strptime(record['date'], '%Y-%m-%d')
        days_diff = (date - first_date).days
        order_count = record.get('order_count', 0)
        data_points.append((days_diff, order_count))
    
    # Calculate linear regression (y = mx + b)
    n = len(data_points)
    sum_x = sum(x for x, y in data_points)
    sum_y = sum(y for x, y in data_points)
    sum_xy = sum(x * y for x, y in data_points)
    sum_x2 = sum(x * x for x, y in data_points)
    
    # Calculate slope (m) and intercept (b)
    if n * sum_x2 - sum_x * sum_x == 0:
        m = 0
    else:
        m = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
    
    b = (sum_y - m * sum_x) / n
    
    # Predict for future days
    current_days = (datetime.now() - first_date).days
    future_days = current_days + days_ahead
    predicted_demand = max(0, m * future_days + b)
    
    # Determine trend
    if m > 0.1:
        trend = "increasing"
    elif m < -0.1:
        trend = "decreasing"
    else:
        trend = "stable"
    
    # Calculate simple confidence based on data points
    confidence = min(100, (n / 30) * 100)  # More data = higher confidence
    
    return {
        "predicted_demand": round(predicted_demand, 2),
        "trend": trend,
        "confidence": round(confidence, 2),
        "slope": round(m, 4),
        "intercept": round(b, 2)
    }


def calculate_reorder_point(avg_daily_sales: float, lead_time_days: int = 7,
                           safety_stock_multiplier: float = 1.5) -> int:
    """Calculate reorder point for inventory"""
    if avg_daily_sales <= 0:
        return 10  # Default minimum
    
    reorder_point = (avg_daily_sales * lead_time_days) * safety_stock_multiplier
    return max(10, math.ceil(reorder_point))


def analyze_product_performance(product_data: Dict, sales_data: List[Dict]) -> Dict:
    """Analyze product performance metrics"""
    total_sold = sum(sale.get('quantity', 0) for sale in sales_data)
    total_revenue = sum(sale.get('total_price', 0) for sale in sales_data)
    
    # Calculate turnover rate
    if product_data.get('quantity', 0) > 0:
        turnover_rate = total_sold / product_data['quantity']
    else:
        turnover_rate = 0
    
    # Calculate average sale value
    avg_sale_value = total_revenue / len(sales_data) if sales_data else 0
    
    return {
        "total_sold": total_sold,
        "total_revenue": round(total_revenue, 2),
        "turnover_rate": round(turnover_rate, 2),
        "avg_sale_value": round(avg_sale_value, 2)
    }


def get_sales_trends(sales_by_date: List[Dict]) -> Dict:
    """Calculate sales trends and statistics"""
    if not sales_by_date:
        return {
            "total_sales": 0,
            "avg_daily_sales": 0,
            "peak_day": None,
            "trend": "no_data"
        }
    
    total_sales = sum(day['total_sales'] for day in sales_by_date)
    avg_daily_sales = total_sales / len(sales_by_date)
    
    # Find peak day
    peak_day = max(sales_by_date, key=lambda x: x['total_sales'])
    
    # Calculate trend (compare first half vs second half)
    mid_point = len(sales_by_date) // 2
    first_half_avg = sum(d['total_sales'] for d in sales_by_date[:mid_point]) / mid_point if mid_point > 0 else 0
    second_half_avg = sum(d['total_sales'] for d in sales_by_date[mid_point:]) / (len(sales_by_date) - mid_point) if mid_point > 0 else 0
    
    if second_half_avg > first_half_avg * 1.1:
        trend = "growing"
    elif second_half_avg < first_half_avg * 0.9:
        trend = "declining"
    else:
        trend = "stable"
    
    return {
        "total_sales": round(total_sales, 2),
        "avg_daily_sales": round(avg_daily_sales, 2),
        "peak_day": peak_day['date'],
        "peak_sales": round(peak_day['total_sales'], 2),
        "trend": trend
    }
