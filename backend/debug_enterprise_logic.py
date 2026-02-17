import sys
import os
import asyncio
import traceback
import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path

# Add current directory to path
sys.path.append(os.getcwd())

try:
    import config
    from model_registry import model_registry
    from routes.enterprise import initialize_enterprise_services, predict_enterprise_risk
    from schemas.request_schema import CustomerRiskRequest
except ImportError:
    # If run from backend directory
    sys.path.append(os.path.dirname(os.getcwd()))
    import config
    from model_registry import model_registry
    from routes.enterprise import initialize_enterprise_services, predict_enterprise_risk
    from schemas.request_schema import CustomerRiskRequest

async def debug_logic():
    print("=== STARTING HYPER-ROBUST DEBUG SCRIPT ===")
    
    try:
        # 0. Path Verification
        print(f"Current Working Directory: {os.getcwd()}")
        print(f"Config MODELS_DIR: {config.MODELS_DIR}")
        print(f"FEATURE_COLUMNS_PATH: {config.FEATURE_COLUMNS_PATH}")
        print(f"File exists? {config.FEATURE_COLUMNS_PATH.exists()}")
        
        # 1. Load Models
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Loading models...")
        model_registry.load_all_models()
        
        # 2. Check Registry
        print(f"Registry Loads status: {model_registry._models_loaded}")
        print(f"Registry feature_columns type: {type(model_registry.feature_columns)}")
        if model_registry.feature_columns is not None:
            print(f"Registry feature_columns count: {len(model_registry.feature_columns)}")
        else:
            print("Registry feature_columns is STILL NONE after load_all_models()")

        # 3. Initialize Enterprise Services
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Initializing Enterprise Services...")
        initialize_enterprise_services()
        
        # 4. Prepare Mock Request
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
                "obligation_pressure": 0.16,
                "credit_utilization": 0.9,
                "failed_autodebits": 2,
                "min_payment_only": 1,
                "savings": 5000,
                "monthly_expense": 20000
            }
        }
        
        request = CustomerRiskRequest(**payload)
        
        # 5. Run Prediction Logic
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Running predict_enterprise_risk()...")
        result = await predict_enterprise_risk(request)
        
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] [SUCCESS] Result keys: {list(result.keys())}")
        
    except Exception as e:
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] [ERROR] Exception caught in debug script:")
        print(str(e))
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(debug_logic())
