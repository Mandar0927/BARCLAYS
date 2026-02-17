import requests
import json

url = "http://127.0.0.1:8888/predict"
payload = {
    "customer_id": "12345",
    "features": {
        "income": 50000,
        "savings_balance": 15000,
        "monthly_emi": 8000,
        "credit_utilization": 0.5,
        "days_past_due": 5,
        "credit_limit": 50000,
        "credit_used": 25000,
        "expenses": 10000,
        "missed_payments": 0
    }
}

try:
    response = requests.post(url, json=payload)
    print(f"Status Code: {response.status_code}")
    print("Response JSON:")
    print(json.dumps(response.json(), indent=2))
except Exception as e:
    print(f"An error occurred: {e}")
