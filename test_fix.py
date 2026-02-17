import requests
import json
import time

def test_fix():
    url = "http://127.0.0.1:8085/api/enterprise/predict_enterprise"
    
    # Payload with frontend keys (missing some model keys like net_cashflow which should be derived)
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
            # Features that were previously passed but not used or needed derivation
            "obligation_pressure": 0.16, 
            "credit_utilization": 0.9,
            "failed_autodebits": 2,
            "min_payment_only": 1,
            "savings": 5000,
            "monthly_expense": 20000
        }
    }
    
    print(f"Testing {url}...")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    start_time = time.time()
    try:
        response = requests.post(url, json=payload, timeout=30)
        duration = time.time() - start_time
        print(f"Request took: {duration:.2f}s")
        
        if response.status_code == 200:
            data = response.json()
            print("\n[SUCCESS] Received Response")
            print(json.dumps(data, indent=2))
            
            # Validation
            risk_scores = data.get('risk_scores', {})
            delinquency_score = risk_scores.get('delinquency_score')
            
            print("\n---------------------------------------------------")
            print(f"Delinquency Score: {delinquency_score}")
            
            if delinquency_score > 0.0:
                print("✅ PASS: Delinquency score is non-zero (Feature Engineering working!)")
            else:
                print("❌ FAIL: Delinquency score is 0.0 (Feature Mismatch still exists!)")
                
            stability_score = risk_scores.get('stability_score')
            print(f"Stability Score: {stability_score}")
            
        else:
            print(f"\n[ERROR] Status Code: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"\n[ERROR] Request failed: {e}")

if __name__ == "__main__":
    test_fix()
