import sys
import os
import pandas as pd
import numpy as np
import joblib
import json

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

try:
    from services.delinquency_service import DelinquencyService
    from utils.ensemble import RiskEnsemble
except ImportError:
    print("[ERROR] Could not import DelinquencyService. Make sure you are in the project root.")
    sys.exit(1)

def test_model_variance():
    print("\n" + "="*80)
    print("VERIFYING DELINQUENCY MODEL VARIANCE (BACKEND)")
    print("="*80)

    # 1. Load the actual model for high-fidelity testing
    model_path = './models/delinquency_model_advanced.pkl'
    if not os.path.exists(model_path):
        print(f"[ERROR] Model not found at {model_path}")
        return

    print(f"[INFO] Loading model from {model_path}...")
    xgb_model = joblib.load(model_path)
    
    # 2. Mock the ensemble since we only need XGB for this test
    class MockEnsemble:
        def __init__(self, model):
            self.model = model
        def predict_weighted_probability(self, X):
            prob = self.model.predict_proba(X)[:, 1][0]
            return float(prob), {"xgboost": float(prob)}
        def calculate_confidence_score(self, prob):
            return 0.85
        def get_confidence_level(self, conf):
            return "High"

    ensemble = MockEnsemble(xgb_model)
    service = DelinquencyService(ensemble_models={'xgb': xgb_model})
    service.ensemble = ensemble # Inject mock ensemble

    # 3. Test Cases (Varying Risk)
    test_cases = [
        {
            "name": "Healthy Customer",
            "data": {
                "current_balance": 50000,
                "current_income": 80000,
                "total_expenses": 20000,
                "credit_utilization": 0.15,
                "emi_amount": 10000,
                "salary_delay_days": 0,
                "failed_autodebits": 0,
                "min_payment_only": 0
            }
        },
        {
            "name": "Stressed Customer",
            "data": {
                "current_balance": 5000,
                "current_income": 40000,
                "total_expenses": 35000,
                "credit_utilization": 0.82,
                "emi_amount": 15000,
                "salary_delay_days": 4,
                "failed_autodebits": 1,
                "min_payment_only": 1
            }
        },
        {
            "name": "Critical Risk Customer",
            "data": {
                "current_balance": 500,
                "current_income": 30000,
                "total_expenses": 32000,
                "credit_utilization": 0.95,
                "emi_amount": 18000,
                "salary_delay_days": 15,
                "failed_autodebits": 4,
                "min_payment_only": 1,
                "prev_balance": 8000 # Significant drops
            }
        }
    ]

    print("\n[TEST] Running predictions...")
    scores = []
    for case in test_cases:
        result = service.predict(case['data'])
        score = result['delinquency_score']
        scores.append(score)
        print(f"   --> {case['name']}: {score:.4f} ({'PASS' if score > 0 else 'FAIL'})")
        
        # Check if features are built correctly
        X = service.build_delinquency_features(case['data'])
        if len(X.columns) != 15:
            print(f"      [FAIL] Feature count mismatch: {len(X.columns)} (Expected 15)")
        else:
            print(f"      [OK] Features counts correct (15)")

    # 4. Check for variance
    if len(set(scores)) > 1:
        print("\n[SUCCESS] PREDICTION VARIANCE DETECTED!")
        print(f"   Max: {max(scores):.4f} | Min: {min(scores):.4f} | Range: {max(scores) - min(scores):.4f}")
    else:
        print("\n[FAIL] STATIC PREDICTIONS DETECTED! All scores are the same.")

    print("\n" + "="*80)

if __name__ == "__main__":
    test_model_variance()
