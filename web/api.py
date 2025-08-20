from flask import Blueprint, jsonify
from flask_cors import CORS

# Create API blueprint
api = Blueprint('api', __name__)
CORS(api)

@api.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'})

@api.route('/symbols')
def get_symbols():
    """Get available trading symbols"""
    # This would come from configuration
    return jsonify(['BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'SOLUSDT', 'ADAUSDT'])

@api.route('/performance')
def get_performance():
    """Get performance metrics"""
    # This would come from the portfolio manager
    return jsonify({
        'total_trades': 0,
        'win_rate': 0,
        'total_profit': 0,
        'sharpe_ratio': 0
    })

@api.route('/positions')
def get_positions():
    """Get current positions"""
    # This would come from the portfolio manager
    return jsonify([])

@api.route('/settings')
def get_settings():
    """Get current settings"""
    # This would come from configuration
    return jsonify({
        'max_positions': 5,
        'risk_per_trade': 0.01,
        'max_daily_loss': 0.05
    })