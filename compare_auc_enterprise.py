import pandas as pd
import numpy as np
import os
import sys
from sklearn.metrics import roc_auc_score
from pathlib import Path

# Add backend to path
sys.path.append(str(Path(__file__).parent))
from backend.utils.feature_pipeline_v2 import EnterpriseFeatureEngineer, get_enterprise_pipeline

def compare_auc():
    print("\n" + "="*50)
    print("STEP 4: CROSS-PRODUCT SIGNAL IMPACT ANALYSIS")
    print("="*50)
    
    # Load Data
    data_path = 'data/banking_historical_12m.csv'
    df = pd.read_csv(data_path)
    
    # Split
    train_df = df[df['month'] <= 9]
    test_df = df[df['month'] > 9]
    
    y_train = train_df['target']
    y_test = test_df['target']
    
    # 1. BASELINE MODEL (No Step 4 Cross-Product Features)
    print("\nTraining Baseline Model (Behavioral only)...")
    baseline_features = [
        'salary_delay_days', 'salary_variance_3m', 'cashflow_volatility_30d',
        'emi_income_ratio', 'savings_drawdown_percent', 'utility_delay_count',
        'credit_utilization_ratio', 'gambling_spike_flag', 'risk_trend_slope_4w',
        'min_payment_only', 'salary_stability_index', 'stress_month_count',
        'rolling_balance_7d_mean'
    ]
    
    pipeline_b = get_enterprise_pipeline()
    # Mock the engineer to only return baseline columns
    class MiniEngineer(EnterpriseFeatureEngineer):
        def transform(self, X):
            res = super().transform(X)
            return res[baseline_features]
            
    pipeline_b.steps[0] = ('engineer', MiniEngineer())
    pipeline_b.fit(train_df.drop('target', axis=1), y_train)
    prob_b = pipeline_b.predict_proba(test_df.drop('target', axis=1))[:, 1]
    auc_b = roc_auc_score(y_test, prob_b)
    
    # 2. ENHANCED MODEL (With Cross-Product Signals)
    print("Training Enhanced Model (With Cross-Product Signals)...")
    pipeline_e = get_enterprise_pipeline()
    pipeline_e.fit(train_df.drop('target', axis=1), y_train)
    prob_e = pipeline_e.predict_proba(test_df.drop('target', axis=1))[:, 1]
    auc_e = roc_auc_score(y_test, prob_e)
    
    print(f"\nBaseline AUC: {auc_b:.4f}")
    print(f"Enhanced AUC: {auc_e:.4f}")
    print(f"Improvement:  +{auc_e - auc_b:.4f}")
    
    if auc_e > auc_b:
        print("[OK] Cross-Product features successfully improved model performance.")

if __name__ == "__main__":
    compare_auc()
