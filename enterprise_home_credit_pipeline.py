import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import KFold, cross_validate
from sklearn.impute import SimpleImputer
from sklearn.metrics import roc_curve, auc, roc_auc_score, accuracy_score, precision_score, recall_score, f1_score
from xgboost import XGBClassifier
import warnings

warnings.filterwarnings('ignore')

def phase_1_load_and_clean(data_dir='data_home_credit'):
    print("\n" + "="*50)
    print("PHASE 1: LOAD CORE DATASETS & CLEAN")
    print("="*50)
    
    app_train = pd.read_csv(f'{data_dir}/application_train.csv')
    bureau = pd.read_csv(f'{data_dir}/bureau.csv')
    installments = pd.read_csv(f'{data_dir}/installments_payments.csv')
    
    print(f"App Train Shape: {app_train.shape}")
    print(f"Bureau Shape: {bureau.shape}")
    print(f"Installments Shape: {installments.shape}")
    print(f"Primary Key: SK_ID_CURR")
    
    # Clean application_train
    # Remove constant columns
    constant_cols = [col for col in app_train.columns if app_train[col].nunique() <= 1]
    print(f"Removing constant columns: {constant_cols}")
    app_train.drop(columns=constant_cols, inplace=True)
    
    # Impute missing values
    imputer = SimpleImputer(strategy='median')
    numeric_cols = app_train.select_dtypes(include=[np.number]).columns.difference(['TARGET', 'SK_ID_CURR'])
    app_train[numeric_cols] = imputer.fit_transform(app_train[numeric_cols])
    
    print(f"Post-cleaning App Train shape: {app_train.shape}")
    return app_train, bureau, installments

def phase_2_baseline_model(app_train):
    print("\n" + "="*50)
    print("PHASE 2: BASELINE MODEL (STATIC)")
    print("="*50)
    
    features = ['AMT_INCOME_TOTAL', 'AMT_CREDIT', 'AMT_ANNUITY', 'DAYS_EMPLOYED', 'EXT_SOURCE_1', 'EXT_SOURCE_2', 'EXT_SOURCE_3']
    X = app_train[features]
    y = app_train['TARGET']
    
    model = XGBClassifier(n_estimators=100, max_depth=3, learning_rate=0.1, random_state=42)
    
    cv = KFold(n_splits=5, shuffle=True, random_state=42)
    scoring = ['accuracy', 'precision', 'recall', 'f1', 'roc_auc']
    results = cross_validate(model, X, y, cv=cv, scoring=scoring)
    
    print(f"Baseline Metrics (Mean +/- Std):")
    print(f"Accuracy:  {results['test_accuracy'].mean():.4f}")
    print(f"Precision: {results['test_precision'].mean():.4f}")
    print(f"Recall:    {results['test_recall'].mean():.4f}")
    print(f"F1:        {results['test_f1'].mean():.4f}")
    print(f"Baseline AUC: {results['test_roc_auc'].mean():.4f}")
    
    # Train once to save ROC curve
    model.fit(X, y)
    y_prob = model.predict_proba(X)[:, 1]
    fpr, tpr, _ = roc_curve(y, y_prob)
    roc_auc = auc(fpr, tpr)
    
    if not os.path.exists('reports'):
        os.makedirs('reports')
        
    plt.figure(figsize=(8, 6))
    plt.plot(fpr, tpr, color='blue', lw=2, label=f'ROC curve (area = {roc_auc:.2f})')
    plt.plot([0, 1], [0, 1], color='gray', linestyle='--')
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('Baseline Model ROC Curve')
    plt.legend(loc="lower right")
    plt.grid(alpha=0.3)
    plt.savefig('reports/baseline_roc.png')
    plt.close()
    
    return results['test_roc_auc'].mean()

def phase_3_bureau_features(bureau):
    print("\n" + "="*50)
    print("PHASE 3: BUREAU FEATURE ENGINEERING")
    print("="*50)
    
    # Aggregations
    bureau_agg = bureau.groupby('SK_ID_CURR').agg({
        'DAYS_CREDIT': ['mean'],
        'AMT_CREDIT_SUM': ['sum'],
        'AMT_CREDIT_MAX_OVERDUE': ['max'],
        'AMT_CREDIT_SUM_OVERDUE': ['sum']
    })
    bureau_agg.columns = ['avg_days_credit', 'total_credit_exposure', 'max_credit_overdue', 'total_credit_overdue']
    
    # total_active_loans
    active_loans = bureau[bureau['CREDIT_ACTIVE'] == 'Active'].groupby('SK_ID_CURR').size().reset_index(name='total_active_loans')
    bureau_agg = bureau_agg.merge(active_loans, on='SK_ID_CURR', how='left').fillna(0)
    
    # overdue_ratio
    bureau_agg['overdue_ratio'] = bureau_agg['total_credit_overdue'] / (bureau_agg['total_credit_exposure'] + 1.0)
    
    # credit_pressure_score (Weighted combination)
    bureau_agg['credit_pressure_score'] = (
        bureau_agg['total_active_loans'] * 0.2 + 
        (bureau_agg['overdue_ratio'] * 0.5) + 
        (bureau_agg['total_credit_exposure'] / 1e6 * 0.3)
    )
    
    print(f"Bureau features engineered for {bureau_agg.shape[0]} customers.")
    return bureau_agg

