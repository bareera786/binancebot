import json
import datetime
import numpy as np

def format_price(price, precision=2):
    """Format price with specified precision"""
    return round(price, precision)

def format_percentage(value, precision=2):
    """Format percentage with specified precision"""
    return f"{round(value * 100, precision)}%"

def calculate_percentage_change(old_value, new_value):
    """Calculate percentage change between two values"""
    if old_value == 0:
        return 0
    return (new_value - old_value) / old_value

def timestamp_to_datetime(timestamp):
    """Convert timestamp to datetime object"""
    return datetime.datetime.fromtimestamp(timestamp / 1000)

def datetime_to_timestamp(dt):
    """Convert datetime object to timestamp"""
    return int(dt.timestamp() * 1000)

def safe_divide(numerator, denominator, default=0):
    """Safe division with default value for zero denominator"""
    return numerator / denominator if denominator != 0 else default

def normalize_weights(weights):
    """Normalize weights to sum to 1"""
    total = sum(weights)
    return [w / total for w in weights] if total != 0 else weights

def calculate_volatility(prices, window=20):
    """Calculate volatility as standard deviation of returns"""
    returns = np.diff(prices) / prices[:-1]
    return np.std(returns[-window:]) if len(returns) >= window else np.std(returns)

def save_to_json(data, filename):
    """Save data to JSON file"""
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)

def load_from_json(filename):
    """Load data from JSON file"""
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}