"""
Fraud Anomaly Score Service
Detects abnormal financial behavior patterns using IsolationForest
"""

import numpy as np
import pandas as pd
from typing import Dict
from utils.feature_pipeline import engineer_fraud_features

class FraudService:
    """
    Fraud anomaly detection using IsolationForest
    Trained on normal customers only (non-defaulters)
    """
    
    def __init__(self, model=None):
        """Initialize with model from registry"""
        self.model = model
        self.feature_columns = [
            'credit_utilization',
            'transaction_spike_ratio',
            'payment_irregularity_score',
            'income_to_emi_ratio',
            'sudden_balance_drop'
        ]
        
    def predict(self, customer_data: Dict[str, float]) -> Dict:
        """
        Predict fraud anomaly score
        
        Args:
            customer_data: dict of customer features
            
        Returns:
            dict with fraud_anomaly_score and fraud_risk_level
        """
        if self.model is None:
            return {
                'fraud_anomaly_score': 0.0,
                'fraud_risk_level': 'UNKNOWN',
                'error': 'Model not loaded'
            }
            
        # Engineer features
        features = engineer_fraud_features(customer_data)
        
        # Create feature vector
        X = pd.DataFrame([features])[self.feature_columns]
        
        # Predict (-1 for anomaly, 1 for normal)
        prediction = self.model.predict(X)[0]
        
        # Get anomaly score (decision function)
        # decision_function returns negative values for anomalies, positive for normal
        anomaly_score_raw = self.model.decision_function(X)[0]
        
        # Normalize to 0-1 (higher = more fraudulent)
        # IsolationForest decision_function: lower (more negative) means more anomalous
        # Standard sigmoid is 1/(1+exp(-x)). 
        # Here we want high score when anomaly_score_raw is low.
        # Adding a steeper coefficient (5.0) to increase sensitivity.
        fraud_score = 1 / (1 + np.exp(5.0 * (anomaly_score_raw + 0.05)))
        
        # Determine risk level
        if fraud_score > 0.7:
            risk_level = 'HIGH'
        elif fraud_score > 0.4:
            risk_level = 'MEDIUM'
        else:
            risk_level = 'LOW'
            
        return {
            'fraud_anomaly_score': float(fraud_score),
            'fraud_risk_level': risk_level,
            'is_anomaly': prediction == -1
        }
