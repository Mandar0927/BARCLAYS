import requests
import json
import time

def test_ensemble_features():
    url = "http://localhost:8000/predict"
    
    # Test Payload
    payload = {
        "customer_id": 888,
        "features": {
            "balance": 15000,
            "credit_utilization": 0.88, # High util
            "income": 5000,
            "expenses": 4800, # Tight cashflow
            "survival_days": 5,
            "obligation_pressure": 0.9,
            "balance_velocity": -200,
            "expense_volatility": 0.4
        }
    }
    
    print("\n[TEST] 1. Ensemble Prediction & Confidence")
    try:
        response = requests.post(url, json=payload)
        data = response.json()
        
        print(f"   Status: {response.status_code}")
        print(f"   Delinquency Score: {data.get('delinquency_score')}")
        print(f"   Confidence Score: {data.get('confidence_score')}")
        print(f"   Confidence Level: {data.get('confidence_level')}")
        print(f"   Ensemble Breakdown: {data.get('ensemble_breakdown')}")
        
    except Exception as e:
        print(f"   [FAIL] Request failed: {e}")

    print("\n[TEST] 2. Scenario Simulation")
    sim_url = "http://localhost:8000/api/simulate"
    sim_payload = {
        "features": payload["features"],
        "income_change_pct": -0.5, # 50% income drop
        "emi_increase_pct": 0.2
    }
    
    try:
        response = requests.post(sim_url, json=sim_payload)
        data = response.json()
        print(f"   Status: {response.status_code}")
        print(f"   Simulated Risk Score: {data.get('delinquency_score')}")
        print(f"   SAR Flag (Simulated): {data.get('sar_flag')}")
    except Exception as e:
        print(f"   [FAIL] Simulation failed: {e}")

    print("\n[TEST] 3. Model Governance Metrics")
    metrics_url = "http://localhost:8000/api/metrics"
    try:
        response = requests.get(metrics_url)
        data = response.json()
        print(f"   Status: {response.status_code}")
        print(f"   Total Predictions Logged: {data.get('total_predictions')}")
        print(f"   SAR Trigger Rate: {data.get('sar_trigger_rate')}")
        print(f"   Model Version: {data.get('version')}")
    except Exception as e:
        print(f"   [FAIL] Metrics failed: {e}")

if __name__ == "__main__":
    test_ensemble_features()
