import asyncio
import logging
import numpy as np
import pandas as pd
from exchange.binance_api import BinanceAPI
from data.ta_indicators import TechnicalAnalyzer
from data.ml_models import MarketPredictor

class MarketScanner:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger('scanner')
        self.exchange = BinanceAPI(config)
        self.ta = TechnicalAnalyzer()
        self.predictor = MarketPredictor(config.ml_model_path)
        self.coins = config.target_coins
        self.timeframes = config.timeframes
        self.market_data = {}
        
    async def initialize(self):
        """Initialize scanner"""
        await self.exchange.initialize()
        self.logger.info(f"Market scanner initialized for {len(self.coins)} coins")
        
    async def scan_market(self):
        """Scan the market for trading opportunities"""
        opportunities = {}
        
        # Get market data for all coins and timeframes
        await self.fetch_market_data()
        
        # Analyze each coin
        for coin in self.coins:
            coin_opportunities = []
            
            for timeframe in self.timeframes:
                try:
                    # Get data for this coin/timeframe
                    data = self.market_data.get(coin, {}).get(timeframe)
                    if not data or len(data) < 50:  # Need sufficient data
                        continue
                    
                    # Technical analysis
                    indicators = self.ta.analyze(data)
                    
                    # Machine learning prediction
                    prediction = self.predictor.predict(data, indicators) if self.config.ml_enabled else None
                    
                    # Volatility analysis
                    volatility = self.calculate_volatility(data)
                    
                    # Create opportunity object
                    opportunity = {
                        'symbol': coin,
                        'timeframe': timeframe,
                        'price': data[-1]['close'],
                        'indicators': indicators,
                        'prediction': prediction,
                        'volatility': volatility,
                        'volume': data[-1]['volume'],
                        'timestamp': data[-1]['timestamp']
                    }
                    
                    coin_opportunities.append(opportunity)
                except Exception as e:
                    self.logger.error(f"Scan error for {coin}/{timeframe}: {e}")
            
            # Rank opportunities by potential
            if coin_opportunities:
                opportunities[coin] = self.rank_opportunities(coin_opportunities)
        
        return opportunities
    
    async def fetch_market_data(self):
        """Fetch market data for all coins and timeframes"""
        tasks = []
        for coin in self.coins:
            for timeframe in self.timeframes:
                tasks.append(self.fetch_coin_data(coin, timeframe))
        
        await asyncio.gather(*tasks)
    
    async def fetch_coin_data(self, coin, timeframe):
        """Fetch data for a specific coin and timeframe"""
        try:
            data = await self.exchange.get_historical_data(coin, timeframe, limit=100)
            if coin not in self.market_data:
                self.market_data[coin] = {}
            self.market_data[coin][timeframe] = data
        except Exception as e:
            self.logger.error(f"Data fetch error for {coin}/{timeframe}: {e}")
    
    def calculate_volatility(self, data):
        """Calculate volatility as ATR"""
        closes = [d['close'] for d in data]
        highs = [d['high'] for d in data]
        lows = [d['low'] for d in data]
        return self.ta.calculate_atr(highs, lows, closes)
    
    def rank_opportunities(self, opportunities):
        """Rank opportunities by potential profitability"""
        # Score based on technicals, prediction, and volatility
        for opp in opportunities:
            score = 0
            
            # Bullish signals
            if opp['indicators']['rsi'] < 40:
                score += 2
            if opp['indicators']['macd_hist'] > 0:
                score += 1
            if opp['prediction'] and opp['prediction']['direction'] == 'bullish':
                score += 3
            
            # Volume confirmation
            if opp['volume'] > opp['indicators']['volume_ma'] * 1.5:
                score += 1
                
            # Volatility filter
            if opp['volatility'] < self.config.strategy_config['max_volatility']:
                score += 1
                
            opp['score'] = score
        
        # Sort by score descending
        return sorted(opportunities, key=lambda x: x['score'], reverse=True)