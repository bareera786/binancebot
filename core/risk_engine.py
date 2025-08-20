import logging
import numpy as np

class RiskEngine:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger('risk')
        self.portfolio_risk = 0
        self.daily_loss_limit = config.max_daily_loss
        self.position_sizing_methods = {
            'equal': self.equal_allocation,
            'volatility_weighted': self.volatility_weighted,
            'confidence_weighted': self.confidence_weighted
        }
        
    def assess_trades(self, signals, active_positions):
        """Assess trades with risk management"""
        approved_trades = []
        allocation_method = self.position_sizing_methods.get(
            self.config.allocation_strategy, 
            self.equal_allocation
        )
        
        # Calculate available capital per position
        available_capital = self.calculate_available_capital(active_positions)
        position_budget = available_capital / self.config.max_open_positions
        
        for coin, signal in signals.items():
            consensus = signal.get('consensus')
            if not consensus or consensus['direction'] == 'neutral':
                continue
                
            # Skip if already have position
            if coin in active_positions:
                continue
                
            # Calculate position size
            position_size = allocation_method(position_budget, consensus['confidence'])
            
            # Create trade
            trade = {
                'symbol': coin,
                'direction': consensus['direction'],
                'size': position_size,
                'confidence': consensus['confidence'],
                'timestamp': signal.get('timestamp', 0)
            }
            
            approved_trades.append(trade)
        
        # Sort by confidence descending
        return sorted(approved_trades, key=lambda x: x['confidence'], reverse=True)
    
    def calculate_available_capital(self, active_positions):
        """Calculate available capital for new positions"""
        # Placeholder - in real implementation, get from exchange
        total_capital = 10000  # $10,000
        allocated = sum(pos['size'] for pos in active_positions.values())
        return max(0, total_capital - allocated)
    
    def equal_allocation(self, position_budget, confidence):
        """Equal allocation position sizing"""
        return position_budget * min(confidence, 1.0)
    
    def volatility_weighted(self, position_budget, confidence):
        """Volatility-weighted position sizing"""
        # Placeholder - volatility would come from market data
        volatility = 0.05  # 5% volatility
        max_volatility = 0.1
        weight = 1 - (volatility / max_volatility)
        return position_budget * confidence * weight
    
    def confidence_weighted(self, position_budget, confidence):
        """Confidence-weighted position sizing"""
        return position_budget * confidence
    
    def calculate_stop_loss(self, entry_price, volatility, direction):
        """Calculate dynamic stop loss"""
        if direction == 'bullish':
            return entry_price * (1 - volatility * 1.5)
        else:
            return entry_price * (1 + volatility * 1.5)
    
    def calculate_take_profit(self, entry_price, volatility, direction):
        """Calculate dynamic take profit"""
        if direction == 'bullish':
            return entry_price * (1 + volatility * 3)
        else:
            return entry_price * (1 - volatility * 3)