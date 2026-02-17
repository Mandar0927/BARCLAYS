"""
API Test Script
Tests the unified Financial Risk & Compliance Intelligence API

Usage: python test_api.py
"""

import requests
import json

API_URL = "http://localhost:5000"

def test_health():
    """Test health check endpoint"""
    print("\n" + "="*60)
    print("TEST 1: Health Check")
    print("="*60)
    
    response = requests.get(f"{API_URL}/api/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
def test_prediction():
    """Test prediction endpoint"""
    print("\n" + "="*60)
    print("TEST 2: Risk Prediction")
    print("="*60)
    
    # Load test request
    with open('test_request.json', 'r') as f:
        test_data = json.load(f)
        
    response = requests.post(
        f"{API_URL}/api/predict",
        json=test_data,
        headers={'Content-Type': 'application/json'}
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
def test_audit_logs():
    """Test audit logs endpoint"""
    print("\n" + "="*60)
    print("TEST 3: Recent Audit Logs")
    print("="*60)
    
    response = requests.get(f"{API_URL}/api/audit/recent?n=5")
    print(f"Status Code: {response.status_code}")
    
    data = response.json()
    print(f"Log Count: {data.get('count')}")
    if data.get('logs'):
        print("\nMost Recent Log:")
        print(json.dumps(data['logs'][-1], indent=2))

if __name__ == '__main__':
    print("\n" + "="*60)
    print("FINANCIAL RISK & COMPLIANCE API TESTS")
    print("="*60)
    print("\nMake sure the API server is running:")
    print("  python backend/app.py")
    print("\n")
    
    try:
        test_health()
        test_prediction()
        test_audit_logs()
        
        print("\n" + "="*60)
        print("ALL TESTS COMPLETED")
        print("="*60 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Could not connect to API server")
        print("Please start the server first: python backend/app.py\n")
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}\n")
