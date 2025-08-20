import asyncio
import logging
import time
from exchange.binance_api import BinanceAPI

class ExecutionEngine:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger('execution')
        self.exchange = BinanceAPI(config)
        self.running = False
        
    async def initialize(self):
        """Initialize execution engine"""
        await self.exchange.initialize()
        self.logger.info("Execution engine initialized")
        
    async def execute_trade(self, trade):
        """Execute a single trade"""
        try:
            if trade['direction'] == 'bullish':
                order = await self.exchange.place_order(
                    trade['symbol'],
                    'BUY',
                    trade['size']
                )
            elif trade['direction'] == 'bearish':
                order = await self.exchange.place_order(
                    trade['symbol'],
                    'SELL',
                    trade['size']
                )
            
            if order:
                # Create position object
                position = {
                    'symbol': trade['symbol'],
                    'direction': trade['direction'],
                    'size': trade['size'],
                    'entry_price': order.get('price', 0),
                    'entry_time': datetime.now().isoformat(),
                    'stop_loss': self.calculate_stop_loss(trade, order),
                    'take_profit': self.calculate_take_profit(trade, order),
                    'confidence': trade['confidence']
                }
                
                self.logger.info(f"Executed {trade['direction']} order for {trade['symbol']}: {trade['size']}")
                return position
                
        except Exception as e:
            self.logger.error(f"Trade execution failed for {trade['symbol']}: {e}")
            return None
    
    async def close_position(self, position):
        """Close an open position"""
        try:
            if position['direction'] == 'bullish':
                order = await self.exchange.place_order(
                    position['symbol'],
                    'SELL',
                    position['size']
                )
            elif position['direction'] == 'bearish':
                order = await self.exchange.place_order(
                    position['symbol'],
                    'BUY',
                    position['size']
                )
            
            if order:
                closed_position = position.copy()
                closed_position['exit_price'] = order.get('price', 0)
                closed_position['exit_time'] = datetime.now().isoformat()
                
                return closed_position
                
        except Exception as e:
            self.logger.error(f"Position close failed for {position['symbol']}: {e}")
            return None
    
    def calculate_stop_loss(self, trade, order):
        """Calculate stop loss price"""
        entry_price = order.get('price', 0)
        if trade['direction'] == 'bullish':
            return entry_price * (1 - self.config.risk_per_trade * 2)
        else:
            return entry_price * (1 + self.config.risk_per_trade * 2)
    
    def calculate_take_profit(self, trade, order):
        """Calculate take profit price"""
        entry_price = order.get('price', 0)
        if trade['direction'] == 'bullish':
            return entry_price * (1 + self.config.risk_per_trade * 3)
        else:
            return entry_price * (1 - self.config.risk_per_trade * 3)
    
    async def close(self):
        """Close execution engine"""
        await self.exchange.close()
        self.logger.info("Execution engine closed")