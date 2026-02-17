"""
Model Registry
Centralized model loading and management
Loads all ML models once at startup and keeps them in memory
"""

import joblib
import json
from pathlib import Path
from typing import Optional, Dict, Any
import config
from datetime import datetime

class ModelRegistry:
    """Singleton registry for all ML models"""
    
    _instance = None
    _models_loaded = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._models_loaded:
            self.delinquency_model = None
            self.delinquency_rf = None
            self.delinquency_lr = None
            self.delinquency_scaler = None
            self.delinquency_pipeline = None # NEW
            self.feature_columns = None # NEW
            self.feature_stats = None
            self.fraud_model = None
            self.feature_names = None
            self.shap_explainer = None
            self.calibrated_stack = None
            self.optimal_threshold = 0.5
            self.master_model = None # MASTER PLAN
            self.master_feature_names = None # MASTER PLAN
            
    def load_all_models(self):
        """Load all models at application startup"""
        import time
        start_time = time.time()
        print("\n" + "="*60)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] MODEL REGISTRY: Loading all models...")
        print("="*60)
        
        # NEW: Load Dynamic Pipeline
        if config.DELINQUENCY_PIPELINE_PATH.exists():
            t0 = time.time()
            self.delinquency_pipeline = joblib.load(config.DELINQUENCY_PIPELINE_PATH)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [OK] Dynamic Pipeline loaded ({time.time()-t0:.2f}s): {config.DELINQUENCY_PIPELINE_PATH.name}")
            
        # NEW: Load Feature Columns
        if config.FEATURE_COLUMNS_PATH.exists():
            t0 = time.time()
            self.feature_columns = joblib.load(config.FEATURE_COLUMNS_PATH)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [OK] Dynamic Feature Columns loaded ({time.time()-t0:.2f}s): {len(self.feature_columns)} cols")
        
        # Load standard delinquency model (XGBoost) - Keeping for fallback or other services
        if config.DELINQUENCY_MODEL_PATH.exists():
            t0 = time.time()
            self.delinquency_model = joblib.load(config.DELINQUENCY_MODEL_PATH)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [OK] Delinquency model (XGB) loaded ({time.time()-t0:.2f}s): {config.DELINQUENCY_MODEL_PATH.name}")
        
        # Load Ensemble: Random Forest
        if config.DELINQUENCY_RF_PATH.exists():
            t0 = time.time()
            self.delinquency_rf = joblib.load(config.DELINQUENCY_RF_PATH)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [OK] Delinquency model (RF) loaded ({time.time()-t0:.2f}s): {config.DELINQUENCY_RF_PATH.name}")
            
        # Load Ensemble: Logistic Regression
        if config.DELINQUENCY_LR_PATH.exists():
            t0 = time.time()
            self.delinquency_lr = joblib.load(config.DELINQUENCY_LR_PATH)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [OK] Delinquency model (LR) loaded ({time.time()-t0:.2f}s): {config.DELINQUENCY_LR_PATH.name}")
            
        # Load Ensemble: Scaler
        if config.DELINQUENCY_SCALER_PATH.exists():
            t0 = time.time()
            self.delinquency_scaler = joblib.load(config.DELINQUENCY_SCALER_PATH)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [OK] Delinquency scaler loaded ({time.time()-t0:.2f}s): {config.DELINQUENCY_SCALER_PATH.name}")

        # ELITE UPGRADE: Load Calibrated Stack
        if config.CALIBRATED_STACK_PATH.exists():
            t0 = time.time()
            self.calibrated_stack = joblib.load(config.CALIBRATED_STACK_PATH)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [OK] Calibrated Stacked Ensemble loaded ({time.time()-t0:.2f}s): {config.CALIBRATED_STACK_PATH.name}")

        # ELITE UPGRADE: Load Optimal Threshold
        if config.OPTIMAL_THRESHOLD_PATH.exists():
            t0 = time.time()
            with open(config.OPTIMAL_THRESHOLD_PATH, 'r') as f:
                data = json.load(f)
                self.optimal_threshold = data.get('threshold', 0.5)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [OK] Optimal Risk Threshold loaded ({time.time()-t0:.2f}s): {self.optimal_threshold:.4f}")
            
        # Load Training Feature Stats
        if config.FEATURE_STATS_PATH.exists():
            t0 = time.time()
            with open(config.FEATURE_STATS_PATH, 'r') as f:
                self.feature_stats = json.load(f)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [OK] Training feature stats loaded ({time.time()-t0:.2f}s)")

        # Load fraud model
        if config.FRAUD_MODEL_PATH.exists():
            t0 = time.time()
            self.fraud_model = joblib.load(config.FRAUD_MODEL_PATH)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [OK] Fraud model loaded ({time.time()-t0:.2f}s): {config.FRAUD_MODEL_PATH.name}")
            
        # Load feature names
        if config.FEATURE_LIST_PATH.exists():
            t0 = time.time()
            with open(config.FEATURE_LIST_PATH, 'r') as f:
                self.feature_names = json.load(f)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [OK] Feature list loaded ({time.time()-t0:.2f}s): {len(self.feature_names)} features")

        # MASTER PLAN: Load Retrained Model
        if config.MASTER_MODEL_PATH.exists():
            t0 = time.time()
            self.master_model = joblib.load(config.MASTER_MODEL_PATH)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [OK] Master Delinquency Engine loaded ({time.time()-t0:.2f}s): {config.MASTER_MODEL_PATH.name}")

        if config.MASTER_FEATURE_PATH.exists():
            t0 = time.time()
            self.master_feature_names = joblib.load(config.MASTER_FEATURE_PATH)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] [OK] Master Feature List loaded ({time.time()-t0:.2f}s): {len(self.master_feature_names)} features")
            
        self._models_loaded = True
        print("="*60)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Models loaded successfully | Version: {config.MODEL_VERSION} | Total time: {time.time()-start_time:.2f}s")
        print("="*60 + "\n")
        
    def get_delinquency_ensemble(self):
        """Get all components for the delinquency ensemble"""
        return {
            'xgb': self.delinquency_model,
            'rf': self.delinquency_rf,
            'lr': self.delinquency_lr,
            'scaler': self.delinquency_scaler,
            'calibrated_stack': self.calibrated_stack,
            'optimal_threshold': self.optimal_threshold,
            # NEW: Dynamic Pipeline
            'delinquency_pipeline': self.delinquency_pipeline,
            'feature_columns': self.feature_columns
        }
        
    def get_delinquency_model(self):
        """Get standard delinquency model (XGB)"""
        return self.delinquency_model
        
    def get_fraud_model(self):
        return self.fraud_model
        
    def get_feature_names(self):
        return self.feature_names
        
    def get_master_model(self):
        return self.master_model
        
    def get_master_features(self):
        return self.master_feature_names
        
    def get_feature_stats(self):
        """Get training feature statistics for drift detection"""
        return self.feature_stats
        
    def is_loaded(self) -> bool:
        """Check if critical models are loaded"""
        return (
            self.delinquency_model is not None and
            self.fraud_model is not None and
            self.feature_names is not None
        )
        
    def get_status(self) -> Dict[str, Any]:
        """Get model loading status"""
        return {
            "delinquency_xgb_loaded": self.delinquency_model is not None,
            "delinquency_xgb_loaded": self.delinquency_model is not None,
            "delinquency_ensemble_ready": all([self.delinquency_rf, self.delinquency_lr, self.delinquency_scaler]),
            "elite_stack_ready": self.calibrated_stack is not None,
            "fraud_model_loaded": self.fraud_model is not None,
            "feature_stats_loaded": self.feature_stats is not None,
            "model_version": config.MODEL_VERSION
        }

# Global registry instance
model_registry = ModelRegistry()
