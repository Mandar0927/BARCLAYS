"""
MASTER VALIDATION SCRIPT
Financial Risk & Compliance Intelligence Engine

Comprehensive validation of:
- Model loading and integrity
- Feature consistency
- Sample predictions
- Stress simulation
- SHAP explainability
- SAR trigger logic
- Range validation
- Performance benchmarking
"""

import sys
import time
import json
import traceback
from pathlib import Path
import numpy as np
import pandas as pd

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / 'backend'))

import config
from model_registry import model_registry
from services.delinquency_service import DelinquencyService
from services.fraud_service import FraudService
from services.behavior_service import BehaviorAnalysisService
from services.stress_service import StressSimulationService
from services.sar_service import SAREngine
from services.explainability_service import get_explainability_service
from utils.feature_pipeline import calculate_weighted_risk_score, create_feature_vector

# Validation results
validation_results = {
    "model_loading": "PENDING",
    "feature_consistency": "PENDING",
    "sample_prediction": "PENDING",
    "stress_simulation": "PENDING",
    "shap_explainability": "PENDING",
    "sar_logic": "PENDING",
    "range_validation": "PENDING",
    "performance": "PENDING",
    "overall_system_status": "PENDING"
}

errors = []

print("=" * 80)
print("MASTER VALIDATION SCRIPT")
print("Financial Risk & Compliance Intelligence Engine")
print("=" * 80)

# ============================================================================
# STEP 1: MODEL FILE VALIDATION
# ============================================================================
print("\n[STEP 1/8] MODEL FILE VALIDATION")
print("-" * 80)

try:
    # Check model files exist
    print(f"Checking model files...")
    print(f"  Delinquency model: {config.DELINQUENCY_MODEL_PATH}")
    print(f"    Exists: {config.DELINQUENCY_MODEL_PATH.exists()}")
    
    print(f"  Fraud model: {config.FRAUD_MODEL_PATH}")
    print(f"    Exists: {config.FRAUD_MODEL_PATH.exists()}")
    
    print(f"  Feature list: {config.FEATURE_LIST_PATH}")
    print(f"    Exists: {config.FEATURE_LIST_PATH.exists()}")
    
    # Load models
    print(f"\nLoading models...")
    model_registry.load_all_models()
    
    # Check model types
    delinq_model = model_registry.get_delinquency_model()
    fraud_model = model_registry.get_fraud_model()
    feature_names = model_registry.get_feature_names()
    
    print(f"  Delinquency model type: {type(delinq_model).__name__}")
    print(f"  Fraud model type: {type(fraud_model).__name__}")
    print(f"  Feature count: {len(feature_names) if feature_names else 0}")
    
    if delinq_model and fraud_model and feature_names:
        validation_results["model_loading"] = "PASS"
        print("[OK] Model loading: PASS")
    else:
        validation_results["model_loading"] = "FAIL"
        errors.append("One or more models failed to load")
        print("[ERROR] Model loading: FAIL")
        
except Exception as e:
    validation_results["model_loading"] = "FAIL"
    errors.append(f"Model loading error: {str(e)}")
    print(f"[ERROR] {e}")
    traceback.print_exc()

# ============================================================================
# STEP 2: FEATURE CONSISTENCY CHECK
# ============================================================================
print("\n[STEP 2/8] FEATURE CONSISTENCY CHECK")
print("-" * 80)

try:
    feature_names = model_registry.get_feature_names()
    
    if feature_names:
        print(f"Total features: {len(feature_names)}")
        print(f"First 5 features: {feature_names[:5]}")
        print(f"Last 5 features: {feature_names[-5:]}")
        
        # Check for duplicates
        duplicates = [f for f in feature_names if feature_names.count(f) > 1]
        if duplicates:
            print(f"[WARNING] Duplicate features found: {set(duplicates)}")
            errors.append(f"Duplicate features: {duplicates}")
            validation_results["feature_consistency"] = "FAIL"
        else:
            print("[OK] No duplicate features")
            validation_results["feature_consistency"] = "PASS"
    else:
        validation_results["feature_consistency"] = "FAIL"
        errors.append("Feature names not loaded")
        
except Exception as e:
    validation_results["feature_consistency"] = "FAIL"
    errors.append(f"Feature consistency error: {str(e)}")
    print(f"[ERROR] {e}")

# ============================================================================
# STEP 3: SAMPLE PREDICTION TEST
# ============================================================================
print("\n[STEP 3/8] SAMPLE PREDICTION TEST")
print("-" * 80)

