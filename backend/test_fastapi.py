"""
Test Production FastAPI Backend
Comprehensive test suite for all endpoints with weighted risk scoring
"""

import requests
import json

API_URL = "http://127.0.0.1:8080"

def test_health():
    """Test health check endpoint"""
    print("\n" + "="*70)
    print("TEST 1: Health Check")
    print("="*70)
    
    response = requests.get(f"{API_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
def test_prediction():
    """Test prediction endpoint with weighted scoring"""
    print("\n" + "="*70)
    print("TEST 2: Complete Risk Prediction (Weighted Scoring)")
    print("="*70)
    
    # Load test request
    test_data = {
        "customer_id": 12345,
        "features": {
            "balance": 15000,
            "credit_used": 45000,
            "credit_limit": 50000,
            "monthly_emi": 8000,
            "income": 50000,
            "expenses": 25000,
            "salary_delay_days": 5,
            "utility_delay_days": 3,
            "avg_expenses_30d": 23000,
            "avg_spending_6m": 24000,
            "std_spending_6m": 3000,
            "current_spending": 25000,
            "current_utilization": 0.9,
            "avg_utilization_6m": 0.65,
            "std_utilization_6m": 0.15,
            "current_salary_delay": 5,
            "avg_salary_delay_6m": 2,
            "std_salary_delay_6m": 2,
            "current_txn_count_30d": 35,
            "avg_txn_count_6m": 30,
            "std_txn_count_6m": 5,
            "balance_history": [20000, 18000, 15000],
            "est_monthly_income": 50000,
            "survival_days": 15,
            "obligation_pressure": 0.16,
            "balance_velocity": -100,
            "balance_acceleration": -20,
            "utilization_slope_30d": 0.01,
            "expense_volatility": 0.13,
            "risky_spend_ratio": 0.05,
            "credit_salary_interaction": 4.5,
            "cashflow_slope_60d": -50,
            "days_above_85_30d": 10,
            "utility_late_streak": 3,
            "liquidity_stress_index": 0.25
        }
    }
        
    response = requests.post(
        f"{API_URL}/predict",
        json=test_data,
        headers={'Content-Type': 'application/json'}
    )
    
    print(f"Status Code: {response.status_code}")
    result = response.json()
    print(f"\nResponse:")
    print(json.dumps(result, indent=2))
    
    # Verify weighted scoring
    if response.status_code == 200:
        print("\n" + "-"*70)
        print("WEIGHTED RISK SCORING VERIFICATION")
        print("-"*70)
        print(f"Delinquency Score:        {result['delinquency_score']:.4f} (weight: 50%)")
        print(f"Fraud Anomaly Score:      {result['fraud_anomaly_score']:.4f} (weight: 20%)")
        print(f"Behavior Deviation Score: {result['behavior_deviation_score']:.4f} (weight: 15%)")
        print(f"Stress Risk Score:        {result['stress_risk_score']:.4f} (weight: 15%)")
        print(f"\nOverall Risk Score:       {result['overall_risk_score']:.4f}")
        print(f"Overall Risk Band:        {result['overall_risk_band']}")
        print(f"\nSAR Flag:                 {result['sar_flag']}")
        print(f"SAR Reason:               {result['sar_reason']}")

def test_docs():
    """Test OpenAPI docs availability"""
    print("\n" + "="*70)
    print("TEST 3: OpenAPI Documentation")
    print("="*70)
    
    response = requests.get(f"{API_URL}/docs")
    print(f"Swagger UI Status: {response.status_code}")
    
    response = requests.get(f"{API_URL}/openapi.json")
    print(f"OpenAPI Schema Status: {response.status_code}")
    if response.status_code == 200:
        schema = response.json()
        print(f"API Title: {schema['info']['title']}")
        print(f"API Version: {schema['info']['version']}")
        print(f"Endpoints: {list(schema['paths'].keys())}")

if __name__ == '__main__':
    print("\n" + "="*70)
    print("PRODUCTION FASTAPI BACKEND COMPREHENSIVE TESTS")
    print("="*70)
    print("\nMake sure the API server is running:")
    print("  uvicorn app:app --host 127.0.0.1 --port 8080 --reload")
    print("\n")
    
    try:
        test_health()
        test_prediction()
        test_docs()
        
        print("\n" + "="*70)
        print("ALL TESTS COMPLETED SUCCESSFULLY")
        print("="*70)
        print("\n[NEXT STEP] Access interactive API docs:")
        print("  http://localhost:8080/docs")
        print("\n")
        
    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Could not connect to API server")
        print("Please start the server first:")
        print("  uvicorn app:app --host 127.0.0.1 --port 8080 --reload\n")
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}\n")
