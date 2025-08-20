import os
from dotenv import load_dotenv
import json

class Config:
    def __init__(self):
        load_dotenv()
        
        # Core settings
        self.trading_enabled = True
        self.max_open_positions = int(os.getenv('MAX_OPEN_POSITIONS', 5))
        self.max_daily_loss = float(os.getenv('MAX_DAILY_LOSS', 0.05))
        self.risk_per_trade = float(os.getenv('RISK_PER_TRADE', 0.01))
        
        # Exchange configuration
        self.binance_api_key = os.getenv('BINANCE_API_KEY')
        self.binance_api_secret = os.getenv('BINANCE_API_SECRET')
        self.testnet = os.getenv('BINANCE_TESTNET', 'false').lower() == 'true'
        
        # Portfolio settings
        self.target_coins = json.loads(os.getenv('TARGET_COINS', '["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "ADAUSDT"]'))
        self.timeframes = json.loads(os.getenv('TIMEFRAMES', '["15m", "1h", "4h"]'))
        self.allocation_strategy = os.getenv('ALLOCATION_STRATEGY', 'volatility_weighted')
        
        # Strategy parameters
        self.strategy_config = {
            'rsi_overbought': int(os.getenv('RSI_OVERBOUGHT', 70)),
            'rsi_oversold': int(os.getenv('RSI_OVERSOLD', 30)),
            'macd_threshold': float(os.getenv('MACD_THRESHOLD', 0)),
            'volume_multiplier': float(os.getenv('VOLUME_MULTIPLIER', 1.5)),
            'max_volatility': float(os.getenv('MAX_VOLATILITY', 0.1))
        }
        
        # Machine learning
        self.ml_enabled = os.getenv('ML_ENABLED', 'true').lower() == 'true'
        self.ml_model_path = os.getenv('ML_MODEL_PATH', 'models/production_model.pkl')
        
        # Auto-training settings
        self.auto_training = {
            'enabled': os.getenv('AUTO_TRAINING', 'true').lower() == 'true',
            'min_samples': int(os.getenv('TRAINING_MIN_SAMPLES', 100)),
            'retrain_interval': int(os.getenv('RETRAIN_INTERVAL', 24)),  # hours
            'profit_threshold': float(os.getenv('PROFIT_THRESHOLD', 0.02))  # 2% profit
        }
        
        # Web interface
        self.web_enabled = os.getenv('WEB_ENABLED', 'true').lower() == 'true'
        self.web_host = os.getenv('WEB_HOST', '0.0.0.0')
        self.web_port = int(os.getenv('WEB_PORT', 8080))
        
        # Reporting
        self.performance_report_interval = int(os.getenv('REPORT_INTERVAL', 3600))
        
    def __str__(self):
        return (f"<Config: Positions={self.max_open_positions}, Coins={len(self.target_coins)}, "
                f"Timeframes={len(self.timeframes)}, ML={self.ml_enabled}, AutoTrain={self.auto_training['enabled']}>")