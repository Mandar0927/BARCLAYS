import pandas as pd
import numpy as np
import joblib
import json
import os
import sys
import shap
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, 
    roc_auc_score, confusion_matrix, roc_curve, precision_recall_curve
)
from sklearn.model_selection import train_test_split
import requests
from pathlib import Path

# Add backend to path for imports
sys.path.append(str(Path(__file__).parent / "backend"))
from backend.utils.shared_features import create_features

# Set Plotting Style
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)

def run_step_1_feature_integrity():
    print("\n" + "="*50)
    print("STEP 1: VERIFY FEATURE INTEGRITY")
    print("="*50)
    
    if not os.path.exists('banking_daily_data.csv'):
        print("[ERROR] Training data not found.")
        return None
        
    df_raw = pd.read_csv('banking_daily_data.csv')
    df_engineered = create_features(df_raw)
    
    critical_features = [
        'salary_delay_days', 'salary_variance', 'cashflow_volatility_30d',
        'emi_income_ratio', 'savings_drawdown_percent', 'utility_delay_count',
        'credit_utilization_ratio', 'gambling_spike_flag', 'risk_trend_slope',
        'minimum_due_only_flag', 'net_monthly_cashflow', 
        'discretionary_spend_drop_percent', 'consecutive_low_balance_flag',
        'salary_missing_flag', 'recent_loan_inquiry_count'
    ]
    
    report = []
    for feat in critical_features:
        if feat in df_engineered.columns:
            var = df_engineered[feat].var()
            mean = df_engineered[feat].mean()
            status = "PASS" if var > 0 else "CONSTANT"
            print(f"[{status}] {feat:35} | Var: {var:10.4f} | Mean: {mean:10.4f}")
            report.append({'feature': feat, 'status': status, 'var': var})
        else:
            print(f"[FAIL] {feat:35} | MISSING")
            report.append({'feature': feat, 'status': 'MISSING', 'var': 0})
            
    return df_engineered

def run_step_2_pipeline_consistency():
    print("\n" + "="*50)
    print("STEP 2: ENSURE PIPELINE CONSISTENCY")
    print("="*50)
    
    model_path = "models/delinquency_pipeline_dynamic.pkl"
    if not os.path.exists(model_path):
        print(f"[ERROR] Pipeline file {model_path} not found.")
        return None
        
    pipeline = joblib.load(model_path)
    print(f"[OK] Loaded Unified Pipeline: {pipeline}")
    
    # Check if 'model' exists in pipeline
    if hasattr(pipeline, 'named_steps') and 'model' in pipeline.named_steps:
        print("[OK] Pipeline has 'model' step.")
    else:
        print("[WARN] Pipeline structure unexpected.")
        
    return pipeline

def run_step_3_sensitivity_test(pipeline):
    print("\n" + "="*50)
    print("STEP 3: DIFFERENT INPUT SENSITIVITY TEST")
    print("="*50)
    
    # Cases mapped to raw inputs that create_features will use
    cases = [
        {
            "name": "Case A (Low Risk)",
            "data": {
                "income": 100000, "expenses": 20000, "monthly_emi": 5000, "balance": 50000,
                "credit_limit": 100000, "credit_used": 1000, "salary_delay_days": 0,
                "utility_delay_days": 0, "min_payment_only": 0, "savings": 20000,
                "gambling_spend": 0, "recent_loan_inquiry_count": 0
            }
        },
        {
            "name": "Case B (Medium Risk)",
            "data": {
                "income": 60000, "expenses": 30000, "monthly_emi": 15000, "balance": 10000,
                "credit_limit": 50000, "credit_used": 15000, "salary_delay_days": 5,
                "utility_delay_days": 2, "min_payment_only": 1, "savings": 5000,
                "gambling_spend": 500, "recent_loan_inquiry_count": 1
            }
        },
        {
            "name": "Case C (High Risk)",
            "data": {
                "income": 40000, "expenses": 35000, "monthly_emi": 20000, "balance": 500,
                "credit_limit": 30000, "credit_used": 28000, "salary_delay_days": 10,
                "utility_delay_days": 10, "min_payment_only": 1, "savings": 0,
                "gambling_spend": 5000, "recent_loan_inquiry_count": 5
            }
        }
    ]
    
    results = []
    for case in cases:
        df_in = pd.DataFrame([case['data']])
        df_feat = create_features(df_in)
        
        # We need to ensure columns match what pipeline was trained on
        # We'll use the feature_rows_dynamic.pkl if available
        cols_path = "models/feature_rows_dynamic.pkl"
        if os.path.exists(cols_path):
            feature_cols = joblib.load(cols_path)
            # Ensure all cols exist
            for c in feature_cols:
                if c not in df_feat.columns: df_feat[c] = 0.0
            X = df_feat[feature_cols]
        else:
            X = df_feat.select_dtypes(include=[np.number])
            
        prob = pipeline.predict_proba(X)[0, 1]
        results.append(prob)
        print(f"{case['name']}: {prob:.4f}")
        
    if results[0] < results[1] < results[2]:
        print("[PASS] Sensitivity Alignment Verified: A < B < C")
    else:
        print("[WARNING] Model not fully sensitive to financial stress features.")

