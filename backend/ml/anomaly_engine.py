
import pandas as pd
import numpy as np
import joblib
import os
from sklearn.ensemble import IsolationForest

class AnomalyDetector:
    """
    Detects anomalous financial behavior using Isolation Forest.
    Used for creating automatic SAR (Suspicious Activity Report) triggers.
    """
    
    def __init__(self, model_dir: str = "models/"):
        self.model_dir = model_dir
        self.model = None
        self.contamination = 0.05 # Top 5% are anomalies
        
    def load_model(self):
        """Loads trained IsolationForest model"""
        try:
            model_path = os.path.join(self.model_dir, "anomaly_isoforest.joblib")
            if os.path.exists(model_path):
                self.model = joblib.load(model_path)
                print(f"[Anomaly] Loaded IsolationForest from {model_path}")
            else:
                print(f"[Anomaly] Model not found, initializing untrained instance")
                # Initialize untrained for fallback (will need fit before reliable use, 
                # or we mock the score function if we don't have training data on startup)
                self.model = IsolationForest(contamination=self.contamination, random_state=42)
                # In a real scenario, we'd fail or train on dummy data. 
                # Here we'll handle the 'not fitted' error or just warn.
        except Exception as e:
            print(f"[Anomaly] Error loading model: {e}")

    def detect(self, features: pd.DataFrame) -> dict:
        """
        Returns anomaly status and anomaly score.
        Score: lower is more anomalous (standard IF output).
        For simpler API, we invert or normalize it: 0 (normal) to 1 (highly anomalous).
        """
        result = {
            'is_anomaly': False,
            'anomaly_score': 0.0,
            'severity': 'LOW'
        }
        
        # Defensive Check: If model not loaded or not fitted, use heuristic
        if self.model is None or not hasattr(self.model, "estimators_"):
            # Mock response if not fitted (demo mode)
            score, is_anom = self._heuristic_anomaly(features)
            return {
                'is_anomaly': is_anom,
                'anomaly_score': score,
                'severity': 'HIGH' if is_anom else 'LOW'
            }
            
        try:
            # Real Prediction
            # decision_function returns negative for anomaly, positive for normal
            raw_score = self.model.decision_function(features)[0]
            pred = self.model.predict(features)[0] # -1 for anomaly, 1 for normal
            
            # Normalize raw_score to 0-1 range roughly
            # IF scores usually range -0.5 to 0.5 approx
            norm_score = 0.5 - raw_score
            norm_score = max(0.0, min(1.0, norm_score)) # Clip
            
            result['is_anomaly'] = (pred == -1)
            result['anomaly_score'] = round(norm_score, 4)
            result['severity'] = 'HIGH' if result['is_anomaly'] else 'LOW'
            
        except Exception as e:
            print(f"[Anomaly] Detection failed: {e}")
            
        return result

    def _heuristic_anomaly(self, features: pd.DataFrame):
        """Fallback heuristic if model not trained"""
        # Example logic: combined high values in specific columns
        ft = features.iloc[0]
        score = 0.0
        
        if ft.get('salary_delay_days', 0) > 20: score += 0.4
        if ft.get('savings_drawdown_percent', 0) > 0.8: score += 0.4
        if ft.get('transaction_spike_ratio', 0) > 3.0: score += 0.3
        
        is_anom = score > 0.6
        return min(1.0, score), is_anom
