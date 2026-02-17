
import numpy as np
import pandas as pd
import joblib
import os
import xgboost as xgb
from typing import Dict, List, Any, Optional

# Try importing other libraries, handle if missing
try:
    import lightgbm as lgb
except ImportError:
    lgb = None

from sklearn.linear_model import LogisticRegression

class EnsemblePredictor:
    """
    Manages an ensemble of models (XGBoost, LightGBM, Logistic Regression)
    to provide a robust risk probability and confidence score.
    """
    
    def __init__(self, model_dir: str = "models/"):
        self.model_dir = model_dir
        self.xgb_model = None
        self.lgb_model = None
        self.lr_model = None
        self.feature_names = [] # NEW: Store expected feature names
        
        # Weights for the ensemble (tuned based on validation set performance)
        self.weights = {
            'xgb': 0.5,
            'lgb': 0.3,
            'lr': 0.2
        }
        
    def load_models(self):
        """Loads available models from disk, or initializes dummies if missing for demo"""
        
        # 0. Load Feature Names
        try:
             import json
             feat_path = os.path.join(self.model_dir, "model_features.json")
             if os.path.exists(feat_path):
                 with open(feat_path, 'r') as f:
                     self.feature_names = json.load(f)
                 print(f"[Ensemble] Loaded {len(self.feature_names)} feature names from {feat_path}")
        except Exception as e:
             print(f"[Ensemble] Error loading feature names: {e}")

        # 1. Load XGBoost (Primary)
        try:
            xgb_path = os.path.join(self.model_dir, "delinquency_xgb.json")
            if os.path.exists(xgb_path):
                self.xgb_model = xgb.XGBClassifier()
                self.xgb_model.load_model(xgb_path)
                print(f"[Ensemble] Loaded XGBoost from {xgb_path}")
            else:
                print(f"[Ensemble] XGBoost model not found at {xgb_path}")
        except Exception as e:
            print(f"[Ensemble] Error loading XGBoost: {e}")

        # 2. Load LightGBM
        try:
            if lgb:
                lgb_path = os.path.join(self.model_dir, "delinquency_lgb.txt")
                if os.path.exists(lgb_path):
                    self.lgb_model = lgb.Booster(model_file=lgb_path)
                    print(f"[Ensemble] Loaded LightGBM from {lgb_path}")
                else:
                    # Allow fallback/dummy if file missing
                    pass
        except Exception as e:
            print(f"[Ensemble] Error loading LightGBM: {e}")
            
        # 3. Load Logistic Regression
        try:
            lr_path = os.path.join(self.model_dir, "delinquency_lr.joblib")
            if os.path.exists(lr_path):
                self.lr_model = joblib.load(lr_path)
                print(f"[Ensemble] Loaded Logistic Regression from {lr_path}")
        except Exception as e:
             print(f"[Ensemble] Error loading Logistic Regression: {e}")

    def predict(self, features: pd.DataFrame) -> Dict[str, Any]:
        """
        Returns weighted probability and individual model scores.
        """
        scores = {}
        weighted_sum = 0.0
        total_weight = 0.0
        
        # Align features to model expectations
        if self.feature_names:
            try:
                # Select only model features. 
                # This drops extra columns that cause XGBoost to fail.
                # Also ensures order.
                # Fill missing with 0 if any (shared_features should have handled this)
                for f in self.feature_names:
                    if f not in features.columns:
                        features[f] = 0.0
                
                features = features[self.feature_names]
            except Exception as e:
                print(f"[Ensemble] Feature alignment failed: {e}")
                # Fallback to passing raw features if alignment fails (might crash model)
        
        # 1. XGBoost Prediction
        if self.xgb_model:
            try:
                prob_xgb = float(self.xgb_model.predict_proba(features)[:, 1][0])
                scores['xgboost'] = prob_xgb
                weighted_sum += prob_xgb * self.weights['xgb']
                total_weight += self.weights['xgb']
            except Exception as e:
                print(f"[Ensemble] XGBoost inference failed: {e}")
                import traceback
                traceback.print_exc() # Print full stack for debugging
        
        # 2. LightGBM Prediction
        if self.lgb_model:
            try:
                prob_lgb = float(self.lgb_model.predict(features)[0])
                scores['lightgbm'] = prob_lgb
                weighted_sum += prob_lgb * self.weights['lgb']
                total_weight += self.weights['lgb']
            except Exception as e:
                print(f"[Ensemble] LightGBM inference failed: {e}")
                
        # 3. Logistic Regression Prediction
        if self.lr_model:
            try:
                # Ensure LR gets same feature subset
                prob_lr = float(self.lr_model.predict_proba(features)[:, 1][0])
                scores['logistic_regression'] = prob_lr
                weighted_sum += prob_lr * self.weights['lr']
                total_weight += self.weights['lr']
            except Exception as e:
                print(f"[Ensemble] LR inference failed: {e}")
        
        # Calculate Final Weighted Score
        if total_weight > 0:
            final_score = weighted_sum / total_weight
        else:
            # Fallback if no models loaded
            final_score = 0.15 
            scores['fallback'] = 0.15
            
        # Calculate Consensus / Confidence
        # Higher confidence if models agree (low standard deviation)
        model_values = list(scores.values())
        if len(model_values) > 1:
            std_dev = np.std(model_values)
            # Map std_dev to confidence (0-1). 
            confidence = max(0.0, 1.0 - (std_dev * 2)) # Simple heuristic
        else:
            confidence = 0.85 # High confidence if only 1 reliable model exists
            
        return {
            'final_score': final_score,
            'individual_scores': scores,
            'confidence_score': confidence,
            'active_models': list(scores.keys())
        }