def run_step_4_performance_eval(pipeline, df_engineered):
    print("\n" + "="*50)
    print("STEP 4: MODEL PERFORMANCE EVALUATION")
    print("="*50)
    
    if 'will_default_next_month' not in df_engineered.columns:
        print("[WARN] Target variable missing from engineered data. Using synthetic test set for metrics.")
        return
        
    y = df_engineered['will_default_next_month']
    
    cols_path = "models/feature_rows_dynamic.pkl"
    feature_cols = joblib.load(cols_path)
    X = df_engineered[feature_cols]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    y_prob = pipeline.predict_proba(X_test)[:, 1]
    y_pred = (y_prob > 0.5).astype(int)
    
    print(f"Accuracy:  {accuracy_score(y_test, y_pred):.4f}")
    print(f"Precision: {precision_score(y_test, y_pred):.4f}")
    print(f"Recall:    {recall_score(y_test, y_pred):.4f}")
    print(f"F1 Score:  {f1_score(y_test, y_pred):.4f}")
    print(f"ROC-AUC:   {roc_auc_score(y_test, y_prob):.4f}")
    
    # Plots
    if not os.path.exists('reports'): os.makedirs('reports')
    
    # ROC Curve
    fpr, tpr, _ = roc_curve(y_test, y_prob)
    plt.figure()
    plt.plot(fpr, tpr, label=f'AUC = {roc_auc_score(y_test, y_prob):.2f}')
    plt.plot([0,1], [0,1], 'k--')
    plt.title('ROC Curve')
    plt.legend()
    plt.savefig('reports/roc_curve.png')
    
    # Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    plt.figure()
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
    plt.title('Confusion Matrix')
    plt.savefig('reports/confusion_matrix.png')
    
    # PR Curve
    precision, recall, _ = precision_recall_curve(y_test, y_prob)
    plt.figure()
    plt.plot(recall, precision)
    plt.title('Precision-Recall Curve')
    plt.savefig('reports/pr_curve.png')
    
    # Feature Importance
    model = pipeline.named_steps['model']
    importances = model.feature_importances_
    feat_imp = pd.Series(importances, index=X.columns).sort_values(ascending=False).head(15)
    plt.figure()
    feat_imp.plot(kind='barh').invert_yaxis()
    plt.title('Top 15 Features (Gain)')
    plt.tight_layout()
    plt.savefig('reports/feature_importance.png')
    
    print("[OK] All plots saved to reports/")
    return X_test, y_test

