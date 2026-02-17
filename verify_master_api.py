import requests
import json
import time

def verify_api():
    url = "http://127.0.0.1:8080/api/predict-risk"
    
    # Test high-risk scenario
    high_risk_payload = {
        "features": {
            "salary_delay": 5,
            "upi_lender_freq": 10,
            "savings_drop_pct": 0.5,
            "failed_debits": 3,
            "utility_delay_days": 8
        }
    }
    
    # Test low-risk scenario
    low_risk_payload = {
        "features": {
            "salary_delay": 0,
            "upi_lender_freq": 0,
            "savings_drop_pct": 0.05,
            "failed_debits": 0,
            "utility_delay_days": 0
        }
    }
    
    scenarios = [
        ("High Risk", high_risk_payload),
        ("Low Risk", low_risk_payload)
    ]
    
    print("\n" + "="*40)
    print("MASTER PLAN API VERIFICATION")
    print("="*40)
    
    for name, payload in scenarios:
        print(f"\nTesting Scenario: {name}")
        try:
            response = requests.post(url, json=payload, timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"[SUCCESS] Status: 200")
                print(f"Risk Score: {data.get('score')}")
                print(f"Reasons: {data.get('reasons')}")
            else:
                print(f"[FAILURE] Status: {response.status_code}")
                print(response.text)
        except Exception as e:
            print(f"[ERROR] Could not connect to server: {e}")
            print("Make sure the backend is running on http://127.0.0.1:8080")
            break

if __name__ == "__main__":
    verify_api()
