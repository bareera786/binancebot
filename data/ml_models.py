import joblib
import numpy as np
import logging
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

class MarketPredictor:
    def __init__(self, model_path):
        self.logger = logging.getLogger('ml')
        self.model_path = model_path
        self.model = self._load_model()
        self.scaler = StandardScaler()
        
    def _load_model(self):
        """Load ML model from file"""
        try:
            return joblib.load(self.model_path)
        except Exception as e:
            self.logger.error(f"Failed to load model: {e}")
            self.logger.warning("Using fallback logistic regression model")
            return self._create_fallback_model()
            
    def _create_fallback_model(self):
        """Create a fallback model"""
        model = LogisticRegression()
        # Dummy training
        X = np.random.rand(100, 6)
        y = np.random.randint(0, 3, 100)
        model.fit(X, y)
        return model
            
    def predict(self, data, indicators):
        """Make prediction using loaded model"""
        if not self.model:
            return None
            
        try:
            # Prepare features
            features = self._prepare_features(data, indicators)
            
            # Make prediction
            prediction = self.model.predict(features)
            
            # Post-process prediction
            return self._interpret_prediction(prediction)
        except Exception as e:
            self.logger.error(f"Prediction failed: {e}")
            return None
            
    def _prepare_features(self, data, indicators):
        """Prepare features for ML model"""
        features = [
            data[-1]['close'],
            indicators.get('rsi', 50),
            indicators.get('macd_hist', 0),
            indicators.get('bollinger_upper', data[-1]['close']) - data[-1]['close'],
            data[-1]['close'] - indicators.get('bollinger_lower', data[-1]['close']),
            indicators.get('volume_ma', 0)
        ]
        return np.array([features])
            
    def _interpret_prediction(self, prediction):
        """Interpret model prediction to trading signals"""
        try:
            # Classification model
            if prediction.shape[0] == 1:
                class_idx = prediction[0]
                return {
                    'direction': ['bearish', 'neutral', 'bullish'][class_idx],
                    'confidence': 0.7  # Fixed confidence for fallback
                }
            # Regression model
            else:
                return {'price_prediction': float(prediction[0])}
        except:
            return {'direction': 'neutral', 'confidence': 0.5}