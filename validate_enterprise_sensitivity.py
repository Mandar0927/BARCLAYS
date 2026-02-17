import pandas as pd
import numpy as np
import joblib
import sys
import os
import shap
import matplotlib.pyplot as plt
from pathlib import Path

# Add backend to path
sys.path.append(str(Path(__file__).parent))
from backend.utils.feature_pipeline_v2 import EnterpriseFeatureEngineer

def validate_sensitivity():
    print("\n" + "="*50)
    print("STEP 2: MODEL SENSITIVITY VALIDATION")
    print("="*50)
    
    # 1. Load Model
    model_path = 'models/enterprise_stress_engine.pkl'
    if not os.path.exists(model_path):
        print(f"[ERROR] Model not found at {model_path}. Run train_enterprise_model.py first.")
        return
        
    pipeline = joblib.load(model_path)
    print("[OK] Loaded Enterprise Model.")
    
    # 2. Create Profiles (Step 2.1)
    profiles = [
        {
            "name": "Low Risk (Stable)",
            "data": {
                "income": 120000, "expenses": 30000, "monthly_emi": 5000, "balance": 80000,
                "prev_balance": 78000, "credit_limit": 150000, "credit_used": 1000,
                "salary_delay_days": 0, "utility_delay_days": 0, "gambling_spend": 0,
                "min_payment_only": 0, "salary_history": [10000, 10000, 10000],
                "utilization_history": [0.01, 0.01, 0.01], "balance_7d_history": [79000, 79500, 80000]
            }
        },
        {
            "name": "Medium Risk (Recent Instability)",
            "data": {
                "income": 80000, "expenses": 40000, "monthly_emi": 15000, "balance": 10000,
                "prev_balance": 15000, "credit_limit": 50000, "credit_used": 20000,
                "salary_delay_days": 5, "utility_delay_days": 2, "gambling_spend": 500,
                "min_payment_only": 0, "salary_history": [8000, 8000, 6000],
                "utilization_history": [0.1, 0.2, 0.3], "balance_7d_history": [14000, 12000, 10000]
            }
        },
        {
            "name": "High Risk (Critical Stress)",
            "data": {
                "income": 50000, "expenses": 45000, "monthly_emi": 25000, "balance": 500,
                "prev_balance": 10000, "credit_limit": 30000, "credit_used": 28000,
                "salary_delay_days": 15, "utility_delay_days": 10, "gambling_spend": 5000,
                "min_payment_only": 1, "salary_history": [5000, 4000, 3000],
                "utilization_history": [0.6, 0.8, 0.95], "balance_7d_history": [5000, 2000, 500]
            }
        }
    ]
    
    # 3. Predict & Verify (Step 2.2)
    results = []
    print("\n--- PREDICTION RESULTS ---")
    for profile in profiles:
        df_p = pd.DataFrame([profile['data']])
        # Pipeline handles engineering and scaling
        prob = pipeline.predict_proba(df_p)[0, 1]
        results.append(prob)
        print(f"{profile['name']}: Probability of Delinquency = {prob:.4f}")
        
    # Validation logic
    if results[0] < results[1] < results[2]:
        print("\n[PASS] Sensitivity Validation: Risk_Low < Risk_Medium < Risk_High")
    else:
        print("\n[FAIL] Model not sensitive to stress features.")
        
    # 4. SHAP Explanation for High Risk (Step 2.3)
    print("\n--- SHAP EXPLANATION (HIGH RISK) ---")
    high_risk_df = pd.DataFrame([profiles[2]['data']])
    
    # We need the inner model and engineered features for SHAP
    engineer = pipeline.named_steps['engineer']
    scaler = pipeline.named_steps['scaler']
    model = pipeline.named_steps['model']
    
    X_high_feat = engineer.transform(high_risk_df)
    # SHAP explainer
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_high_feat)
    
    # Top 5 features
    shap_df = pd.DataFrame({
        'feature': X_high_feat.columns,
        'shap_value': shap_values[0]
    }).sort_values('shap_value', ascending=False)
    
    print("Top 5 Contributing Features for High Risk:")
    print(shap_df.head(5).to_string(index=False))
    
    # Save SHAP Local Plot
    plt.figure()
    shap.force_plot(explainer.expected_value, shap_values[0], X_high_feat.iloc[0], matplotlib=True, show=False)
    plt.title('SHAP Local Explanation - High Risk Profile')
    plt.tight_layout()
    plt.savefig('reports/shap_high_risk_local.png')
    print("\n[OK] High-risk local SHAP plot saved to reports/shap_high_risk_local.png")

if __name__ == "__main__":
    validate_sensitivity()
