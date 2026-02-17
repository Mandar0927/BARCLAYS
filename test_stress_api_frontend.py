import requests
import json

def test_stress_api_frontend_keys():
    url = "http://127.0.0.1:8080/predict"
    payload = {
        "customer_id": 12345,
        "features": {
            "balance": 15000,
            "credit_used": 45000,
            "credit_limit": 50000,
            "monthly_emi": 8000,
            "income": 50000,
            "expenses": 25000,
            "salary_delay_days": 5,
            "survival_days": 15,
            "obligation_pressure": 0.16,
            "balance_velocity": -100,
            "expense_volatility": 0.13,
            "risky_spend_ratio": 0.05,
            "credit_utilization": 0.9,
            "transaction_spike_ratio": 1.09
        }
    }
    
    print(f"Testing {url} with frontend keys...")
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
    test_stress_api_frontend_keys()
