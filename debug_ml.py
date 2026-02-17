
import sys
import os
import pandas as pd
import numpy as np

# Adjust path to import backend modules
sys.path.append(os.path.abspath("backend"))

from backend.ml.ensemble_engine import EnsemblePredictor
from backend.utils.shared_features import create_features

def debug_inference():
    print("--- START DEBUG ---")
    
    # 1. Initialize Engine
    engine = EnsemblePredictor(model_dir="backend/models/")
    engine.load_models()
    
    if not engine.xgb_model:
        print("ERROR: XGB Model not loaded!")
        return

    # 2. Create Dummy Input
    raw_input = {
        "income": 50000, 
        "savings_balance": 10000, 
        "monthly_emi": 5000, 
        "credit_utilization": 0.3, 
        "days_past_due": 0, 
        "missed_payments": 0
    }
    df_raw = pd.DataFrame([raw_input])
    
    # 3. Create Features via Pipeline
    df_features = create_features(df_raw)
    print(f"Features Generated Columns: {df_features.columns.tolist()}")
    
    # 4. Try Prediction manually using the Engine (which now handles feature subsetting)
    try:
        print("Attempting Ensemble Prediction...")
        result = engine.predict(df_features)
        print(f"SUCCESS: Result = {result}")
    except Exception as e:
        print(f"FAIL: Ensemble Prediction Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_inference()
