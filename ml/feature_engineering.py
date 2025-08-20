import numpy as np
import pandas as pd
import logging
from typing import Dict, List, Any

class FeatureEngineer:
    def __init__(self):
        self.logger = logging.getLogger('feature_engineer')
        
    def extract_features(self, market_data: List[Dict], indicators: Dict) -> Dict:
        """Extract features from market data and indicators"""
        try:
            if not market_data or not indicators:
                return {}
                
            # Get the latest candle
            latest_candle = market_data[-1] if market_data else {}
            
            # Calculate additional features
            features = {
                # Price features
                'price': latest_candle.get('close', 0),
                'price_change': self.calculate_price_change(market_data),
                'price_volatility': self.calculate_volatility(market_data),
                
                # Volume features
                'volume': latest_candle.get('volume', 0),
                'volume_change': self.calculate_volume_change(market_data),
                'volume_ratio': indicators.get('volume_ma', 1),
                
                # Technical indicators
                'rsi': indicators.get('rsi', 50),
                'macd_hist': indicators.get('macd_hist', 0),
                'macd_signal': indicators.get('signal_line', 0),
                'bollinger_position': self.calculate_bollinger_position(
                    latest_candle.get('close', 0),
                    indicators.get('bollinger_upper', 0),
                    indicators.get('bollinger_lower', 0)
                ),
                'atr': indicators.get('atr', 0),
                'adx': indicators.get('adx', 25),
                
                # Trend features
                'trend_strength': self.calculate_trend_strength(indicators),
                'trend_direction': self.calculate_trend_direction(indicators),
                
                # Momentum features
                'momentum': self.calculate_momentum(market_data),
                'volatility_ratio': self.calculate_volatility_ratio(market_data),
                
                # Market regime features
                'market_regime': self.detect_market_regime(indicators),
            }
            
            return features
            
        except Exception as e:
            self.logger.error(f"Feature extraction error: {e}")
            return {}
    
    def calculate_price_change(self, market_data, period=5):
        """Calculate price change over period"""
        if len(market_data) < period:
            return 0
            
        current_price = market_data[-1]['close']
        past_price = market_data[-period]['close']
        
        return (current_price - past_price) / past_price
    
    def calculate_volume_change(self, market_data, period=5):
        """Calculate volume change over period"""
        if len(market_data) < period:
            return 0
            
        current_volume = market_data[-1]['volume']
        past_volume = market_data[-period]['volume']
        
        return (current_volume - past_volume) / past_volume if past_volume > 0 else 0
    
    def calculate_volatility(self, market_data, period=20):
        """Calculate price volatility"""
        if len(market_data) < period:
            return 0
            
        prices = [candle['close'] for candle in market_data[-period:]]
        returns = np.diff(prices) / prices[:-1]
        
        return np.std(returns) if len(returns) > 0 else 0
    
    def calculate_bollinger_position(self, price, upper_band, lower_band):
        """Calculate position within Bollinger Bands"""
        if upper_band == lower_band:
            return 0
            
        return (price - lower_band) / (upper_band - lower_band)
    
    def calculate_trend_strength(self, indicators):
        """Calculate overall trend strength"""
        adx = indicators.get('adx', 25)
        return adx / 100  # Normalize to 0-1 range
    
    def calculate_trend_direction(self, indicators):
        """Calculate trend direction (-1 for bearish, 1 for bullish)"""
        ema_20 = indicators.get('ema_20', 0)
        ema_50 = indicators.get('ema_50', 0)
        
        if ema_20 > ema_50:
            return 1  # Bullish
        elif ema_20 < ema_50:
            return -1  # Bearish
        else:
            return 0  # Neutral
    
    def calculate_momentum(self, market_data, period=14):
        """Calculate price momentum"""
        if len(market_data) < period:
            return 0
            
        current_price = market_data[-1]['close']
        past_price = market_data[-period]['close']
        
        return (current_price - past_price) / past_price
    
    def calculate_volatility_ratio(self, market_data, short_period=10, long_period=20):
        """Calculate volatility ratio (short-term vs long-term volatility)"""
        if len(market_data) < long_period:
            return 1
            
        short_vol = self.calculate_volatility(market_data, short_period)
        long_vol = self.calculate_volatility(market_data, long_period)
        
        return short_vol / long_vol if long_vol > 0 else 1
    
    def detect_market_regime(self, indicators):
        """Detect market regime (0: ranging, 1: trending, 2: volatile)"""
        adx = indicators.get('adx', 25)
        atr = indicators.get('atr', 0)
        price = indicators.get('sma_20', 0)
        
        if adx > 40:
            return 1  # Trending market
        elif atr > price * 0.03:
            return 2  # Volatile market
        else:
            return 0  # Ranging market