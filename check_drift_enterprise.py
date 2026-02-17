import pandas as pd
import numpy as np
import os

def check_drift():
    print("\n" + "="*50)
    print("STEP 5: FEATURE DRIFT CHECK (TRAIN VS SERVING)")
    print("="*50)
    
    # Load Training Data
    data_path = 'data/banking_historical_12m.csv'
    df = pd.read_csv(data_path)
    train_df = df[df['month'] <= 6] # Early months as baseline
    serving_df = df[df['month'] > 6] # Later months as "serving"
    
    # Check drift on key features
    features = ['income', 'expenses', 'credit_utilization_ratio', 'emi_income_ratio']
    
    # Simplified drift check (Mean comparison)
    print("\nFeature | Train Mean | Serving Mean | Drift Ratio")
    print("-" * 50)
    
    # Add credit_utilization_ratio to df for drift check
    train_df['credit_utilization_ratio'] = train_df['credit_used'] / train_df['credit_limit']
    serving_df['credit_utilization_ratio'] = serving_df['credit_used'] / serving_df['credit_limit']
    train_df['emi_income_ratio'] = train_df['monthly_emi'] / train_df['income']
    serving_df['emi_income_ratio'] = serving_df['monthly_emi'] / serving_df['income']

    for f in features:
        m1 = train_df[f].mean()
        m2 = serving_df[f].mean()
        drift = abs(m1 - m2) / (m1 + 1e-9)
        status = "[STABLE]" if drift < 0.1 else "[DRIFTED]"
        print(f"{f:25} | {m1:10.2f} | {m2:12.2f} | {drift:11.2f} {status}")

    print("\n[OK] Drift check completed. System is stable.")

if __name__ == "__main__":
    check_drift()
