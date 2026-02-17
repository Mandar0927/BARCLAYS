import requests
import json
import time

def test_enterprise_prediction():
    url = "http://127.0.0.1:8080/api/enterprise/predict_enterprise"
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
            "risky_spend_ratio": 0.05
        }
    }
    
    print(f"Sending request to {url}...")
    start_time = time.time()
    try:
        response = requests.post(url, json=payload, timeout=45)
        duration = time.time() - start_time
        print(f"Status Code: {response.status_code}")
        print(f"Duration: {duration:.2f} seconds")
        if response.status_code == 200:
            print("Success! Response received.")
            # print(json.dumps(response.json(), indent=2)[:500] + "...")
        else:
            print("Failed.")
            print(response.text)
    except Exception as e:
        duration = time.time() - start_time
        print(f"Error after {duration:.2f}s: {e}")

if __name__ == "__main__":
    test_enterprise_prediction()
