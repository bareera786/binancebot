import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta

class Backtester:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger('backtester')
        
    async def run_backtest(self, strategy, start_date, end_date, initial_capital=10000):
        """Run a backtest for a strategy"""
        self.logger.info(f"Running backtest from {start_date} to {end_date}")
        
        # Load historical data
        historical_data = await self.load_historical_data(start_date, end_date)
        
        # Initialize portfolio
        portfolio = {
            'cash': initial_capital,
            'positions': {},
            'value': initial_capital,
            'history': []
        }
        
        # Run strategy on historical data
        for timestamp, data in historical_data.items():
            signals = strategy.generate_signals(data)
            portfolio = await self.execute_signals(signals, portfolio, data)
            portfolio['value'] = self.calculate_portfolio_value(portfolio, data)
            portfolio['history'].append({
                'timestamp': timestamp,
                'value': portfolio['value'],
                'cash': portfolio['cash'],
                'positions': portfolio['positions'].copy()
            })
            
        return portfolio
        
    async def load_historical_data(self, start_date, end_date):
        """Load historical data for backtesting"""
        # This would load data from a database or CSV files
        # For now, return empty dict
        return {}
        
    async def execute_signals(self, signals, portfolio, market_data):
        """Execute trading signals in backtest"""
        # Implement signal execution logic
        return portfolio
        
    def calculate_portfolio_value(self, portfolio, market_data):
        """Calculate total portfolio value"""
        total_value = portfolio['cash']
        for symbol, quantity in portfolio['positions'].items():
            if symbol in market_data:
                total_value += quantity * market_data[symbol]['close']
        return total_value
        
    def generate_report(self, portfolio):
        """Generate backtest performance report"""
        initial_value = portfolio['history'][0]['value'] if portfolio['history'] else 0
        final_value = portfolio['history'][-1]['value'] if portfolio['history'] else 0
        
        return {
            'initial_value': initial_value,
            'final_value': final_value,
            'profit': final_value - initial_value,
            'return_pct': (final_value / initial_value - 1) * 100 if initial_value > 0 else 0,
            'max_drawdown': self.calculate_max_drawdown(portfolio['history']),
            'sharpe_ratio': self.calculate_sharpe_ratio(portfolio['history'])
        }
        
    def calculate_max_drawdown(self, history):
        """Calculate maximum drawdown"""
        if not history:
            return 0
            
        peak = history[0]['value']
        max_dd = 0
        
        for entry in history:
            if entry['value'] > peak:
                peak = entry['value']
            dd = (peak - entry['value']) / peak * 100
            if dd > max_dd:
                max_dd = dd
                
        return max_dd
        
    def calculate_sharpe_ratio(self, history):
        """Calculate Sharpe ratio"""
        if len(history) < 2:
            return 0
            
        returns = []
        for i in range(1, len(history)):
            returns.append((history[i]['value'] / history[i-1]['value'] - 1) * 100)
            
        if not returns:
            return 0
            
        avg_return = np.mean(returns)
        std_return = np.std(returns)
        
        return avg_return / std_return if std_return > 0 else 0