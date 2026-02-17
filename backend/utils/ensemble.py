"""
Risk Decision Ensemble Utility
Handles weighted averaging of multiple model probabilities
and calculates confidence scores.
"""

import numpy as np
from scipy.stats import entropy

class RiskEnsemble:
    """
    Combines predictions from multiple models
    Weights: XGBoost (50%), Random Forest (30%), Logistic Regression (20%)
    """
    
    def __init__(self, xgb_model, rf_model, lr_model, scaler):
        self.xgb_model = xgb_model
        self.rf_model = rf_model
        self.lr_model = lr_model
        self.scaler = scaler
        self.weights = {
            'xgb': 0.5,
            'rf': 0.3,
            'lr': 0.2
        }
        
    def predict_weighted_probability(self, X_df):
        """
        Calculate weighted probability across ensemble
        """
        # 1. XGBoost Prob
        prob_xgb = self.xgb_model.predict_proba(X_df)[0][1]
        
        # 2. Random Forest Prob
        prob_rf = self.rf_model.predict_proba(X_df)[0][1]
        
        # 3. Logistic Regression (Needs scaling)
        X_scaled = self.scaler.transform(X_df)
        prob_lr = self.lr_model.predict_proba(X_scaled)[0][1]
        
        # Weighted Average
        final_prob = (
            self.weights['xgb'] * prob_xgb +
            self.weights['rf'] * prob_rf +
            self.weights['lr'] * prob_lr
        )
        
        # Individual scores for transparency
        scores = {
            'xgb_score': float(prob_xgb),
            'rf_score': float(prob_rf),
            'lr_score': float(prob_lr)
        }
        
        return float(final_prob), scores

    @staticmethod
    def calculate_confidence_score(probability):
        """
        Calculate confidence score based on prediction entropy
        Low entropy (near 0 or 1) = High confidence
        High entropy (near 0.5) = Low confidence
        Formula: 1 - entropy([p, 1-p]) / log(2)
        """
        if probability <= 0 or probability >= 1:
            return 1.0
            
        p_dist = [probability, 1 - probability]
        # Normalize entropy by log(2) so it's between 0 and 1
        ent = entropy(p_dist) / np.log(2)
        confidence = 1 - ent
        
        return float(confidence)

    @staticmethod
    def get_confidence_level(confidence):
        """Map confidence score to category"""
        if confidence > 0.8:
            return "HIGH"
        elif confidence > 0.5:
            return "MEDIUM"
        else:
            return "LOW"
