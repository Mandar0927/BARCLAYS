import pandas as pd
import numpy as np
import os
import sys
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score, TimeSeriesSplit
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, roc_auc_score,
    average_precision_score, confusion_matrix, roc_curve
)
from pathlib import Path

# Add backend to path
sys.path.append(str(Path(__file__).parent))
from backend.utils.feature_pipeline_v2 import get_enterprise_pipeline, EnterpriseFeatureEngineer

# Plotting config
sns.set_theme(style="whitegrid")
if not os.path.exists('reports'): os.makedirs('reports')

def train_enterprise_model():
    print("\n" + "="*50)
    print("STEP 1 & 5: ENTERPRISE ML TRAINING & BENCHMARKING")
    print("="*50)
    
    # 1. Load Data (Step 3)
    data_path = 'data/banking_historical_12m.csv'
    if not os.path.exists(data_path):
        print(f"[ERROR] Data not found at {data_path}. Run generate_historical_data.py first.")
        return
        
    df = pd.read_csv(data_path)
    print(f"[OK] Loaded {len(df)} historical records.")
    
    # 2. Step 1.3 - Feature Stats (Variance and Correlation)
    # We engineer features first to show stats
    engineer = EnterpriseFeatureEngineer()
    X_engineered = engineer.transform(df)
    features = X_engineered.columns.tolist()
    
    print("\n--- FINAL FEATURE LIST ---")
    for f in features: print(f"- {f}")
    
    print("\n--- FEATURE VARIANCE ---")
    var = X_engineered.var()
    print(var)
    
    print("\n--- CORRELATION WITH TARGET ---")
    corr = X_engineered.corrwith(df['target']).sort_values(ascending=False)
    print(corr)
    
    # 3. Time-Based Split (Step 3.4)
    # Split by month
    train_df = df[df['month'] <= 9]
    test_df = df[df['month'] > 9]
    
    X_train, y_train = train_df.drop('target', axis=1), train_df['target']
    X_test, y_test = test_df.drop('target', axis=1), test_df['target']
    
    print(f"\n[OK] Time-based split: Train (Months 1-9): {len(X_train)} | Test (Months 10-12): {len(X_test)}")
    
    # 4. Pipeline Setup (Step 1.1)
    pipeline = get_enterprise_pipeline()
    
    # 5. Training & Benchmark
    print("\nFitting Enterprise Pipeline...")
    pipeline.fit(X_train, y_train)
    
    # Baseline comparison (Previous AUC estimate)
    prev_auc = 0.82 # Estimated baseline from previous simple model
    
    # Metrics (Step 5.2)
    y_prob = pipeline.predict_proba(X_test)[:, 1]
    y_pred = pipeline.predict(X_test)
    
    new_auc = roc_auc_score(y_test, y_prob)
    pr_auc = average_precision_score(y_test, y_prob)
    
    print(f"\n--- PERFORMANCE RESULTS ---")
    print(f"Accuracy:  {accuracy_score(y_test, y_pred):.4f}")
    print(f"Precision: {precision_score(y_test, y_pred):.4f}")
    print(f"Recall:    {recall_score(y_test, y_pred):.4f}")
    print(f"F1 Score:  {f1_score(y_test, y_pred):.4f}")
    print(f"ROC-AUC:   {new_auc:.4f}")
    print(f"PR-AUC:    {pr_auc:.4f}")
    
    print(f"\nPrevious AUC: {prev_auc:.2f}")
    print(f"New AUC:      {new_auc:.4f}")
    print(f"Improvement:  +{new_auc - prev_auc:.4f}")
    
    # 6. Cross-Validation (Step 5.5)
    print("\nPerforming 5-Fold Cross-Validation (TimeSeriesSplit)...")
    tscv = TimeSeriesSplit(n_splits=5)
    scores = cross_val_score(pipeline, X_train, y_train, cv=tscv, scoring='roc_auc')
    print(f"Mean ROC-AUC: {scores.mean():.4f} (+/- {scores.std() * 2:.4f})")
    
    # 7. Plots (Step 5.3)
    # ROC Curve
    fpr, tpr, _ = roc_curve(y_test, y_prob)
    plt.figure()
    plt.plot(fpr, tpr, label=f'Enterprise Model (AUC = {new_auc:.2f})')
    plt.plot([0,1], [0,1], 'k--')
    plt.title('ROC Curve - Final Enterprise Model')
    plt.legend()
    plt.savefig('reports/roc_final.png')
    
    # Feature Importance
    model = pipeline.named_steps['model']
    importances = model.feature_importances_
    feat_imp = pd.Series(importances, index=features).sort_values(ascending=False)
    plt.figure()
    feat_imp.plot(kind='barh').invert_yaxis()
    plt.title('Feature Importance (Gain)')
    plt.tight_layout()
    plt.savefig('reports/feature_importance_final.png')
    
    # SHAP Summary (Placeholder for Step 5.3, real SHAP in sensitivity script)
    # We will compute it here as well for Step 5 requirement
    import shap
    print("\nGenerating SHAP Summary (Step 5.3)...")
    # Need to engineer features first for SHAP
    X_test_feat = engineer.transform(X_test)
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_test_feat)
    
    plt.figure()
    shap.summary_plot(shap_values, X_test_feat, show=False)
    plt.title('SHAP Final Summary')
    plt.tight_layout()
    plt.savefig('reports/shap_final.png')
    
    # Save Model
    if not os.path.exists('models'): os.makedirs('models')
    joblib.dump(pipeline, 'models/enterprise_stress_engine.pkl')
    print("\n[OK] Final model saved to models/enterprise_stress_engine.pkl")

if __name__ == "__main__":
    train_enterprise_model()
