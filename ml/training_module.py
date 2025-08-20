import logging
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib
import os
from datetime import datetime

class AutoTrainer:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger('training')
        self.model = None
        self.model_loaded = False
        self.model_type = "None"
        self.training_samples = 0
        self.model_accuracy = None
        self.last_training_time = None
        self.training_data = []
        
    async def initialize(self):
        """Initialize the training module"""
        try:
            await self.load_model()
            self.logger.info("Training module initialized")
        except Exception as e:
            self.logger.error(f"Failed to initialize training module: {e}")
            # Fallback to logistic regression
            self.model = LogisticRegression()
            self.model_type = "LogisticRegression (fallback)"
            self.logger.info("Using fallback logistic regression model")
    
    async def load_model(self):
        """Load existing model if available"""
        model_path = self.config.auto_training.get('model_path', 'model.pkl')
        try:
            if os.path.exists(model_path):
                self.model = joblib.load(model_path)
                self.model_loaded = True
                self.model_type = type(self.model).__name__
                self.logger.info(f"Model loaded: {self.model_type}")
            else:
                self.logger.info(f"Could not load model: {model_path}. Creating new model.")
                # Create a new model based on config
                model_type = self.config.auto_training.get('model_type', 'random_forest')
                if model_type == 'random_forest':
                    self.model = RandomForestClassifier(n_estimators=100)
                else:
                    self.model = LogisticRegression()
                self.model_type = type(self.model).__name__
        except Exception as e:
            self.logger.error(f"Failed to load model: {e}")
            # Fallback to logistic regression
            self.model = LogisticRegression()
            self.model_type = "LogisticRegression (fallback)"
            self.logger.info("Using fallback logistic regression model")
    
    async def collect_training_sample(self, market_data, indicators, signal, outcome, profit):
        """Collect training data from trades"""
        try:
            # Create feature vector
            features = self._extract_features(indicators)
            features['signal'] = signal
            features['outcome'] = outcome
            features['profit'] = profit
            features['timestamp'] = datetime.now().isoformat()
            
            self.training_data.append(features)
            self.training_samples = len(self.training_data)
            
        except Exception as e:
            self.logger.error(f"Error collecting training sample: {e}")
    
    def _extract_features(self, indicators):
        """Extract features from indicators for training"""
        features = {}
        try:
            # Add RSI if available
            if 'rsi' in indicators:
                features['rsi'] = indicators['rsi']
            
            # Add MACD if available
            if 'macd' in indicators:
                features['macd'] = indicators['macd']
                if 'macd_signal' in indicators:
                    features['macd_signal'] = indicators['macd_signal']
                if 'macd_histogram' in indicators:
                    features['macd_histogram'] = indicators['macd_histogram']
            
            # Add moving averages if available
            for key in indicators:
                if 'ma' in key.lower():
                    features[key] = indicators[key]
            
            # Add Bollinger Bands if available
            if 'bb_upper' in indicators:
                features['bb_upper'] = indicators['bb_upper']
            if 'bb_middle' in indicators:
                features['bb_middle'] = indicators['bb_middle']
            if 'bb_lower' in indicators:
                features['bb_lower'] = indicators['bb_lower']
            if 'bb_width' in indicators:
                features['bb_width'] = indicators['bb_width']
                
        except Exception as e:
            self.logger.error(f"Error extracting features: {e}")
        
        return features
    
    async def train_model(self):
        """Train the model with collected data"""
        if len(self.training_data) < 10:
            self.logger.info("Not enough training data yet")
            return
        
        try:
            # Convert to DataFrame
            df = pd.DataFrame(self.training_data)
            
            # Prepare features and labels
            X = df.drop(['outcome', 'profit', 'timestamp'], axis=1, errors='ignore')
            y = df['outcome']
            
            # Handle missing values
            X = X.fillna(0)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # Train model
            self.model.fit(X_train, y_train)
            
            # Evaluate model
            y_pred = self.model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            self.model_accuracy = accuracy
            
            # Save model
            model_path = self.config.auto_training.get('model_path', 'model.pkl')
            joblib.dump(self.model, model_path)
            
            self.last_training_time = datetime.now()
            self.model_loaded = True
            
            self.logger.info(f"Model trained with accuracy: {accuracy:.2f}")
            
        except Exception as e:
            self.logger.error(f"Error training model: {e}")