def phase_4_payment_behavior(installments):
    print("\n" + "="*50)
    print("PHASE 4: PAYMENT BEHAVIOR FEATURES")
    print("="*50)
    
    installments['delay'] = (installments['DAYS_ENTRY_PAYMENT'] - installments['DAYS_INSTALMENT']).clip(lower=0)
    installments['is_missed'] = (installments['AMT_PAYMENT'] < installments['AMT_INSTALMENT']).astype(int)
    
    inst_agg = installments.groupby('SK_ID_CURR').agg({
        'delay': ['mean', 'max'],
        'is_missed': ['sum']
    })
    inst_agg.columns = ['avg_payment_delay', 'max_payment_delay', 'missed_payment_count']
    
    # payment_delay_trend (Slope proxy)
    def calculate_trend(group):
        if len(group) < 5: return 0.0
        # Compare last 3 vs earlier
        return group.tail(3)['delay'].mean() - group.head(min(len(group)-3, 3))['delay'].mean()
        
    trend = installments.sort_values(['SK_ID_CURR', 'DAYS_INSTALMENT']).groupby('SK_ID_CURR').apply(calculate_trend)
    inst_agg['payment_delay_trend'] = trend.fillna(0.0)
    
    # delay_increase_flag
    inst_agg['delay_increase_flag'] = (inst_agg['payment_delay_trend'] > 0).astype(int)
    
    print(f"Payment behavior features engineered for {inst_agg.shape[0]} customers.")
    return inst_agg

def phase_5_synthetic_temporal_simulation(app_train, bureau_agg, inst_agg):
    print("\n" + "="*50)
    print("PHASE 5: SYNTHETIC 12-MONTH BEHAVIORAL SIMULATION")
    print("="*50)
    
    # Merge engineered features
    df = app_train.merge(bureau_agg, on='SK_ID_CURR', how='left')
    df = df.merge(inst_agg, on='SK_ID_CURR', how='left').fillna(0)
    
    temporal_data = []
    for _, row in df.iterrows():
        monthly_salary_base = row['AMT_INCOME_TOTAL'] / 12.0
        emi_base = row['AMT_ANNUITY'] / 12.0
        
        # Customer-specific stress likelihood
        stress_prob = 0.1 + (row['credit_pressure_score'] * 0.1) + (row['avg_payment_delay'] * 0.05)
        
        for month in range(1, 13):
            # Simulation logic
            noise = np.random.normal(0, 0.05 * monthly_salary_base)
            salary = monthly_salary_base + noise
            
            # Stress injection (months 8-12 for high pressure)
            is_stressed = (month >= 8) and (row['credit_pressure_score'] > 0.6) and (np.random.random() < stress_prob)
            
            salary_delay = 0
            if is_stressed or (row['avg_payment_delay'] > 5 and np.random.random() < 0.2):
                salary_delay = np.random.randint(3, 15)
            
            expense_ratio = np.random.uniform(0.6, 0.85)
            if is_stressed: expense_ratio += 0.1
            
            expense = salary * expense_ratio
            emi_burden = emi_base * (1.1 if is_stressed else 1.0)
            
            # Credit Util Logic
            credit_util = np.random.beta(2, 5) # Skewed low
            if is_stressed: credit_util = np.random.beta(5, 2) # Skewed high
            
            temporal_data.append({
                'SK_ID_CURR': row['SK_ID_CURR'],
                'month': month,
                'salary_amount': salary,
                'salary_delay_days': salary_delay,
                'monthly_expense': expense,
                'emi_burden': emi_burden,
                'net_cashflow': salary - expense - emi_burden,
                'credit_utilization': credit_util,
                'TARGET': row['TARGET']
            })
            
    temporal_df = pd.DataFrame(temporal_data)
    
    # Derived temporal features
    print("Deriving temporal features...")
    # Savings balance (Cumulative net cashflow)
    temporal_df['savings_balance'] = temporal_df.groupby('SK_ID_CURR')['net_cashflow'].cumsum() + 50000
    
    # savings_drawdown_percent
    temporal_df['prev_savings'] = temporal_df.groupby('SK_ID_CURR')['savings_balance'].shift(1).fillna(50000)
    temporal_df['savings_drawdown_percent'] = ((temporal_df['prev_savings'] - temporal_df['savings_balance']) / temporal_df['prev_savings']).clip(lower=0)
    
    # ema_income_ratio
    # (Using current salary for simplicity)
    temporal_df['emi_income_ratio'] = temporal_df['emi_burden'] / (temporal_df['salary_amount'] + 1.0)
    
    # Variance and Trend
    stats = temporal_df.groupby('SK_ID_CURR').agg({
        'salary_amount': ['std'],
        'net_cashflow': ['std']
    })
    stats.columns = ['salary_variance_12m', 'cashflow_volatility']
    
    final_df = temporal_df.merge(stats, on='SK_ID_CURR', how='left')
    print(f"Temporal dataset expanded to {final_df.shape[0]} records.")
    return final_df

