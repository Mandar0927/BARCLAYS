import requests
import json

# Test backend health
print("=" * 70)
print("TESTING FRONTEND-BACKEND INTEGRATION")
print("=" * 70)

# 1. Test health endpoint
print("\n[1/3] Testing /health endpoint...")
try:
    response = requests.get("http://localhost:8080/health", timeout=5)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"[OK] Backend Status: {data.get('status')}")
        print(f"[OK] Models Loaded: {data.get('models_loaded')}")
        print(f"[OK] API Version: {data.get('version')}")
    else:
        print(f"[ERROR] Health check failed")
except Exception as e:
    print(f"[ERROR] Error: {e}")

# 2. Test predict endpoint with sample data
print("\n[2/3] Testing /predict endpoint...")
sample_data = {
    "customer_id": 12345,
    "features": {
        "balance": 15000.0,
        "credit_used": 45000.0,
        "credit_limit": 50000.0,
        "monthly_emi": 8000.0,
        "income": 50000.0,
        "expenses": 25000.0,
        "salary_delay_days": 5.0,
        "survival_days": 15.0,
        "obligation_pressure": 0.16,
        "balance_velocity": -100.0,
        "expense_volatility": 0.13,
        "risky_spend_ratio": 0.05,
        "credit_utilization": 0.9,
        "transaction_spike_ratio": 1.09
    }
}

try:
    response = requests.post("http://localhost:8080/predict", 
                            json=sample_data, 
                            timeout=30)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"\n[OK] RISK ASSESSMENT RESULTS:")
        print(f"  Customer ID: {data.get('customer_id')}")
        print(f"  Overall Risk Score: {data.get('overall_risk_score', 0)*100:.1f}%")
        print(f"  Overall Risk Band: {data.get('overall_risk_band')}")
        print(f"\n  Individual Scores:")
        print(f"    - Delinquency: {data.get('delinquency_score', 0)*100:.1f}%")
        print(f"    - Fraud Anomaly: {data.get('fraud_anomaly_score', 0)*100:.1f}%")
        print(f"    - Behavior Deviation: {data.get('behavior_deviation_score', 0)*100:.1f}%")
        print(f"    - Stress Risk: {data.get('stress_risk_score', 0)*100:.1f}%")
        print(f"\n  SAR Triggered: {data.get('sar_flag')}")
        if data.get('sar_flag'):
            print(f"  SAR Reason: {data.get('sar_reason')}")
        
        if data.get('top_risk_drivers'):
            print(f"\n  Top 3 Risk Drivers (SHAP):")
            for i, driver in enumerate(data.get('top_risk_drivers')[:3], 1):
                print(f"    {i}. {driver.get('feature')}: {driver.get('importance'):.4f}")
    else:
        print(f"[ERROR] Prediction failed: {response.text}")
except Exception as e:
    print(f"[ERROR] Error: {e}")

# 3. Check frontend access
print("\n[3/3] Frontend Accessibility...")
try:
    response = requests.get("http://localhost:5190", timeout=5)
    if response.status_code == 200:
        print(f"[OK] Frontend accessible at http://localhost:5190")
        print(f"[OK] HTML loaded ({len(response.text)} bytes)")
    else:
        print(f"[ERROR] Frontend returned: {response.status_code}")
except Exception as e:
    print(f"[ERROR] Frontend error: {e}")

print("\n" + "=" * 70)
print("INTEGRATION TEST COMPLETE")
print("=" * 70)
print("\nACCESS POINTS:")
print(f"  Frontend: http://localhost:5190")
print(f"  Backend API: http://localhost:8080")
print(f"  API Docs: http://localhost:8080/docs")
print("\nDEMO FLOW:")
print("  1. Open http://localhost:5190 in browser")
print("  2. Click 'Risk Assessment' in navbar")
print("  3. Click 'Sample Data' button")
print("  4. Click 'Analyze Risk'")
print("  5. See all 5 ML models + SAR + SHAP results!")
print("=" * 70)
