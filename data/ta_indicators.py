import numpy as np
import pandas as pd
import logging
from typing import List, Dict, Any

class TechnicalAnalyzer:
    def __init__(self):
        self.logger = logging.getLogger('ta')
        
    def analyze(self, data):
        """Calculate technical indicators for given candle data"""
        try:
            # Convert to DataFrame
            df = pd.DataFrame(data)
            
            # Ensure we have enough data
            if len(df) < 50:  # Minimum for all indicators
                self.logger.warning(f"Not enough data for indicators: {len(df)} < 50")
                return self._get_default_indicators(data)
            
            # Calculate indicators
            indicators = {
                'sma_20': self._sma(df, 20),
                'sma_50': self._sma(df, 50),
                'ema_12': self._ema(df, 12),
                'ema_26': self._ema(df, 26),
                'ema_20': self._ema(df, 20),  # Added missing EMA
                'ema_50': self._ema(df, 50),  # Added missing EMA
                'rsi': self._rsi(df, 14),
                'macd': self._macd(df),
                'bollinger': self._bollinger_bands(df, 20),
                'atr': self._atr(df, 14),
                'volume_ma': self._volume_ma(df, 20),
                'adx': self._adx(df, 14),
                'stochastic': self._stochastic(df, 14),
                'obv': self._obv(df),
                'vwap': self._vwap(df)
            }
            
            # Add MACD components
            indicators['macd_line'] = indicators['macd']['macd']
            indicators['signal_line'] = indicators['macd']['signal']
            indicators['macd_hist'] = indicators['macd']['histogram']
            
            # Add Bollinger components
            indicators['bollinger_upper'] = indicators['bollinger']['upper']
            indicators['bollinger_middle'] = indicators['bollinger']['middle']
            indicators['bollinger_lower'] = indicators['bollinger']['lower']
            
            # Add support/resistance levels
            indicators['support'] = self._calculate_support(df)
            indicators['resistance'] = self._calculate_resistance(df)
            
            return indicators
            
        except Exception as e:
            self.logger.error(f"Indicator calculation failed: {e}", exc_info=True)
            return self._get_default_indicators(data)
    
    def _get_default_indicators(self, data):
        """Return default indicators when calculation fails"""
        if not data:
            return {}
            
        last_close = data[-1]['close'] if data else 0
        return {
            'sma_20': last_close,
            'sma_50': last_close,
            'ema_12': last_close,
            'ema_26': last_close,
            'ema_20': last_close,
            'ema_50': last_close,
            'rsi': 50,
            'macd_line': 0,
            'signal_line': 0,
            'macd_hist': 0,
            'bollinger_upper': last_close * 1.02,
            'bollinger_middle': last_close,
            'bollinger_lower': last_close * 0.98,
            'atr': last_close * 0.01,
            'volume_ma': 0,
            'adx': 25,
            'stochastic_k': 50,
            'stochastic_d': 50,
            'obv': 0,
            'vwap': last_close,
            'support': last_close * 0.98,
            'resistance': last_close * 1.02
        }
    
    def _sma(self, df, period):
        try:
            return df['close'].rolling(window=period).mean().iloc[-1]
        except:
            return df['close'].iloc[-1] if len(df) > 0 else 0
    
    def _ema(self, df, period):
        try:
            return df['close'].ewm(span=period, adjust=False).mean().iloc[-1]
        except:
            return df['close'].iloc[-1] if len(df) > 0 else 0
    
    def _rsi(self, df, period):
        try:
            delta = df['close'].diff()
            gain = delta.where(delta > 0, 0)
            loss = -delta.where(delta < 0, 0)
            
            avg_gain = gain.rolling(window=period).mean()
            avg_loss = loss.rolling(window=period).mean()
            
            rs = avg_gain / avg_loss
            return 100 - (100 / (1 + rs)).iloc[-1]
        except:
            return 50
    
    def _macd(self, df):
        try:
            ema12 = df['close'].ewm(span=12, adjust=False).mean()
            ema26 = df['close'].ewm(span=26, adjust=False).mean()
            macd_line = ema12 - ema26
            signal_line = macd_line.ewm(span=9, adjust=False).mean()
            return {
                'macd': macd_line.iloc[-1],
                'signal': signal_line.iloc[-1],
                'histogram': (macd_line - signal_line).iloc[-1]
            }
        except:
            return {'macd': 0, 'signal': 0, 'histogram': 0}
    
    def _bollinger_bands(self, df, period):
        try:
            sma = df['close'].rolling(window=period).mean()
            std = df['close'].rolling(window=period).std()
            return {
                'upper': sma.iloc[-1] + (std.iloc[-1] * 2),
                'middle': sma.iloc[-1],
                'lower': sma.iloc[-1] - (std.iloc[-1] * 2)
            }
        except:
            price = df['close'].iloc[-1] if len(df) > 0 else 0
            return {'upper': price, 'middle': price, 'lower': price}
    
    def _atr(self, df, period):
        try:
            high_low = df['high'] - df['low']
            high_close = np.abs(df['high'] - df['close'].shift())
            low_close = np.abs(df['low'] - df['close'].shift())
            tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
            return tr.rolling(window=period).mean().iloc[-1]
        except:
            return 0
    
    def _volume_ma(self, df, period):
        try:
            return df['volume'].rolling(window=period).mean().iloc[-1]
        except:
            return 0
    
    def _adx(self, df, period):
        try:
            # Simplified ADX calculation
            up_move = df['high'].diff()
            down_move = df['low'].diff().abs()
            
            plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0)
            minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0)
            
            tr = self._atr(df, period) * period
            plus_di = 100 * (pd.Series(plus_dm).rolling(period).sum() / tr)
            minus_di = 100 * (pd.Series(minus_dm).rolling(period).sum() / tr)
            
            dx = 100 * np.abs((plus_di - minus_di) / (plus_di + minus_di))
            return dx.rolling(window=period).mean().iloc[-1]
        except:
            return 25
    
    def _stochastic(self, df, period):
        try:
            low_min = df['low'].rolling(window=period).min()
            high_max = df['high'].rolling(window=period).max()
            stoch = 100 * (df['close'] - low_min) / (high_max - low_min)
            return stoch.iloc[-1]
        except:
            return 50
    
    def _obv(self, df):
        try:
            obv = (np.sign(df['close'].diff()) * df['volume']).fillna(0).cumsum()
            return obv.iloc[-1]
        except:
            return 0
    
    def _vwap(self, df):
        try:
            vwap = (df['volume'] * (df['high'] + df['low'] + df['close']) / 3).cumsum() / df['volume'].cumsum()
            return vwap.iloc[-1]
        except:
            return df['close'].iloc[-1] if len(df) > 0 else 0
    
    def _calculate_support(self, df, lookback=20):
        try:
            return df['low'].rolling(window=lookback).min().iloc[-1]
        except:
            return df['close'].iloc[-1] * 0.98 if len(df) > 0 else 0
    
    def _calculate_resistance(self, df, lookback=20):
        try:
            return df['high'].rolling(window=lookback).max().iloc[-1]
        except:
            return df['close'].iloc[-1] * 1.02 if len(df) > 0 else 0
    
    def calculate_atr(self, highs, lows, closes):
        """Calculate Average True Range"""
        try:
            high_low = np.array(highs) - np.array(lows)
            high_close = np.abs(np.array(highs) - np.array(closes))
            low_close = np.abs(np.array(lows) - np.array(closes))
            tr = np.maximum(high_low, np.maximum(high_close, low_close))
            return np.mean(tr[-14:])  # 14-period ATR
        except:
            return 0.01  # Default 1% ATR