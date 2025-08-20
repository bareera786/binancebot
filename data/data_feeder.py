import asyncio
import logging
import pandas as pd
from exchange.binance_api import BinanceAPI

class DataFeeder:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger('data_feeder')
        self.exchange = BinanceAPI(config)
        self.data_cache = {}
        
    async def initialize(self):
        """Initialize data feeder"""
        await self.exchange.initialize()
        self.logger.info("Data feeder initialized")
        
    async def get_historical_data(self, symbol, timeframe, limit=100):
        """Get historical data for a symbol"""
        if (symbol, timeframe) in self.data_cache:
            return self.data_cache[(symbol, timeframe)]
            
        data = await self.exchange.get_historical_data(symbol, timeframe, limit)
        self.data_cache[(symbol, timeframe)] = data
        return data
        
    async def get_real_time_data(self, symbol, timeframe):
        """Get real-time data for a symbol"""
        # This would typically use WebSocket connections
        # For now, we'll just return the latest historical data
        return await self.get_historical_data(symbol, timeframe, limit=1)
        
    async def close(self):
        """Close data feeder"""
        await self.exchange.close()
        self.logger.info("Data feeder closed")