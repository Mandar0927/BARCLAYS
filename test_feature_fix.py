"""
Test Feature Engineering Fix
Verify that delinquency predictions now vary across different inputs
"""

import sys
from pathlib import Path
import numpy as np

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / 'backend'))

from model_registry import model_registry
from services.delinquency_service import DelinquencyService

print("=" * 80)
print("FEATURE ENGINEERING FIX - VALIDATION TEST")
print("=" * 80)

# Load models
print("\n[1/4] Loading models...")
model_registry.load_all_models()
delinq_model = model_registry.get_delinquency_model()
delinquency_service = DelinquencyService(model=delinq_model)
print("Models loaded successfully!")

# Test with 3 extreme cases
print("\n[2/4] Testing with 3 extreme inputs...")
print("-" * 80)

test_cases = {
    "LOW_RISK": {
        "balance": 50000.0,
        "income": 100000.0,
        "expenses": 20000.0,
        "credit_utilization": 0.2,
        "obligation_pressure": 0.02,
        "survival_days": 60.0,
        "balance_velocity": 100.0,
        "expense_volatility": 0.05,
        "risky_spend_ratio": 0.01
    },
    "MEDIUM_RISK": {
        "balance": 15000.0,
        "income": 50000.0,
        "expenses": 30000.0,
        "credit_utilization": 0.6,
        "obligation_pressure": 0.16,
        "survival_days": 15.0,
        "balance_velocity": -50.0,
        "expense_volatility": 0.13,
        "risky_spend_ratio": 0.1
    },
    "HIGH_RISK": {
        "balance": 1000.0,
        "income": 30000.0,
        "expenses": 28000.0,
        "credit_utilization": 0.96,
        "obligation_pressure": 0.5,
        "survival_days": 3.0,
        "balance_velocity": -500.0,
        "expense_volatility": 0.4,
        "risky_spend_ratio": 0.3
    }
}

scores = []
for case_name, features in test_cases.items():
    result = delinquency_service.predict(features, fraud_score=0.5)
    score = result['delinquency_score']
    scores.append(score)
    print(f"{case_name}: {score:.4f}")

print(f"\nScore range: {min(scores):.4f} to {max(scores):.4f}")
print(f"Score std dev: {np.std(scores):.4f}")

# Test with 50 random inputs
print("\n[3/4] Testing with 50 random inputs...")
print("-" * 80)

np.random.seed(42)
random_scores = []

for i in range(50):
    random_features = {
        "balance": np.random.uniform(1000, 50000),
        "income": np.random.uniform(20000, 100000),
        "expenses": np.random.uniform(10000, 40000),
        "credit_utilization": np.random.uniform(0.1, 0.99),
        "obligation_pressure": np.random.uniform(0.01, 0.6),
        "survival_days": np.random.uniform(1, 60),
        "balance_velocity": np.random.uniform(-500, 200),
        "expense_volatility": np.random.uniform(0.01, 0.5),
        "risky_spend_ratio": np.random.uniform(0.01, 0.4)
    }
    
    result = delinquency_service.predict(random_features, fraud_score=0.3)
    random_scores.append(result['delinquency_score'])

print(f"Mean prediction: {np.mean(random_scores):.4f}")
print(f"Std Dev: {np.std(random_scores):.4f}")
print(f"Min: {np.min(random_scores):.4f}")
print(f"Max: {np.max(random_scores):.4f}")
print(f"Median: {np.median(random_scores):.4f}")

# Check unique scores
unique_scores = len(set([round(s, 2) for s in random_scores]))
print(f"Unique scores (rounded to 2 decimals): {unique_scores}/50")

# Validation
print("\n[4/4] VALIDATION RESULTS")
print("=" * 80)

success = True
issues = []

if np.std(random_scores) < 0.05:
    success = False
    issues.append(f"Low variation: std={np.std(random_scores):.4f}")

if unique_scores < 10:
    success = False
    issues.append(f"Only {unique_scores} unique scores")

if max(random_scores) - min(random_scores) < 0.1:
    success = False
    issues.append(f"Small range: {max(random_scores) - min(random_scores):.4f}")

if success:
    print("[OK] FEATURE ENGINEERING FIX SUCCESSFUL!")
    print(f"  - Predictions vary appropriately (std={np.std(random_scores):.4f})")
    print(f"  - {unique_scores} unique scores out of 50 samples")
    print(f"  - Score range: {min(random_scores):.4f} to {max(random_scores):.4f}")
    print("\nModel is now responding correctly to input variations!")
else:
    print("[FAIL] Issues detected:")
    for issue in issues:
        print(f"  - {issue}")

print("=" * 80)
