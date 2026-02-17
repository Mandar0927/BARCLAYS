
import pandas as pd
import numpy as np
from typing import Dict, Optional, List, Any
import config
from utils.shared_features import create_features

class DelinquencyService:
    """
    Wrapper for Dynamic Delinquency Pipeline
    Uses unified feature engineering and now supports EnsemblePredictor.
    """
    
    def __init__(self, ensemble_models: Dict = None, feature_stats: Dict = None, calibrated_model=None, optimal_threshold=0.5, ensemble_predictor=None):
        """
        Initialize with pipeline and feature definitions.
        Arguments:
            ensemble_models: Dictionary containing legacy sklearn pipeline or model refs
            ensemble_predictor: New EnsemblePredictor instance (preferred)
        """
        self.ensemble_predictor = ensemble_predictor
        
        # Legacy support
        self.pipeline = None
        self.feature_columns = None
        
        if ensemble_models:
            self.pipeline = ensemble_models.get('delinquency_pipeline')
            self.feature_columns = ensemble_models.get('feature_columns')
            if not self.pipeline:
                 self.pipeline = ensemble_models.get('xgb') 
                 
        self.feature_stats = feature_stats
        self.optimal_threshold = optimal_threshold
        
    def build_delinquency_features(self, raw_input: Dict[str, float], fraud_score: Optional[float] = None) -> pd.DataFrame:
        """Legacy wrapper for compatibility."""
        df = pd.DataFrame([raw_input])
        if fraud_score is not None:
            df['fraud_score'] = fraud_score
        return create_features(df)

    def predict(self, customer_features: Dict[str, float], fraud_score: Optional[float] = None, fast_mode: bool = False) -> Dict:
        """
        Predict risk using EnsemblePredictor (if available) or legacy pipeline.
        """
        try:
            # 1. Feature Engineering
            input_df = pd.DataFrame([customer_features])
            df_features = create_features(input_df)
            
            # 2. Add structural missing columns for model compatibility if needed
            # (EnsemblePredictor handles this internally usually, but good to be safe)
            # If using legacy pipeline, strictly enforce columns
            X = df_features
            
            if self.pipeline and self.feature_columns:
                 for col in self.feature_columns:
                    if col not in df_features.columns:
                        df_features[col] = 0.0
                 X_legacy = df_features[self.feature_columns]
            else:
                 X_legacy = df_features.select_dtypes(include=[np.number])

            # 3. Predict using Ensemble (Preferred)
            if self.ensemble_predictor:
                # Ensemble predictor handles multiple models
                # We pass the full feature set, it selects what it needs
                ensemble_res = self.ensemble_predictor.predict(df_features)
                prob = ensemble_res['final_score']
                ensemble_breakdown = ensemble_res['individual_scores']
                confidence_score = ensemble_res['confidence_score']
            
            # 4. Fallback to Legacy Pipeline
            elif self.pipeline:
                prob = self.pipeline.predict_proba(X_legacy)[:, 1][0]
                ensemble_breakdown = {'LegacyPipeline': prob}
                confidence_score = abs(prob - 0.5) * 2.0 # Heuristic
            
            else:
                return {'delinquency_score': 0.0, 'error': 'No model loaded'}

            # 5. Determine Confidence Level
            confidence_level = 'HIGH' if confidence_score > 0.8 else 'MEDIUM' if confidence_score > 0.5 else 'LOW'

            # 6. Intervention Logic (Requested)
            if prob > 0.3:
                intervention = "Immediate Credit Review"
            elif prob > 0.1:
                intervention = "Proactive Customer Engagement"
            else:
                intervention = "No Action Required"
            
            return {
                'delinquency_score': float(prob),
                'confidence_score': float(confidence_score),
                'confidence_level': confidence_level,
                'ensemble_breakdown': ensemble_breakdown,
                'intervention': intervention,
                'drift_report': {}, # Handled by app.py via DriftDetector
                'top_risk_drivers': [] # Handled by app.py via Explainer
            }
            
        except Exception as e:
            print(f"[ERROR] Delinquency prediction failed: {e}")
            import traceback
            traceback.print_exc()
            return {
                'delinquency_score': 0.0,
                'error': str(e)
            }
