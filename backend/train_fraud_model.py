"""
Fraud Model Trainer
Trains IsolationForest on normal (non-defaulter) customers

Author: Advanced Risk Analytics Team
Version: 1.0.0
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
import joblib
import os

def prepare_fraud_training_data(data_path='banking_daily_data.csv'):
    """
    Prepare fraud detection training data
    Uses only normal customers (non-defaulters)
    
    Args:
        data_path: path to daily transaction data
        
    Returns:
        DataFrame with fraud features
    """
    print("[INFO] Loading daily transaction data...")
    df = pd.read_csv(data_path)
    
    # Filter for non-defaulters only (normal behavior)
    # Assuming will_default_next_month is the target
    if 'will_default_next_month' in df.columns:
        normal_df = df[df['will_default_next_month'] == 0].copy()
    else:
        # Use all data
        normal_df = df.copy()
        
    print(f"[OK] Loaded {len(normal_df)} normal transaction records")
    
    # Engineer fraud features
    print("[INFO] Engineering fraud features...")
    
    # 1. Credit Utilization
    normal_df['credit_utilization'] = normal_df['credit_used'] / normal_df['credit_limit'].replace(0, 1)
    
    # 2. Transaction Spike Ratio
    normal_df['avg_expenses_30d'] = normal_df.groupby('customer_id')['expenses'].transform(
        lambda x: x.rolling(30, min_periods=1).mean()
    )
    normal_df['transaction_spike_ratio'] = normal_df['expenses'] / normal_df['avg_expenses_30d'].replace(0, 1)
    
    # 3. Payment Irregularity Score (salary delay)
    normal_df['payment_irregularity_score'] = (normal_df['salary_delay_days'] / 30.0).clip(0, 1)
    
    # 4. Income to EMI Ratio
    normal_df['est_monthly_income'] = normal_df.groupby('customer_id')['income'].transform(
        lambda x: x.rolling(30, min_periods=1).sum()
    )
    normal_df['income_to_emi_ratio'] = normal_df['monthly_emi'] / normal_df['est_monthly_income'].replace(0, 1)
    
    # 5. Sudden Balance Drop
    normal_df['balance_prev'] = normal_df.groupby('customer_id')['balance'].shift(1)
    normal_df['balance_drop'] = (normal_df['balance_prev'] - normal_df['balance']).clip(lower=0)
    normal_df['sudden_balance_drop'] = normal_df['balance_drop'] / normal_df['balance_prev'].replace(0, 1)
    
    # Select snapshot (e.g., day 200 for stable behavior)
    snapshot_day = 200
    snapshot = normal_df[normal_df['day_idx'] == snapshot_day].copy()
    
    print(f"[OK] Created snapshot with {len(snapshot)} customers")
    
    # Select fraud features
    fraud_features = [
        'credit_utilization',
        'transaction_spike_ratio',
        'payment_irregularity_score',
        'income_to_emi_ratio',
        'sudden_balance_drop'
    ]
    
    X = snapshot[fraud_features].fillna(0)
    
    return X

def train_fraud_model(contamination=0.05, output_path='models/fraud_model.pkl'):
    """
    Train IsolationForest fraud detection model
    
    Args:
        contamination: expected proportion of outliers
        output_path: where to save the model
    """
    print("\n" + "="*60)
    print("FRAUD DETECTION MODEL TRAINING")
    print("="*60)
    
    # Prepare training data
    X_train = prepare_fraud_training_data()
    
    print(f"\n[INFO] Training IsolationForest...")
    print(f"   Features: {list(X_train.columns)}")
    print(f"   Samples: {len(X_train)}")
    print(f"   Contamination: {contamination}")
    
    # Train model
    model = IsolationForest(
        contamination=contamination,
        random_state=42,
        n_estimators=100
    )
    
    model.fit(X_train)
    
    print(f"[OK] Model trained successfully")
    
    # Test predictions
    predictions = model.predict(X_train)
    anomalies = (predictions == -1).sum()
    print(f"[INFO] Detected {anomalies} anomalies in training set ({anomalies/len(X_train)*100:.1f}%)")
    
    # Save model
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    joblib.dump(model, output_path)
    print(f"\n[SAVED] Fraud model saved to {output_path}")
    
    return model

if __name__ == '__main__':
    train_fraud_model()
