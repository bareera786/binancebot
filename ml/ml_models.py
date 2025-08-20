import joblib
import numpy as np
import logging
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from ml.training_module import AutoTrainer

class ModelManager:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger('ml')
        self.model_path = config.ml_model_path
        self.auto_trainer = AutoTrainer(config)
        self.model = self._load_model()
        self.scaler = StandardScaler()
        
    def _load_model(self):
        """Load ML model from file or use auto trainer"""
        try:
            # Try to load existing model
            model = joblib.load(self.model_path)
            self.logger.info(f"Loaded model from {self.model_path}")
            return model
        except Exception as e:
            self.logger.error(f"Failed to load model: {e}")
            
            # Initialize auto trainer which will create a new model
            self.auto_trainer.initialize()
            return self.auto_trainer.model
            
    def predict(self, market_data, indicators):
        """Make prediction using loaded model or auto trainer"""
        # Use auto trainer for prediction (it handles feature engineering)
        return self.auto_trainer.predict(market_data, indicators)
            
    def _create_fallback_model(self):
        """Create a fallback model"""
        model = LogisticRegression()
        # Dummy training
        X = np.random.rand(100, 6)
        y = np.random.randint(0, 3, 100)
        model.fit(X, y)
        return model