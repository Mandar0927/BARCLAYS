"""
ML Model Diagnostic Script
Checks for identical outputs, feature consistency, scaling issues, and model quality
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import json

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / 'backend'))

import config
from model_registry import model_registry
from services.delinquency_service import DelinquencyService
from services.fraud_service import FraudService
from services.behavior_service import BehaviorAnalysisService
from services.stress_service import StressSimulationService

print("=" * 80)
print("ML MODEL DIAGNOSTIC REPORT")
print("=" * 80)

# Load models
model_registry.load_all_models()

# ============================================================================
# STEP 1: VERIFY FEATURE CONSISTENCY
# ============================================================================
print("\n[STEP 1] FEATURE CONSISTENCY CHECK")
print("-" * 80)

feature_names = model_registry.feature_columns
if feature_names is None:
    feature_names = model_registry.get_feature_names()
print(f"Testing feature count: {len(feature_names) if feature_names else 0}")

# ============================================================================
# STEP 2: VERIFY SCALING PIPELINE
# ============================================================================
print("\n[STEP 2] SCALING PIPELINE CHECK")
print("-" * 80)

delinq_model = model_registry.delinquency_pipeline
if delinq_model is None:
    delinq_model = model_registry.get_delinquency_model()
fraud_model = model_registry.get_fraud_model()

print(f"Delinquency model type: {type(delinq_model).__name__}")
print(f"Fraud model type: {type(fraud_model).__name__}")

# Check if models expect scaled data
if hasattr(delinq_model, 'get_params'):
    print(f"Delinquency model params: {list(delinq_model.get_params().keys())[:5]}...")

# ============================================================================
# STEP 3: TEST WITH EXTREME INPUTS
# ============================================================================
print("\n[STEP 3] EXTREME INPUT TESTING")
print("-" * 80)

# Define 3 extreme test cases
test_cases = {
    "LOW_RISK": {
        "balance": 50000.0,
        "credit_used": 10000.0,
        "credit_limit": 50000.0,
        "monthly_emi": 2000.0,
        "income": 100000.0,
        "expenses": 20000.0,
        "salary_delay_days": 0.0,
        "survival_days": 60.0,
        "obligation_pressure": 0.02,
        "balance_velocity": 100.0,
        "expense_volatility": 0.05,
        "risky_spend_ratio": 0.01,
        "credit_utilization": 0.2,
        "transaction_spike_ratio": 1.0
    },
    "MEDIUM_RISK": {
        "balance": 15000.0,
        "credit_used": 30000.0,
        "credit_limit": 50000.0,
        "monthly_emi": 8000.0,
        "income": 50000.0,
        "expenses": 30000.0,
        "salary_delay_days": 5.0,
        "survival_days": 15.0,
        "obligation_pressure": 0.16,
        "balance_velocity": -50.0,
        "expense_volatility": 0.13,
        "risky_spend_ratio": 0.1,
        "credit_utilization": 0.6,
        "transaction_spike_ratio": 1.1
    },
    "HIGH_RISK": {
        "balance": 1000.0,
        "credit_used": 48000.0,
        "credit_limit": 50000.0,
        "monthly_emi": 15000.0,
        "income": 30000.0,
        "expenses": 28000.0,
        "salary_delay_days": 20.0,
        "survival_days": 3.0,
        "obligation_pressure": 0.5,
        "balance_velocity": -500.0,
        "expense_volatility": 0.4,
        "risky_spend_ratio": 0.3,
        "credit_utilization": 0.96,
        "transaction_spike_ratio": 1.5
    }
}

# Initialize services
delinquency_service = DelinquencyService(ensemble_models={
    'delinquency_pipeline': delinq_model,
    'feature_columns': model_registry.feature_columns
})
fraud_service = FraudService(model=fraud_model)
behavior_service = BehaviorAnalysisService()
stress_service = StressSimulationService(model=delinq_model, delinquency_service=delinquency_service)

results = {}

for case_name, features in test_cases.items():
    print(f"\n{case_name}:")
    print(f"  Key features: credit_util={features['credit_utilization']:.2f}, "
          f"salary_delay={features['salary_delay_days']:.0f}, "
          f"survival_days={features['survival_days']:.0f}")
    
    # Run predictions
    delinq_result = delinquency_service.predict(features)
    fraud_result = fraud_service.predict(features)
    behavior_result = behavior_service.predict(features)
    stress_result = stress_service.predict(features)
    
    delinq_score = delinq_result.get('delinquency_score', 0)
    fraud_score = fraud_result.get('fraud_anomaly_score', 0)
    behavior_score = behavior_result.get('behavior_deviation_score', 0)
    stress_score = stress_result.get('stress_risk_score', 0)
    
    print(f"  Delinquency: {delinq_score:.4f}")
    print(f"  Fraud: {fraud_score:.4f}")
    print(f"  Behavior: {behavior_score:.4f}")
    print(f"  Stress: {stress_score:.4f}")
    
    results[case_name] = {
        'delinquency': delinq_score,
        'fraud': fraud_score,
        'behavior': behavior_score,
        'stress': stress_score
    }

# ============================================================================
# STEP 4: ANALYZE VARIATION
# ============================================================================
print("\n[STEP 4] VARIATION ANALYSIS")
print("-" * 80)

# Check if outputs are different
for model_type in ['delinquency', 'fraud', 'behavior', 'stress']:
    scores = [results[case][model_type] for case in results]
    variation = np.std(scores)
    min_score = np.min(scores)
    max_score = np.max(scores)
    range_score = max_score - min_score
    
    print(f"\n{model_type.upper()}:")
    print(f"  Range: {min_score:.4f} to {max_score:.4f}")
    print(f"  Variation (std dev): {variation:.4f}")
    print(f"  Score spread: {range_score:.4f}")
    
    if variation < 0.01:
        print(f"  [WARNING] Very low variation - possible identical outputs!")
    elif range_score < 0.05:
        print(f"  [WARNING] Small range - model may not be sensitive to input changes")
    else:
        print(f"  [OK] Scores vary appropriately")

# ============================================================================
# STEP 5: CHECK FEATURE IMPORTANCE
# ============================================================================
print("\n[STEP 5] FEATURE IMPORTANCE CHECK")
print("-" * 80)

if hasattr(delinq_model, 'feature_importances_'):
    importances = delinq_model.feature_importances_
    print(f"Delinquency model has feature importances: YES")
    print(f"Number of features with importance: {len(importances)}")
    
    # Get top features
    if len(feature_names) == len(importances):
        feature_importance = sorted(zip(feature_names, importances), 
                                    key=lambda x: x[1], reverse=True)
        print(f"\nTop 5 Important Features:")
        for i, (feat, imp) in enumerate(feature_importance[:5], 1):
            print(f"  {i}. {feat}: {imp:.4f}")
        
        # Check if importances are too uniform
        if np.std(importances) < 0.01:
            print(f"\n[WARNING] Feature importances are very uniform - possible training issue")
        else:
            print(f"\n[OK] Feature importances vary (std={np.std(importances):.4f})")
    else:
        print(f"[WARNING] Feature count mismatch: {len(feature_names)} names vs {len(importances)} importances")
else:
    print(f"Delinquency model does not have feature_importances_ attribute")

# ============================================================================
# STEP 6: MODEL QUALITY CHECK
# ============================================================================
print("\n[STEP 6] MODEL QUALITY CHECK")
print("-" * 80)

# Test 100 random variations
print("Testing 100 random input variations...")
random_scores = []

np.random.seed(42)
for _ in range(100):
    random_features = {
        "balance": np.random.uniform(1000, 50000),
        "credit_used": np.random.uniform(5000, 48000),
        "credit_limit": 50000.0,
        "monthly_emi": np.random.uniform(2000, 15000),
        "income": np.random.uniform(20000, 100000),
        "expenses": np.random.uniform(10000, 40000),
        "salary_delay_days": np.random.uniform(0, 30),
        "survival_days": np.random.uniform(1, 60),
        "obligation_pressure": np.random.uniform(0.01, 0.6),
        "balance_velocity": np.random.uniform(-500, 200),
        "expense_volatility": np.random.uniform(0.01, 0.5),
        "risky_spend_ratio": np.random.uniform(0.01, 0.4),
        "credit_utilization": np.random.uniform(0.1, 0.99),
        "transaction_spike_ratio": np.random.uniform(0.8, 2.0)
    }
    
    result = delinquency_service.predict(random_features)
    random_scores.append(result.get('delinquency_score', 0))

print(f"\nDelinquency score distribution (100 random samples):")
print(f"  Mean: {np.mean(random_scores):.4f}")
print(f"  Std Dev: {np.std(random_scores):.4f}")
print(f"  Min: {np.min(random_scores):.4f}")
print(f"  Max: {np.max(random_scores):.4f}")
print(f"  Median: {np.median(random_scores):.4f}")

# Check for clustering
unique_scores = len(set([round(s, 2) for s in random_scores]))
print(f"  Unique scores (rounded to 2 decimals): {unique_scores}/100")

if np.std(random_scores) < 0.05:
    print(f"\n[CRITICAL] Very low variation in 100 samples - MODEL MAY BE BROKEN!")
elif unique_scores < 10:
    print(f"\n[WARNING] Only {unique_scores} unique scores - model may be oversimplified")
else:
    print(f"\n[OK] Model shows good variation across random inputs")

# ============================================================================
# FINAL DIAGNOSIS
# ============================================================================
print("\n" + "=" * 80)
print("DIAGNOSTIC SUMMARY")
print("=" * 80)

issues_found = []

# Check for feature issues
if len(feature_names) < 10:
    issues_found.append("Feature count is low")

# Check for variation issues
for model_type in ['delinquency', 'fraud', 'behavior', 'stress']:
    scores = [results[case][model_type] for case in results]
    if np.std(scores) < 0.01:
        issues_found.append(f"{model_type.capitalize()} model has nearly identical outputs")

# Check random variation
if np.std(random_scores) < 0.05:
    issues_found.append("Delinquency model shows very low variation on random inputs")

if len(issues_found) == 0:
    print("\n[OK] No critical issues detected!")
    print("Model appears to be responding appropriately to input variations.")
else:
    print(f"\n[ISSUES FOUND] {len(issues_found)} potential problems:")
    for i, issue in enumerate(issues_found, 1):
        print(f"  {i}. {issue}")

print("\n" + "=" * 80)
print("END OF DIAGNOSTIC REPORT")
print("=" * 80)