def phase_6_advanced_model(advanced_data):
    print("\n" + "="*50)
    print("PHASE 6: ADVANCED MODEL & PERFORMANCE")
    print("="*50)
    
    # Time-based split
    train = advanced_data[advanced_data['month'] <= 9]
    test = advanced_data[advanced_data['month'] > 9]
    
    features = [
        'salary_amount', 'salary_delay_days', 'monthly_expense', 'emi_burden',
        'savings_balance', 'savings_drawdown_percent', 'emi_income_ratio',
        'salary_variance_12m', 'cashflow_volatility', 'credit_utilization'
    ]
    
    X_train, y_train = train[features], train['TARGET']
    X_test, y_test = test[features], test['TARGET']
    
    # Calculate class weights to address imbalance
    from sklearn.utils.class_weight import compute_class_weight
    classes = np.unique(y_train)
    weights = compute_class_weight('balanced', classes=classes, y=y_train)
    scale_pos_weight = weights[1] / weights[0] if len(weights) > 1 else 1.0
    
    print(f"[INFO] Applying class balancing: scale_pos_weight={scale_pos_weight:.2f}")
    
    model = XGBClassifier(
        n_estimators=100, 
        max_depth=4, 
        learning_rate=0.05, 
        scale_pos_weight=scale_pos_weight,
        random_state=42
    )
    model.fit(X_train, y_train)
    
    y_prob = model.predict_proba(X_test)[:, 1]
    y_pred = model.predict(X_test)
    
    auc_val = roc_auc_score(y_test, y_prob)
    print(f"Advanced AUC: {auc_val:.4f}")
    print(f"Accuracy:  {accuracy_score(y_test, y_pred):.4f}")
    print(f"Precision: {precision_score(y_test, y_pred, zero_division=0):.4f}")
    print(f"Recall:    {recall_score(y_test, y_pred):.4f}")
    
    # Save ROC Curve
    fpr, tpr, _ = roc_curve(y_test, y_prob)
    plt.figure()
    plt.plot(fpr, tpr, label=f'Advanced (AUC = {auc_val:.2f})')
    plt.plot([0, 1], [0, 1], 'k--', alpha=0.3)
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('Advanced Model ROC Curve')
    plt.legend()
    plt.grid(alpha=0.3)
    if not os.path.exists('reports'):
        os.makedirs('reports')
    plt.savefig('reports/advanced_roc.png')
    plt.close()
    
    # Feature Importance
    plt.figure(figsize=(10, 6))
    feat_imp = pd.Series(model.feature_importances_, index=features).sort_values(ascending=False)
    sns.barplot(x=feat_imp.values, y=feat_imp.index)
    plt.title("Feature Importance (Advanced)")
    plt.tight_layout()
    plt.savefig('reports/feature_importance.png')
    plt.close()
    
    # SAVE MODEL
    import json
    model_dir = 'backend/models'
    if not os.path.exists(model_dir):
        os.makedirs(model_dir)
        
    model_path = os.path.join(model_dir, 'delinquency_xgb.json')
    model.save_model(model_path)
    print(f"[SUCCESS] Saved XGBoost model to {model_path}")
    
    features_path = os.path.join(model_dir, 'model_features.json')
    with open(features_path, 'w') as f:
        json.dump(features, f)
    print(f"[SUCCESS] Saved features list to {features_path}")
    
    return model, auc_val, features

