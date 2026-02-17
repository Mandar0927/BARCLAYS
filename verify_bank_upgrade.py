import requests
import json
import sys

BASE_URL = "http://localhost:8000"

def test_metrics():
    print("\n--- Testing Metrics Endpoint ---")
    try:
        response = requests.get(f"{BASE_URL}/api/metrics")
        if response.status_code == 200:
            print("SUCCESS: Metrics endpoint reachable.")
            print(json.dumps(response.json(), indent=2))
        else:
            print(f"FAILURE: Status {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"ERROR: {e}")

def test_simulation():
    print("\n--- Testing Simulation Endpoint ---")
    payload = {
        "features": {
            "income": 50000,
            "monthly_emi": 8000,
            "credit_utilization": 0.3,
            "age": 30,
            "loan_tenure_months": 24
        },
        "income_change_pct": -0.2, # 20% drop
        "emi_increase_pct": 0.0,
        "interest_rate_change": 0.0
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/simulate", json=payload)
        if response.status_code == 200:
            print("SUCCESS: Simulation endpoint reachable.")
            data = response.json()
            print(f"Overall Risk Score: {data.get('overall_risk_score')}")
            if 'stress_scenarios' in data:
                print("Stress Scenarios present.")
            else:
                print("WARNING: Stress scenarios missing.")
        else:
            print(f"FAILURE: Status {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    test_metrics()
    test_simulation()
