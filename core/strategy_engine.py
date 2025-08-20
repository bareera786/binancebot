import logging
import numpy as np

class StrategyEngine:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger('strategy')
        self.strategies = self.load_strategies()
        
    def load_strategies(self):
        """Load trading strategies"""
        return {
            'trend_following': self.trend_following,
            'mean_reversion': self.mean_reversion,
            'breakout': self.breakout,
            'ml_driven': self.ml_driven
        }
    
    async def evaluate_opportunities(self, opportunities):
        """Evaluate trading opportunities using multiple strategies"""
        signals = {}
        
        for coin, coin_opportunities in opportunities.items():
            if not coin_opportunities:
                continue
                
            best_opportunity = coin_opportunities[0]  # Top ranked opportunity
            signals[coin] = {}
            
            # Apply all strategies
            for name, strategy in self.strategies.items():
                try:
                    signals[coin][name] = strategy(best_opportunity)
                except Exception as e:
                    self.logger.error(f"Strategy {name} failed for {coin}: {e}")
                    signals[coin][name] = {'direction': 'neutral', 'confidence': 0.5}
                
            # Generate consensus signal
            signals[coin]['consensus'] = self.consensus_signal(signals[coin])
            
        return signals
    
    def trend_following(self, opportunity):
        """Trend following strategy"""
        indicators = opportunity['indicators']
        price = opportunity['price']
        
        # Safely get indicators with defaults
        ema_20 = indicators.get('ema_20', price)
        ema_50 = indicators.get('ema_50', price)
        
        # Bullish if price above EMA20 and EMA20 > EMA50
        if price > ema_20 and ema_20 > ema_50:
            return {'direction': 'bullish', 'confidence': 0.7}
        # Bearish if price below EMA20 and EMA20 < EMA50
        elif price < ema_20 and ema_20 < ema_50:
            return {'direction': 'bearish', 'confidence': 0.7}
        
        return {'direction': 'neutral', 'confidence': 0.5}
    
    def mean_reversion(self, opportunity):
        """Mean reversion strategy"""
        indicators = opportunity['indicators']
        price = opportunity['price']
        
        # Safely get indicators with defaults
        rsi = indicators.get('rsi', 50)
        bollinger_upper = indicators.get('bollinger_upper', price * 1.02)
        bollinger_lower = indicators.get('bollinger_lower', price * 0.98)
        
        # Bullish if RSI oversold and price below Bollinger lower band
        if rsi < self.config.strategy_config['rsi_oversold'] and price < bollinger_lower:
            return {'direction': 'bullish', 'confidence': 0.8}
        # Bearish if RSI overbought and price above Bollinger upper band
        elif rsi > self.config.strategy_config['rsi_overbought'] and price > bollinger_upper:
            return {'direction': 'bearish', 'confidence': 0.8}
            
        return {'direction': 'neutral', 'confidence': 0.5}
    
    def breakout(self, opportunity):
        """Breakout strategy"""
        indicators = opportunity['indicators']
        price = opportunity['price']
        volume = opportunity['volume']
        
        # Safely get indicators with defaults
        resistance = indicators.get('resistance', price * 1.02)
        support = indicators.get('support', price * 0.98)
        volume_ma = indicators.get('volume_ma', volume)
        
        # Bullish if price breaks above resistance with high volume
        if price > resistance and volume > volume_ma * self.config.strategy_config['volume_multiplier']:
            return {'direction': 'bullish', 'confidence': 0.9}
        # Bearish if price breaks below support with high volume
        elif price < support and volume > volume_ma * self.config.strategy_config['volume_multiplier']:
            return {'direction': 'bearish', 'confidence': 0.9}
            
        return {'direction': 'neutral', 'confidence': 0.5}
    
    def ml_driven(self, opportunity):
        """Machine learning driven strategy"""
        if not opportunity['prediction']:
            return {'direction': 'neutral', 'confidence': 0.5}
            
        return opportunity['prediction']
    
    def consensus_signal(self, strategy_signals):
        """Generate consensus signal from multiple strategies"""
        # Weighted average of signals
        bullish_score = 0
        bearish_score = 0
        total_weight = 0
        
        weights = {
            'trend_following': 1.0,
            'mean_reversion': 1.2,
            'breakout': 1.5,
            'ml_driven': 2.0
        }
        
        for strategy, signal in strategy_signals.items():
            weight = weights.get(strategy, 1.0)
            if signal['direction'] == 'bullish':
                bullish_score += signal['confidence'] * weight
            elif signal['direction'] == 'bearish':
                bearish_score += signal['confidence'] * weight
            total_weight += weight
        
        # Normalize scores
        if total_weight > 0:
            bullish_score /= total_weight
            bearish_score /= total_weight
            
        # Determine consensus
        if bullish_score > 0.6 and bullish_score > bearish_score:
            return {'direction': 'bullish', 'confidence': bullish_score}
        elif bearish_score > 0.6 and bearish_score > bullish_score:
            return {'direction': 'bearish', 'confidence': bearish_score}
        
        return {'direction': 'neutral', 'confidence': max(bullish_score, bearish_score)}