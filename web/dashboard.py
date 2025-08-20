from flask import Flask, render_template, jsonify, request
import threading
import logging
from datetime import datetime, timedelta

# Setup logging
logger = logging.getLogger('dashboard')

# Global references
portfolio_manager = None
training_manager = None
config = None

def create_dashboard(port_manager, train_manager, cfg):
    """Create and configure the dashboard"""
    global portfolio_manager, training_manager, config
    portfolio_manager = port_manager
    training_manager = train_manager
    config = cfg
    
    app = Flask(__name__)
    
    @app.route('/')
    def index():
        return render_template('dashboard.html')
    
    @app.route('/api/status')
    def api_status():
        if not portfolio_manager:
            return jsonify({'error': 'Portfolio manager not initialized'}), 503
        
        try:
            status = {
                'running': portfolio_manager.running,
                'active_positions': len(portfolio_manager.active_positions),
                'closed_positions': len(portfolio_manager.closed_positions),
                'last_updated': datetime.now().isoformat(),
                'symbols': config.target_coins
            }
            return jsonify(status)
        except Exception as e:
            logger.error(f"Error getting status: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/performance')
    def api_performance():
        if not portfolio_manager:
            return jsonify({'error': 'Portfolio manager not initialized'}), 503
        
        try:
            # Get performance data from portfolio manager
            performance_data = portfolio_manager.performance.get_metrics()
            
            # Calculate additional metrics
            total_profit = sum(pos.get('profit_pct', 0) for pos in portfolio_manager.closed_positions)
            winning_trades = sum(1 for pos in portfolio_manager.closed_positions if pos.get('profit_pct', 0) > 0)
            total_trades = len(portfolio_manager.closed_positions)
            win_rate = winning_trades / total_trades if total_trades > 0 else 0
            
            # Add to performance data
            performance_data.update({
                'total_profit_pct': total_profit,
                'win_rate': win_rate,
                'total_trades': total_trades,
                'winning_trades': winning_trades,
                'active_positions': len(portfolio_manager.active_positions)
            })
            
            return jsonify(performance_data)
        except Exception as e:
            logger.error(f"Error getting performance: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/positions')
    def api_positions():
        if not portfolio_manager:
            return jsonify({'error': 'Portfolio manager not initialized'}), 503
        
        try:
            # Format active positions
            active = []
            for symbol, position in portfolio_manager.active_positions.items():
                active.append({
                    'symbol': symbol,
                    'direction': position.get('direction', 'unknown'),
                    'entry_price': position.get('entry_price', 0),
                    'current_price': position.get('current_price', 0),
                    'quantity': position.get('quantity', 0),
                    'profit_pct': position.get('profit_pct', 0),
                    'entry_time': position.get('entry_time', ''),
                    'stop_loss': position.get('stop_loss', 0),
                    'take_profit': position.get('take_profit', 0)
                })
            
            # Format closed positions (last 20)
            closed = []
            for position in portfolio_manager.closed_positions[-20:]:
                closed.append({
                    'symbol': position.get('symbol', 'unknown'),
                    'direction': position.get('direction', 'unknown'),
                    'entry_price': position.get('entry_price', 0),
                    'exit_price': position.get('exit_price', 0),
                    'quantity': position.get('quantity', 0),
                    'profit_pct': position.get('profit_pct', 0),
                    'entry_time': position.get('entry_time', ''),
                    'exit_time': position.get('exit_time', ''),
                    'duration': position.get('duration', '')
                })
            
            return jsonify({
                'active': active,
                'closed': closed
            })
        except Exception as e:
            logger.error(f"Error getting positions: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/training')
    def api_training():
        if not training_manager:
            return jsonify({'error': 'Training manager not initialized'}), 503
        
        try:
            # Safely get attributes with defaults
            training_data = {
                'model_loaded': getattr(training_manager, 'model_loaded', False),
                'model_type': getattr(training_manager, 'model_type', 'None'),
                'training_samples': getattr(training_manager, 'training_samples', 0),
                'accuracy': getattr(training_manager, 'model_accuracy', None)
            }
            
            # Handle last_training_time safely
            last_training_time = getattr(training_manager, 'last_training_time', None)
            if last_training_time:
                training_data['last_training_time'] = last_training_time.isoformat()
                
                # Calculate next training time
                if hasattr(config, 'auto_training') and 'retrain_interval' in config.auto_training:
                    next_time = last_training_time + timedelta(hours=config.auto_training['retrain_interval'])
                    training_data['next_training_time'] = next_time.isoformat()
                else:
                    training_data['next_training_time'] = None
            else:
                training_data['last_training_time'] = None
                training_data['next_training_time'] = None
                
            return jsonify(training_data)
        except Exception as e:
            logger.error(f"Error getting training data: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/start', methods=['POST'])
    def api_start():
        if not portfolio_manager:
            return jsonify({'error': 'Portfolio manager not initialized'}), 503
        
        try:
            if not portfolio_manager.running:
                # Run in a separate thread to avoid blocking
                def run_bot():
                    import asyncio
                    asyncio.run(portfolio_manager.start())
                
                thread = threading.Thread(target=run_bot)
                thread.daemon = True
                thread.start()
                
                return jsonify({'status': 'starting'})
            else:
                return jsonify({'status': 'already_running'})
        except Exception as e:
            logger.error(f"Error starting bot: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/stop', methods=['POST'])
    def api_stop():
        if not portfolio_manager:
            return jsonify({'error': 'Portfolio manager not initialized'}), 503
        
        try:
            if portfolio_manager.running:
                # Run in a separate thread to avoid blocking
                def stop_bot():
                    import asyncio
                    asyncio.run(portfolio_manager.stop())
                
                thread = threading.Thread(target=stop_bot)
                thread.daemon = True
                thread.start()
                
                return jsonify({'status': 'stopping'})
            else:
                return jsonify({'status': 'already_stopped'})
        except Exception as e:
            logger.error(f"Error stopping bot: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/retrain', methods=['POST'])
    def api_retrain():
        if not training_manager:
            return jsonify({'error': 'Training manager not initialized'}), 503
        
        try:
            # Run in a separate thread to avoid blocking
            def train_model():
                import asyncio
                asyncio.run(training_manager.train_model())
            
            thread = threading.Thread(target=train_model)
            thread.daemon = True
            thread.start()
            
            return jsonify({'status': 'training_started'})
        except Exception as e:
            logger.error(f"Error starting training: {e}")
            return jsonify({'error': str(e)}), 500
    
    def run_server():
        """Run the web server"""
        app.run(
            host=config.web_host,
            port=config.web_port,
            debug=False,
            use_reloader=False
        )
    
    return run_server