try:
    # Sample customer data
    sample_features = {
        "balance": 15000.0,
        "credit_used": 45000.0,
        "credit_limit": 50000.0,
        "monthly_emi": 8000.0,
        "income": 50000.0,
        "expenses": 25000.0,
        "salary_delay_days": 5.0,
        "survival_days": 15.0,
        "obligation_pressure": 0.16,
        "balance_velocity": -100.0,
        "expense_volatility": 0.13,
        "risky_spend_ratio": 0.05,
        "credit_utilization": 0.9,
        "transaction_spike_ratio": 1.09
    }
    
    # Initialize services
    delinquency_service = DelinquencyService(model=model_registry.get_delinquency_model())
    fraud_service = FraudService(model=model_registry.get_fraud_model())
    behavior_service = BehaviorAnalysisService()
    stress_service = StressSimulationService(model=model_registry.get_delinquency_model())
    sar_engine = SAREngine()
    
    # Run predictions
    print("Running predictions...")
    delinq_result = delinquency_service.predict(sample_features)
    fraud_result = fraud_service.predict(sample_features)
    behavior_result = behavior_service.predict(sample_features)
    stress_result = stress_service.predict(sample_features)
    
    delinq_score = delinq_result.get('delinquency_score', None)
    fraud_score = fraud_result.get('fraud_anomaly_score', None)
    behavior_score = behavior_result.get('behavior_deviation_score', None)
    stress_score = stress_result.get('stress_risk_score', None)
    
    print(f"  Delinquency score: {delinq_score}")
    print(f"  Fraud score: {fraud_score}")
    print(f"  Behavior score: {behavior_score}")
    print(f"  Stress score: {stress_score}")
    
    # Check for NaN or infinity
    scores = [delinq_score, fraud_score, behavior_score, stress_score]
    if any(score is None for score in scores):
        validation_results["sample_prediction"] = "FAIL"
        errors.append("Some scores returned None")
    elif any(np.isnan(score) for score in scores if score is not None):
        validation_results["sample_prediction"] = "FAIL"
        errors.append("Some scores are NaN")
    elif any(np.isinf(score) for score in scores if score is not None):
        validation_results["sample_prediction"] = "FAIL"
        errors.append("Some scores are infinite")
    else:
        validation_results["sample_prediction"] = "PASS"
        print("[OK] Sample prediction: PASS")
        
except Exception as e:
    validation_results["sample_prediction"] = "FAIL"
    errors.append(f"Sample prediction error: {str(e)}")
    print(f"[ERROR] {e}")
    traceback.print_exc()

# ============================================================================
# STEP 4: STRESS SIMULATION VALIDATION
# ============================================================================
print("\n[STEP 4/8] STRESS SIMULATION VALIDATION")
print("-" * 80)

try:
    baseline_features = sample_features.copy()
    
    # Run stress simulation
    stress_result = stress_service.predict(baseline_features)
    baseline_stress = stress_result.get('stress_risk_score', 0)
    scenarios = stress_result.get('scenarios', {})
    
    print(f"  Baseline stress score: {baseline_stress:.4f}")
    print(f"  Scenarios:")
    for scenario_name, scenario_score in scenarios.items():
        print(f"    {scenario_name}: {scenario_score:.4f}")
    
    # Validate scenarios exist
    expected_scenarios = ['income_drop_20', 'interest_rate_rise_15', 'emi_increase_10']
    missing = [s for s in expected_scenarios if s not in scenarios]
    
    if missing:
        validation_results["stress_simulation"] = "FAIL"
        errors.append(f"Missing stress scenarios: {missing}")
    else:
        validation_results["stress_simulation"] = "PASS"
        print("[OK] Stress simulation: PASS")
        
except Exception as e:
    validation_results["stress_simulation"] = "FAIL"
    errors.append(f"Stress simulation error: {str(e)}")
    print(f"[ERROR] {e}")

# ============================================================================
# STEP 5: SHAP VALIDATION
# ============================================================================
print("\n[STEP 5/8] SHAP EXPLAINABILITY VALIDATION")
print("-" * 80)

try:
    explainer_service = get_explainability_service()
    explainer_service.initialize_explainer()
    
    feature_names = model_registry.get_feature_names()
    if feature_names:
        X = create_feature_vector(sample_features, feature_names)
        top_features = explainer_service.get_top_features(X, top_n=5)
        
        print(f"  Top 5 risk drivers:")
        for i, driver in enumerate(top_features, 1):
            print(f"    {i}. {driver.get('feature')}: {driver.get('importance'):.4f}")
        
        if len(top_features) >= 5:
            validation_results["shap_explainability"] = "PASS"
            print("[OK] SHAP explainability: PASS")
        else:
            validation_results["shap_explainability"] = "FAIL"
            errors.append(f"Expected 5 features, got {len(top_features)}")
    else:
        validation_results["shap_explainability"] = "FAIL"
        errors.append("Feature names not available")
        
except Exception as e:
    validation_results["shap_explainability"] = "FAIL"
    errors.append(f"SHAP explainability error: {str(e)}")
    print(f"[ERROR] {e}")

# ============================================================================
# STEP 6: SAR TRIGGER LOGIC CHECK
# ============================================================================
print("\n[STEP 6/8] SAR TRIGGER LOGIC VALIDATION")
print("-" * 80)