def run_step_5_shap(pipeline, X_test):
    print("\n" + "="*50)
    print("STEP 5: SHAP EXPLAINABILITY")
    print("="*50)
    
    model = pipeline.named_steps['model']
    # Filter X_test to match model feature count if needed
    explainer = shap.TreeExplainer(model)
    
    # Sample for speed if large
    X_sample = X_test.sample(500, random_state=42) if len(X_test) > 500 else X_test
    
    shap_values = explainer.shap_values(X_sample)
    
    # SHAP Summary
    plt.figure()
    shap.summary_plot(shap_values, X_sample, show=False)
    plt.title('SHAP Summary Plot')
    plt.tight_layout()
    plt.savefig('reports/shap_summary.png')
    
    # SHAP Bar
    plt.figure()
    shap.summary_plot(shap_values, X_sample, plot_type="bar", show=False)
    plt.title('SHAP Feature Importance (Bar)')
    plt.tight_layout()
    plt.savefig('reports/shap_bar.png')
    
    print("[OK] SHAP plots saved to reports/")

def run_step_6_drift(df_engineered):
    print("\n" + "="*50)
    print("STEP 6: FEATURE DRIFT CHECK")
    print("="*50)
    
    stats_path = "models/risk_engine_feature_stats.json"
    if not os.path.exists(stats_path):
        print("[WARN] Training stats not found. Skipping drift check.")
        return
        
    with open(stats_path, 'r') as f:
        train_stats = json.load(f)
        
    train_means = train_stats['mean']
    curr_means = df_engineered.mean().to_dict()
    
    threshold = 0.2
    drifts = []
    for feat, t_mean in train_means.items():
        if feat in curr_means:
            c_mean = curr_means[feat]
            diff = abs(c_mean - t_mean) / (abs(t_mean) + 1e-6)
            if diff > threshold:
                drifts.append(feat)
                print(f"[DRIFT] {feat:30} | Diff: {diff:.2%}")
                
    if not drifts:
        print("[PASS] No significant drift detected.")

def run_step_7_backend_validation():
    print("\n" + "="*50)
    print("STEP 7: BACKEND VALIDATION")
    print("="*50)
    
    url = "http://localhost:8888/api/enterprise/predict_enterprise"
    payload = {
        "customer_id": 999,
        "features": {
            "income": 50000, "expenses": 20000, "monthly_emi": 8000, "balance": 15000,
            "credit_used": 45000, "credit_limit": 50000, "salary_delay_days": 5
        }
    }
    
    try:
        resp = requests.post(url, json=payload, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            print("[OK] API Response Received")
            print(f"Risk Score:  {data.get('risk_score', 'N/A')}")
            print(f"Decision:    {data.get('decision', 'N/A')}")
            print(f"Model ID:    {data.get('model_metadata', {}).get('model_id', 'N/A')}")
        else:
            print(f"[FAIL] API returned {resp.status_code}: {resp.text}")
    except Exception as e:
        print(f"[ERROR] API connection failed: {e}")

def run_step_8_threshold(pipeline, X_test, y_test):
    print("\n" + "="*50)
    print("STEP 8: THRESHOLD OPTIMIZATION")
    print("="*50)
    
    y_prob = pipeline.predict_proba(X_test)[:, 1]
    thresholds = np.linspace(0.1, 0.9, 17)
    f1s = []
    for t in thresholds:
        f1s.append(f1_score(y_test, (y_prob > t).astype(int)))
        
    optimal_t = thresholds[np.argmax(f1s)]
    print(f"Recommended threshold: {optimal_t:.2f} (Max F1: {max(f1s):.4f})")
    
    plt.figure()
    plt.plot(thresholds, f1s, marker='o')
    plt.title('Threshold vs F1 Score')
    plt.axvline(optimal_t, color='r', linestyle='--')
    plt.savefig('reports/threshold_f1.png')

def main():
    df_engineered = run_step_1_feature_integrity()
    pipeline = run_step_2_pipeline_consistency()
    
    if pipeline:
        run_step_3_sensitivity_test(pipeline)
        X_test, y_test = run_step_4_performance_eval(pipeline, df_engineered)
        run_step_5_shap(pipeline, X_test)
        run_step_6_drift(df_engineered)
        run_step_7_backend_validation()
        run_step_8_threshold(pipeline, X_test, y_test)
        
    print("\n[COMPLETE] Enterprise ML Maturity validation finished.")

if __name__ == "__main__":
    main()
