from abc import ABC, abstractmethod
import logging

class ExchangeInterface(ABC):
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger('exchange_interface')
        
    @abstractmethod
    async def initialize(self):
        """Initialize exchange connection"""
        pass
        
    @abstractmethod
    async def get_historical_data(self, symbol, timeframe, limit):
        """Get historical market data"""
        pass
        
    @abstractmethod
    async def place_order(self, symbol, side, quantity, order_type, price):
        """Place an order"""
        pass
        
    @abstractmethod
    async def get_balance(self, asset):
        """Get account balance"""
        pass
        
    @abstractmethod
    async def close(self):
        """Close exchange connection"""
        pass