try:
    sar_engine = SAREngine()
    
    # Case 1: High fraud should trigger SAR
    print("  Case 1: High fraud score")
    result1 = sar_engine.predict({
        'fraud_anomaly_score': 0.85,
        'delinquency_score': 0.3,
        'behavior_deviation_score': 0.2,
        'stress_risk_score': 0.3
    })
    print(f"    SAR triggered: {result1.get('sar_flag')}")
    
    # Case 2: High delinquency + high behavior
    print("  Case 2: High delinquency + behavior")
    result2 = sar_engine.predict({
        'fraud_anomaly_score': 0.3,
        'delinquency_score': 0.8,
        'behavior_deviation_score': 0.7,
        'stress_risk_score': 0.3
    })
    print(f"    SAR triggered: {result2.get('sar_flag')}")
    
    # Case 3: Low scores should NOT trigger
    print("  Case 3: All low scores")
    result3 = sar_engine.predict({
        'fraud_anomaly_score': 0.2,
        'delinquency_score': 0.2,
        'behavior_deviation_score': 0.2,
        'stress_risk_score': 0.2
    })
    print(f"    SAR triggered: {result3.get('sar_flag')}")
    
    # Validate logic
    if result1.get('sar_flag') and not result3.get('sar_flag'):
        validation_results["sar_logic"] = "PASS"
        print("[OK] SAR logic: PASS")
    else:
        validation_results["sar_logic"] = "FAIL"
        errors.append("SAR logic behaving unexpectedly")
        
except Exception as e:
    validation_results["sar_logic"] = "FAIL"
    errors.append(f"SAR logic error: {str(e)}")
    print(f"[ERROR] {e}")

# ============================================================================
# STEP 7: RANGE VALIDATION
# ============================================================================
print("\n[STEP 7/8] RANGE VALIDATION")
print("-" * 80)

try:
    # Check all scores are in [0, 1]
    all_valid = True
    
    if not (0 <= delinq_score <= 1):
        print(f"[ERROR] Delinquency score out of range: {delinq_score}")
        all_valid = False
    
    if not (0 <= fraud_score <= 1):
        print(f"[ERROR] Fraud score out of range: {fraud_score}")
        all_valid = False
    
    if not (0 <= behavior_score <= 1):
        print(f"[ERROR] Behavior score out of range: {behavior_score}")
        all_valid = False
    
    if not (0 <= stress_score <= 1):
        print(f"[ERROR] Stress score out of range: {stress_score}")
        all_valid = False
    
    if all_valid:
        validation_results["range_validation"] = "PASS"
        print("[OK] All scores in valid range [0, 1]")
    else:
        validation_results["range_validation"] = "FAIL"
        errors.append("Some scores out of range")
        
except Exception as e:
    validation_results["range_validation"] = "FAIL"
    errors.append(f"Range validation error: {str(e)}")
    print(f"[ERROR] {e}")

# ============================================================================
# STEP 8: PERFORMANCE CHECK
# ============================================================================
print("\n[STEP 8/8] PERFORMANCE BENCHMARK")
print("-" * 80)

try:
    # Measure prediction time
    start_time = time.time()
    
    delinq_result = delinquency_service.predict(sample_features)
    fraud_result = fraud_service.predict(sample_features)
    behavior_result = behavior_service.predict(sample_features)
    stress_result = stress_service.predict(sample_features)
    
    elapsed_ms = (time.time() - start_time) * 1000
    
    print(f"  Total inference time: {elapsed_ms:.2f}ms")
    
    if elapsed_ms < 300:
        validation_results["performance"] = "PASS"
        print(f"[OK] Performance: PASS (< 300ms)")
    else:
        validation_results["performance"] = "FAIL"
        errors.append(f"Inference too slow: {elapsed_ms:.2f}ms")
        print(f"[WARNING] Performance: Slower than target")
        
except Exception as e:
    validation_results["performance"] = "FAIL"
    errors.append(f"Performance check error: {str(e)}")
    print(f"[ERROR] {e}")

# ============================================================================
# FINAL REPORT
# ============================================================================
print("\n" + "=" * 80)
print("VALIDATION REPORT")
print("=" * 80)

# Determine overall status
passed = sum(1 for v in validation_results.values() if v == "PASS")
failed = sum(1 for v in validation_results.values() if v == "FAIL")
total = len([k for k in validation_results.keys() if k != "overall_system_status"])

if failed == 0:
    validation_results["overall_system_status"] = "HEALTHY"
elif failed <= 2:
    validation_results["overall_system_status"] = "NEEDS ATTENTION"
else:
    validation_results["overall_system_status"] = "CRITICAL"

print(f"\nRESULTS: {passed}/{total} tests passed\n")

for key, value in validation_results.items():
    status_symbol = "[OK]" if value == "PASS" else ("[ERROR]" if value == "FAIL" else "[INFO]")
    print(f"  {status_symbol} {key.replace('_', ' ').title()}: {value}")

if errors:
    print(f"\nERRORS FOUND ({len(errors)}):")
    for i, error in enumerate(errors, 1):
        print(f"  {i}. {error}")
else:
    print(f"\n[OK] No errors detected!")

print("\n" + "=" * 80)
print(f"OVERALL SYSTEM STATUS: {validation_results['overall_system_status']}")
print("=" * 80)

# Save report
report_path = Path(__file__).parent / "validation_report.json"
with open(report_path, 'w') as f:
    json.dump({
        "validation_results": validation_results,
        "errors": errors,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }, f, indent=2)

print(f"\nReport saved to: {report_path}")
