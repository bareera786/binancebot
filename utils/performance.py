import time
import logging
from datetime import datetime, timedelta
import numpy as np

class PortfolioPerformance:
    def __init__(self):
        self.logger = logging.getLogger('performance')
        self.start_time = time.time()
        self.last_report_time = time.time()
        self.performance_data = {
            'total_trades': 0,
            'winning_trades': 0,
            'losing_trades': 0,
            'total_profit': 0.0,
            'max_drawdown': 0.0,
            'sharpe_ratio': 0.0,
            'sortino_ratio': 0.0,
            'volatility': 0.0
        }
        self.equity_curve = []
        self.total_value = 10000  # Starting with $10,000
        self.available_balance = 10000
        
    def update(self, positions):
        """Update performance metrics"""
        try:
            # Calculate current portfolio value
            active_positions = positions.get('active', {})
            closed_positions = positions.get('closed', [])
            
            # Update win/loss stats
            self.performance_data['total_trades'] = len(closed_positions)
            self.performance_data['winning_trades'] = sum(1 for pos in closed_positions if pos.get('profit_pct', 0) > 0)
            self.performance_data['losing_trades'] = self.performance_data['total_trades'] - self.performance_data['winning_trades']
            
            # Calculate total profit
            self.performance_data['total_profit'] = sum(pos.get('profit_pct', 0) for pos in closed_positions)
            
            # Update equity curve
            self.equity_curve.append(self.total_value)
            
            # Calculate drawdown
            if len(self.equity_curve) > 1:
                peak = max(self.equity_curve)
                current = self.equity_curve[-1]
                drawdown = (peak - current) / peak * 100
                self.performance_data['max_drawdown'] = max(self.performance_data['max_drawdown'], drawdown)
                
            # Calculate risk metrics (simplified)
            if len(self.equity_curve) > 10:
                returns = np.diff(self.equity_curve) / self.equity_curve[:-1]
                self.performance_data['volatility'] = np.std(returns) * np.sqrt(252)  # Annualized
                
                if np.mean(returns) != 0 and self.performance_data['volatility'] != 0:
                    self.performance_data['sharpe_ratio'] = np.mean(returns) / self.performance_data['volatility'] * np.sqrt(252)
                    
                    # Calculate Sortino ratio (only downside volatility)
                    downside_returns = returns[returns < 0]
                    if len(downside_returns) > 0:
                        downside_volatility = np.std(downside_returns) * np.sqrt(252)
                        if downside_volatility != 0:
                            self.performance_data['sortino_ratio'] = np.mean(returns) / downside_volatility * np.sqrt(252)
            
        except Exception as e:
            self.logger.error(f"Error updating performance: {e}")
        
    def get_metrics(self):
        """Return performance metrics as a dictionary"""
        return {
            'total_value': self.total_value,
            'available_balance': self.available_balance,
            'equity_curve': self.equity_curve[-100:],  # Last 100 points
            'max_drawdown': self.performance_data['max_drawdown'],
            'sharpe_ratio': self.performance_data['sharpe_ratio'],
            'sortino_ratio': self.performance_data['sortino_ratio'],
            'volatility': self.performance_data['volatility'],
            'total_trades': self.performance_data['total_trades'],
            'winning_trades': self.performance_data['winning_trades'],
            'losing_trades': self.performance_data['losing_trades'],
            'total_profit': self.performance_data['total_profit']
        }
        
    def generate_report(self):
        """Generate performance report"""
        report = f"""
=== PORTFOLIO PERFORMANCE REPORT ===
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Uptime: {self._format_uptime()}

Performance Metrics:
- Total Trades: {self.performance_data['total_trades']}
- Winning Trades: {self.performance_data['winning_trades']}
- Losing Trades: {self.performance_data['losing_trades']}
- Win Rate: {self._calculate_win_rate():.2f}%
- Total Profit: {self.performance_data['total_profit']:.2f}%
- Max Drawdown: {self.performance_data['max_drawdown']:.2f}%
- Sharpe Ratio: {self.performance_data['sharpe_ratio']:.2f}
- Sortino Ratio: {self.performance_data['sortino_ratio']:.2f}
- Volatility: {self.performance_data['volatility']:.2f}%

Current Portfolio Value: ${self.total_value:.2f}
Available Balance: ${self.available_balance:.2f}
        """
        return report
        
    def _calculate_win_rate(self):
        if self.performance_data['total_trades'] == 0:
            return 0
        return (self.performance_data['winning_trades'] / self.performance_data['total_trades']) * 100
        
    def _format_uptime(self):
        uptime = time.time() - self.start_time
        return str(timedelta(seconds=int(uptime)))
        
    def should_report(self):
        """Check if it's time to generate a report"""
        current_time = time.time()
        if current_time - self.last_report_time >= 3600:  # 1 hour
            self.last_report_time = current_time
            return True
        return False