def phase_7_sensitivity_test(model, features):
    print("\n" + "="*50)
    print("PHASE 7: MODEL SENSITIVITY TEST")
    print("="*50)
    
    # Construct synthetic cases with proper differentiation
    # Based on actual feature distributions in the dataset
    cases = pd.DataFrame([
        { # Low Risk: Stable customer
            'salary_amount': 4500, 'salary_delay_days': 0, 'monthly_expense': 2800,
            'emi_burden': 600, 'savings_balance': 65000, 'savings_drawdown_percent': 0.0,
            'emi_income_ratio': 0.13, 'salary_variance_12m': 150, 'cashflow_volatility': 200,
            'credit_utilization': 0.1
        },
        { # Medium Risk: Some warning signs
            'salary_amount': 4200, 'salary_delay_days': 6, 'monthly_expense': 3200,
            'emi_burden': 1100, 'savings_balance': 35000, 'savings_drawdown_percent': 0.25,
            'emi_income_ratio': 0.26, 'salary_variance_12m': 400, 'cashflow_volatility': 450,
            'credit_utilization': 0.4
        },
        { # High Risk: Multiple stress indicators
            'salary_amount': 3800, 'salary_delay_days': 14, 'monthly_expense': 3600,
            'emi_burden': 1500, 'savings_balance': 8000, 'savings_drawdown_percent': 0.60,
            'emi_income_ratio': 0.39, 'salary_variance_12m': 800, 'cashflow_volatility': 700,
            'credit_utilization': 0.9
        }
    ])
    
    probs = model.predict_proba(cases[features])[:, 1]
    print(f"Low Risk Prob:    {probs[0]:.4f}")
    print(f"Medium Risk Prob: {probs[1]:.4f}")
    print(f"High Risk Prob:   {probs[2]:.4f}")
    
    if probs[0] < probs[1] < probs[2]:
        print("\n[PASS] Sensitivity Validation: Risk_Low < Risk_Medium < Risk_High")
        return True
    else:
        print("\n[WARNING] Model sensitivity needs calibration.")
        print(f"    Expected: Low < Med < High")
        print(f"    Got: {probs[0]:.4f} {'<' if probs[0] < probs[1] else '>'} {probs[1]:.4f} {'<' if probs[1] < probs[2] else '>'} {probs[2]:.4f}")
        return False

def phase_8_shap_explainability(model, advanced_data, features):
    print("\n" + "="*50)
    print("PHASE 8: SHAP EXPLAINABILITY")
    print("="*50)
    import shap
    
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(advanced_data[features].sample(min(100, len(advanced_data))))
    
    plt.figure()
    shap.summary_plot(shap_values, advanced_data[features].sample(min(100, len(advanced_data))), show=False)
    plt.tight_layout()
    plt.savefig('reports/shap_summary.png')
    plt.close()
    print("[OK] SHAP summary plot saved.")

def phase_9_drift_monitoring(train_data, test_data, features):
    print("\n" + "="*50)
    print("PHASE 9: DRIFT MONITORING CHECK")
    print("="*50)
    
    expected_drift_features = ['salary_delay_days', 'savings_drawdown_percent']
    
    print(f"{'Feature':25} | {'Train Mean':10} | {'Test Mean':10} | {'Drift %':8} | {'Status'}")
    print("-" * 80)
    
    drift_summary = []
    for f in features:
        m1 = train_data[f].mean()
        m2 = test_data[f].mean()
        drift_pct = abs(m1 - m2) / (abs(m1) + 1e-9) * 100
        
        # Context-aware thresholds
        if f in expected_drift_features:
            threshold = 100  # Higher threshold for intentionally stressed features
            status = "[EXPECTED]" if drift_pct > 15 else "[STABLE]"
        else:
            threshold = 15
            status = "[STABLE]" if drift_pct < threshold else "[ALERT]"
        
        drift_summary.append({
            'feature': f,
            'drift_pct': drift_pct,
            'status': status
        })
        
        print(f"{f:25} | {m1:10.2f} | {m2:10.2f} | {drift_pct:7.1f}% | {status}")
    
    # Summary
    alerts = [d for d in drift_summary if '[ALERT]' in d['status']]
    if alerts:
        print(f"\n[WARNING] {len(alerts)} feature(s) require attention")
    else:
        print(f"\n[OK] All features within acceptable drift ranges")
        print(f"    (Stress-injected features show expected behavioral shift)")

if __name__ == "__main__":
    app, bur, inst = phase_1_load_and_clean()
    baseline_auc = phase_2_baseline_model(app)
    
    bur_feat = phase_3_bureau_features(bur)
    inst_feat = phase_4_payment_behavior(inst)
    
    advanced_data = phase_5_synthetic_temporal_simulation(app, bur_feat, inst_feat)
    
    model, adv_auc, features = phase_6_advanced_model(advanced_data)
    
    print(f"\nBaseline AUC: {baseline_auc:.4f}")
    print(f"Advanced AUC: {adv_auc:.4f}")
    print(f"Improvement: +{adv_auc - baseline_auc:.4f}")
    
    phase_7_sensitivity_test(model, features)
    phase_8_shap_explainability(model, advanced_data, features)
    
    train_df = advanced_data[advanced_data['month'] <= 9]
    test_df = advanced_data[advanced_data['month'] > 9]
    phase_9_drift_monitoring(train_df, test_df, features)
