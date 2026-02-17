"""
Enterprise Risk Intelligence Platform - Verification Test
Tests all 8 new services and comprehensive risk intelligence.
"""
import requests
import json
from pprint import pprint

BASE_URL = "http://localhost:8000"

def test_enterprise_prediction():
    """Test comprehensive enterprise prediction with all services."""
    print("\n" + "="*60)
    print("TEST 1: ENTERPRISE RISK PREDICTION")
    print("="*60)
    
    # Test Case 1: Low Risk Customer
    low_risk_customer = {
        "customer_id": "CUST_LOW_001",
        "features": {
            "income": 100000,
            "monthly_emi": 5000,
            "monthly_expense": 20000,
            "credit_utilization": 0.15,
            "savings": 50000,
            "balance": 80000
        }
    }
    
    # Test Case 2: High Risk Customer
    high_risk_customer = {
        "customer_id": "CUST_HIGH_001",
        "features": {
            "income": 30000,
            "monthly_emi": 18000,
            "monthly_expense": 15000,
            "credit_utilization": 0.92,
            "savings": 500,
            "balance": 1000
        }
    }
    
    for test_case in [low_risk_customer, high_risk_customer]:
        print(f"\n--- Testing: {test_case['customer_id']} ---")
        
        response = requests.post(
            f"{BASE_URL}/api/enterprise/predict_enterprise",
            json=test_case
        )
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"✓ PD Score: {result['risk_scores']['delinquency_score']:.2%}")
            print(f"✓ Stress PD: {result['risk_scores']['stress_pd']:.2%}")
            print(f"✓ Stability: {result['risk_scores']['stability_score']:.2f}")
            print(f"✓ Decision: {result['decision']['decision']}")
            
            # Check risk decomposition
            decomp = result['risk_decomposition']
            print(f"✓ Dominant Factor: {decomp['dominant_factor']}")
            
            # Check counterfactual
            if result['counterfactual']['needs_improvement']:
                print(f"✓ Counterfactual Suggestions: {len(result['counterfactual']['suggestions'])}")
            else:
                print("✓ No counterfactual needed (low risk)")
            
            # Check trajectory
            print(f"✓ Trajectory: {result['trajectory']['trajectory']}")
            
            print("✓ PASS: Enterprise prediction successful")
        else:
            print(f"✗ FAIL: {response.status_code} - {response.text}")

def test_portfolio_summary():
    """Test portfolio analytics."""
    print("\n" + "="*60)
    print("TEST 2: PORTFOLIO SUMMARY")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/api/enterprise/portfolio_summary")
    
    if response.status_code == 200:
        result = response.json()
        metrics = result['portfolio_metrics']
        
        print(f"✓ Total Customers: {metrics['total_customers']}")
        print(f"✓ Average PD: {metrics['avg_pd']:.2%}")
        print(f"✓ Expected Loss: ${metrics['total_expected_loss']:,.2f}")
        print(f"✓ High Risk %: {metrics['high_risk_percentage']:.1f}%")
        
        print("✓ PASS: Portfolio summary retrieved")
    else:
        print(f"✗ FAIL: {response.status_code} - {response.text}")

def test_model_health():
    """Test model health endpoint."""
    print("\n" + "="*60)
    print("TEST 3: MODEL HEALTH & GOVERNANCE")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/api/enterprise/model_health")
    
    if response.status_code == 200:
        result = response.json()
        
        print(f"✓ Model Version: {result['model_version']}")
        print(f"✓ Drift Status: {result['drift_status']}")
        print(f"✓ Total Predictions: {result['total_predictions']}")
        print(f"✓ Average PD: {result['avg_pd']:.2%}")
        
        print("✓PASS: Model health check successful")
    else:
        print(f"✗ FAIL: {response.status_code} - {response.text}")

def test_audit_trail():
    """Test audit logging."""
    print("\n" + "="*60)
    print("TEST 4: AUDIT TRAIL")
    print("="*60)
    
    # Get audit history
    response = requests.get(f"{BASE_URL}/api/enterprise/audit/CUST_HIGH_001")
    
    if response.status_code == 200:
        result = response.json()
        
        print(f"✓ Customer ID: {result['customer_id']}")
        print(f"✓ Total Predictions: {result['total_predictions']}")
        
        if result['history']:
            latest = result['history'][-1]
            print(f"✓ Latest Prediction: {latest['prediction']['delinquency_score']:.2%}")
        
        print("✓ PASS: Audit trail retrieved")
    else:
        print(f"✗ FAIL: {response.status_code} - {response.text}")

def test_dynamic_behavior():
    """Verify outputs are dynamic (different inputs → different outputs)."""
    print("\n" + "="*60)
    print("TEST 5: DYNAMIC BEHAVIOR VERIFICATION")
    print("="*60)
    
    # Two drastically different customers
    customers = [
        {"customer_id": "DYN_001", "features": {"income": 150000, "monthly_emi": 3000, "monthly_expense": 15000, "credit_utilization": 0.1, "savings": 80000, "balance": 100000}},
        {"customer_id": "DYN_002", "features": {"income": 25000, "monthly_emi": 20000, "monthly_expense": 12000, "credit_utilization": 0.98, "savings": 100, "balance": 200}}
    ]
    
    scores = []
    for customer in customers:
        response = requests.post(f"{BASE_URL}/api/enterprise/predict_enterprise", json=customer)
        if response.status_code == 200:
            score = response.json()['risk_scores']['delinquency_score']
            scores.append(score)
            print(f"✓ {customer['customer_id']}: PD = {score:.4f}")
    
    if len(scores) == 2:
        diff = abs(scores[0] - scores[1])
        if diff > 0.1:
            print(f"✓ PASS: Dynamic behavior confirmed (difference: {diff:.4f})")
        else:
            print(f"✗ FAIL: Scores too similar (difference: {diff:.4f})")

if __name__ == "__main__":
    print("\n" + "="*70)
    print("ENTERPRISE RISK INTELLIGENCE PLATFORM - VERIFICATION SUITE")
    print("="*70)
    
    try:
        # Verify server is running
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print(f"✗ Server not responding at {BASE_URL}")
            exit(1)
        
        # Run all tests
        test_enterprise_prediction()
        test_portfolio_summary()
        test_model_health()
        test_audit_trail()
        test_dynamic_behavior()
        
        print("\n" + "="*70)
        print("✓ ALL TESTS COMPLETED")
        print("="*70 + "\n")
        
    except requests.exceptions.ConnectionError:
        print(f"\n✗ ERROR: Cannot connect to {BASE_URL}")
        print("Make sure the backend server is running:")
        print("  cd backend && python app.py")
