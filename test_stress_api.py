import requests
import json

def test_stress_api():
    url = "http://localhost:8000/predict"
    payload = {
        "customer_id": 12345,
        "features": {
            "current_balance": 15000,
            "current_income": 50000,
            "total_expenses": 25000,
            "credit_utilization": 0.35,
            "emi_amount": 8000,
            "salary_delay_days": 2,
            "failed_autodebits": 0,
            "min_payment_only": 0
        }
    }
    
    print(f"Testing {url}...")
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            data = response.json()
            print("\n[SUCCESS] Received Response")
            print(f"Overall Risk Score: {data.get('overall_risk_score')}")
            print("\nEconomic Stress Scenarios:")
            scenarios = data.get('stress_scenarios', {})
            for name, score in scenarios.items():
                print(f"   --> {name}: {score:.4f}")
        else:
            print(f"\n[ERROR] Status Code: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"\n[ERROR] Request failed: {e}")

if __name__ == "__main__":
    test_stress_api()
