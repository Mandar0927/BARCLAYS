import requests
import json

url = "http://127.0.0.1:8888/predict"

test_cases = [
    {"name": "Missing customer_id", "payload": {"features": {"income": 50000}}},
    {"name": "Missing features", "payload": {"customer_id": "12345"}},
    {"name": "Empty features", "payload": {"customer_id": "12345", "features": {}}},
    {"name": "Wrong type customer_id (list)", "payload": {"customer_id": [123], "features": {"income": 50000}}},
    {"name": "Integer customer_id (Should be 200 now)", "payload": {"customer_id": 12345, "features": {"income": 50000}}},
    {"name": "Extra field in root", "payload": {"customer_id": "12345", "features": {"income": 50000}, "extra": "field"}},
]

for case in test_cases:
    print(f"Testing: {case['name']}")
    response = requests.post(url, json=case['payload'])
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("Response JSON:")
        print(json.dumps(response.json(), indent=2))
    elif response.status_code == 422:
        print(f"Detail: {json.dumps(response.json(), indent=2)}")
    print("-" * 20)
