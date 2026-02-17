"""
Dynamic Training Script
Trains a robust XGBoost pipeline using unified feature engineering.
"""
import pandas as pd
import numpy as np
import joblib
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from pathlib import Path
import sys

# Add project root to path for imports
sys.path.append(str(Path(__file__).parent.parent))
from backend.utils.shared_features import create_features
import config

def generate_synthetic_data(n_samples=5000):
    """Generate diverse synthetic data to ensure model learns dynamic patterns"""
    np.random.seed(42)
    
    data = {
        'income': np.random.uniform(20000, 150000, n_samples),
        'monthly_emi': np.random.uniform(1000, 50000, n_samples),
        'monthly_expense': np.random.uniform(5000, 30000, n_samples),
        'credit_utilization': np.random.uniform(0.0, 1.0, n_samples),
        'savings': np.random.uniform(0, 50000, n_samples),
        'balance': np.random.uniform(0, 100000, n_samples) # extra context
    }
    
    df = pd.DataFrame(data)
    
    # ENGINEER TARGET
    # Complex logic so model has something real to learn
    # High risk: High EMI/Income ratio AND High Utilization
    risk_score = (
        (df['monthly_emi'] / (df['income'] + 1)) * 5.0 + 
        (df['credit_utilization'] * 2.0) +
        (df['monthly_expense'] / (df['income'] + 1)) * 2.0 -
        (df['savings'] / (df['monthly_emi'] + 1000)) * 1.0 +
        (np.random.normal(0, 0.5, n_samples)) # Noise
    )
    
    # Sigmoid to probability
    prob = 1 / (1 + np.exp(-risk_score + 2.0)) # shift to balance classes
    df['target'] = (prob > 0.5).astype(int)
    
    return df

def train_model():
    print("Generating synthetic training data...")
    df = generate_synthetic_data()
    
    print("Applying unified feature engineering...")
    df_features = create_features(df)
    
    # Define features to train on (drop target and raw cols if needed, but let's keep robust set)
    # We only want numeric features
    X = df_features.drop(columns=['target'], errors='ignore')
    y = df['target']
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print(f"Training on {X_train.shape[1]} features: {list(X_train.columns)}")
    
    # PIPELINE
    pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("model", XGBClassifier(
            max_depth=4,
            learning_rate=0.05,
            n_estimators=300,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            eval_metric="logloss"
        ))
    ])
    
    print("Fitting model...")
    pipeline.fit(X_train, y_train)
    
    train_score = pipeline.score(X_train, y_train)
    test_score = pipeline.score(X_test, y_test)
    print(f"Train Score: {train_score:.4f}")
    print(f"Test Score: {test_score:.4f}")
    
    # SAVE ARTIFACTS
    model_path = config.MODELS_DIR / "delinquency_pipeline_dynamic.pkl"
    cols_path = config.MODELS_DIR / "feature_rows_dynamic.pkl"
    
    joblib.dump(pipeline, model_path)
    joblib.dump(list(X_train.columns), cols_path)
    
    print(f"Saved pipeline to: {model_path}")
    print(f"Saved feature columns to: {cols_path}")

if __name__ == "__main__":
    train_model()
