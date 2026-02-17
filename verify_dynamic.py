"""
Verification Script for Dynamic ML Pipeline
Ensures that different inputs produce different outputs.
"""
import sys
from pathlib import Path
import pandas as pd
import joblib

# Add project root and backend to path
sys.path.append(str(Path(__file__).parent))
sys.path.append(str(Path(__file__).parent / "backend"))

from backend.model_registry import model_registry
from backend.services.delinquency_service import DelinquencyService
from backend import config

def verify_dynamic_behavior():
    print("Loading models...")
    model_registry.load_all_models()
    
    # helper to get service
    ensemble_data = model_registry.get_delinquency_ensemble()
    # Ensure pipeline is passed (it might be under 'delinquency_pipeline' key now)
    # The registry .get_delinquency_ensemble() wraps legacy keys. 
    # Let's check if we need to update registry accessor or if we can access directly.
    
    # Access directly for verification to be sure
    pipeline = model_registry.delinquency_pipeline
    cols = model_registry.feature_columns
    
    if not pipeline:
        print("[ERROR] Pipeline not loaded!")
        return
        
    service = DelinquencyService(ensemble_models={
        'delinquency_pipeline': pipeline,
        'feature_columns': cols
    })
    
    # CASE 1: Low Risk (High Income, Low EMI, Low Util)
    input_low_risk = {
        'income': 100000.0,
        'monthly_emi': 5000.0,
        'monthly_expense': 20000.0,
        'credit_utilization': 0.1,
        'savings': 50000.0,
        'balance': 80000.0
    }
    
    # CASE 2: High Risk (Low Income, High EMI, High Util)
    input_high_risk = {
        'income': 30000.0,
        'monthly_emi': 20000.0, # High DTI
        'monthly_expense': 15000.0,
        'credit_utilization': 0.95,
        'savings': 100.0,
        'balance': 500.0
    }
    
    print("\n--- PREDICTION TEST ---")
    
    try:
        res1 = service.predict(input_low_risk)
        score1 = res1['delinquency_score']
        print(f"Input 1 (Low Risk): Score = {score1:.4f}")
        print(f"Debug Info: {res1.get('confidence_level')}")
        
        res2 = service.predict(input_high_risk)
        score2 = res2['delinquency_score']
        print(f"Input 2 (High Risk): Score = {score2:.4f}")
        print(f"Debug Info: {res2.get('confidence_level')}")
        
        # ASSERTION
        if abs(score1 - score2) < 0.01:
            print("\n[FAIL] Scores are identical! Static output detected.")
        else:
            print("\n[PASS] Scores are dynamic and different.")
            
        if score2 > score1:
            print("[PASS] High risk input has higher score.")
        else:
            print("[FAIL] Logic inversion? Low risk has higher score?")
            
    except Exception as e:
        print(f"[ERROR] Prediction failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    verify_dynamic_behavior()
