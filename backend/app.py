"""
Production FastAPI Backend
Financial Risk & Compliance Intelligence Engine

Enterprise-grade ML platform with:
- Pre-Delinquency Risk Assessment (Ensemble)
- Fraud Anomaly Detection  
- Behavioral Deviation Analysis
- Economic Stress Simulation
- Automated SAR Triggers
- Explainable AI (SHAP)
- Comprehensive Audit Logging
"""

import uvicorn
import asyncio
import pandas as pd
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from fastapi import FastAPI, HTTPException, status, Depends, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse
from contextlib import asynccontextmanager
from datetime import datetime
import traceback
import hashlib
from typing import Dict, Any, List, Optional

# Import config and registry
import config
from model_registry import model_registry

# Import schemas
from schemas.request_schema import CustomerRiskRequest, SimulationRequest
from schemas.response_schema import (
    RiskPredictionResponse,
    HealthResponse,
    AuditLogsResponse,
    FeatureImportance,
    ModelMetricsResponse
)

# Import services
from services.delinquency_service import DelinquencyService
from services.fraud_service import FraudService
from services.behavior_service import BehaviorAnalysisService
from services.stress_service import StressSimulationService
from services.sar_service import SAREngine
from services.audit_logger import audit_logger
from services.explainability_service import get_explainability_service

# Import New ML Engines
from ml.ensemble_engine import EnsemblePredictor
from ml.drift_engine import DriftDetector
from ml.anomaly_engine import AnomalyDetector

# Import utilities
from utils.feature_pipeline import (
    calculate_weighted_risk_score,
    determine_risk_band,
    create_feature_vector
)

# Global services
delinquency_service = None
fraud_service = None
behavior_service = None
stress_service = None
sar_engine = None
ensemble_engine = None
drift_detector = None
anomaly_detector = None
explainer_service = None

# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events"""
    global delinquency_service, fraud_service, behavior_service
    global stress_service, sar_engine
    global ensemble_engine, drift_detector, anomaly_detector
    global explainer_service
    
    # Startup: Load all models
    print("\n" + "="*70)
    print(f"[{datetime.now().strftime('%H:%M:%S')}] FINANCIAL RISK & COMPLIANCE INTELLIGENCE ENGINE STARTUP")
    print("="*70)
    model_registry.load_all_models()
    
    # NEW: Initialize ML Engines
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Initializing ML Engines...")
    ensemble_engine = EnsemblePredictor(model_dir=str(config.MODELS_DIR))
    ensemble_engine.load_models()
    
    drift_detector = DriftDetector(baseline_stats={}) # TODO: Load baseline stats
    
    anomaly_detector = AnomalyDetector(model_dir=str(config.MODELS_DIR))
    anomaly_detector.load_model()
    
    # Initialize Legacy Services with enhancements
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Initializing Services...")
    ensemble_data = model_registry.get_delinquency_ensemble()
    feature_stats = model_registry.get_feature_stats()
    calibrated_stack = model_registry.calibrated_stack
    optimal_threshold = model_registry.optimal_threshold
    
    # Update drift detector with loaded stats if available
    if feature_stats:
        drift_detector.update_baseline(feature_stats)
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Initializing DelinquencyService...")
    delinquency_service = DelinquencyService(
        ensemble_models=ensemble_data,
        feature_stats=feature_stats,
        calibrated_model=calibrated_stack,
        optimal_threshold=optimal_threshold,
        ensemble_predictor=ensemble_engine # Inject new engine
    )
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Initializing FraudService...")
    fraud_service = FraudService(model=model_registry.get_fraud_model())
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Initializing BehaviorAnalysisService...")
    behavior_service = BehaviorAnalysisService()
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Initializing StressSimulationService...")
    stress_service = StressSimulationService(
        model=model_registry.get_delinquency_model(),
        delinquency_service=delinquency_service
    )
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Initializing SAREngine & AuditLogger...")
    sar_engine = SAREngine()
    
    explainer_service = get_explainability_service()
    
    # Initialize SHAP explainer
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Initializing SHAP Explainer (this might take time)...")
    if ensemble_engine and ensemble_engine.xgb_model:
        explainer_service.initialize_explainer(
            model=ensemble_engine.xgb_model,
            feature_names=ensemble_engine.feature_names
        )
        print(f"[{datetime.now().strftime('%H:%M:%S')}] SHAP Explainer initialized with active Ensemble XGBoost.")
    else:
        explainer_service.initialize_explainer()
        print(f"[{datetime.now().strftime('%H:%M:%S')}] SHAP Explainer initialized with fallback registry model.")
    
    # Initialize Enterprise Services (Phase 4)
    try:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Initializing Enterprise Services...")
        from routes.enterprise import initialize_enterprise_services
        initialize_enterprise_services()
    except ImportError:
        pass
    except Exception as e:
        print(f"[ERROR] Enterprise services initialization failed: {e}")
    
    print("\n[OK] All services initialized")
    print("="*70)
    print(f"[{datetime.now().strftime('%H:%M:%S')}] API Server ready | Version: {config.API_VERSION}")
    print(f"Access docs at: http://localhost:8888/docs")
    print("="*70 + "\n")
    
    yield  # Server runs here
    print("\n[SHUTDOWN] Cleaning up resources...")

# Create FastAPI app
app = FastAPI(
    title=config.API_TITLE,
    version=config.API_VERSION,
    description=config.API_DESCRIPTION,
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    import traceback
    print(f"\n[GLOBAL ERROR] {request.method} {request.url}")
    traceback.print_exc()
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": str(exc), "traceback": traceback.format_exc()},
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    import json
    errors = exc.errors()
    # Deeply convert errors to serializable format
    def make_serializable(obj):
        if isinstance(obj, list):
            return [make_serializable(item) for item in obj]
        if isinstance(obj, dict):
            return {k: make_serializable(v) for k, v in obj.items()}
        if isinstance(obj, Exception):
            return str(obj)
        return obj

    serializable_errors = make_serializable(errors)
    print(f"\n[VALIDATION ERROR] {request.method} {request.url}")
    print(f"Errors: {json.dumps(serializable_errors, indent=2)}")
    try:
        body = await request.body()
        print(f"Body: {body.decode()}")
    except:
        print("Body: (could not read)")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": serializable_errors, "body": str(exc.body)},
    )

@app.middleware("http")
async def log_requests(request: Request, call_next):
    import time
    import json
    start_time = time.time()
    path = request.url.path
    method = request.method
    
    # Try to capture body for debugging
    body_content = b""
    if path == "/predict":
        try:
            body_content = await request.body()
        except:
            pass

    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    
    print(f"[API] {method} {path} - {response.status_code} ({process_time:.2f}ms)")
    
    if response.status_code >= 400 and body_content:
        try:
            print(f"Request Body: {body_content.decode()}")
        except:
             print("Request Body: (non-utf8)")
             
    return response

# Health check endpoint
@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """Health check with ensemble status"""
    status_info = model_registry.get_status()
    # Add new engine status
    status_info['ensemble_engine'] = 'active' if ensemble_engine else 'inactive'
    status_info['drift_engine'] = 'active' if drift_detector else 'inactive'
    
    return HealthResponse(
        status="healthy" if status_info.get("delinquency_xgb_loaded") else "degraded",
        models_loaded=status_info.get("delinquency_xgb_loaded", False),
        version=config.API_VERSION,
        model_status=status_info
    )

# Metrics endpoint
@app.get("/api/metrics", response_model=ModelMetricsResponse, tags=["Governance"])
async def get_model_metrics():
    """Get high-level model performance and governance metrics"""
    try:
        logs = audit_logger.get_recent_logs(100)
        total_preds = len(logs)
        sar_triggers = sum(1 for log in logs if str(log.get('sar_flag')).lower() == 'true')
        sar_rate = sar_triggers / total_preds if total_preds > 0 else 0
        
        avg_score = 0
        if total_preds > 0:
            scores = [float(log.get('delinquency_score', 0)) for log in logs]
            avg_score = sum(scores) / total_preds
        
        # Drift status from engine (simplified for metrics endpoint)
        # Ideally we'd persist drift state
        drift_detected = False
        drift_details = [] 
        
        return ModelMetricsResponse(
            total_predictions=total_preds,
            sar_trigger_rate=round(sar_rate, 4),
            avg_risk_score=round(avg_score, 4),
            model_drift_alert=drift_detected,
            drift_details=drift_details,
            version=config.MODEL_VERSION
        )
    except Exception as e:
        print(f"[ERROR] Metrics failed: {e}")
        raise HTTPException(500, detail=str(e))

# Simulation endpoint (UPDATED)
@app.post("/api/simulate", response_model=RiskPredictionResponse, tags=["Risk Assessment"])
async def simulate_scenario(request: Request):
    """Interactive granular scenario simulation"""
    try:
        body = await request.json()
        features = body.get('features', {})
        adjustments = body.get('adjustments', {}) # Granular adjustments
        
        # Check if legacy request format
        if 'income_change_pct' in body:
             # Legacy mapping could be done here, but let's assume frontend sends new format
             pass

        # Use new generic granular simulation
        sim_result = stress_service.predict_granular(features, adjustments)
        
        # Construct full response with simulated data
        # We need to minimally populate other fields
        prob = sim_result['simulated_score']
        
        # Build fake response components for the simulation view
        response = RiskPredictionResponse(
            customer_id=body.get('customer_id', 999),
            delinquency_score=round(prob, 4),
            fraud_anomaly_score=0.0,
            fraud_risk_level='LOW',
            behavior_deviation_score=0.0,
            stress_risk_score=round(prob, 4), # In sim, this is main score
            overall_risk_score=round(prob, 4),
            overall_risk_band=determine_risk_band(prob),
            confidence_score=0.9,
            confidence_level='HIGH',
            ensemble_breakdown={'Simulated': prob},
            drift_report={},
            sar_flag=False,
            sar_reason='',
            top_risk_drivers=[], # Could calculate SHAP here if needed
            intervention='Simulation - Action Pending',
            stress_scenarios={},
            model_version=config.MODEL_VERSION,
            timestamp=datetime.now().isoformat()
        )
        return response
        
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(500, detail=str(e))

# Main prediction endpoint (UPDATED)
@app.post("/predict", response_model=RiskPredictionResponse, tags=["Risk Assessment"])
async def predict_risk(request: CustomerRiskRequest, is_simulation: bool = False):
    """Complete risk assessment with ensemble, drift, and anomaly detection"""
    try:
        customer_id = request.customer_id
        features = request.features
        
        # 0. Canonicalize Features (New Standardization Layer)
        from utils.feature_pipeline import canonicalize_features
        features = canonicalize_features(features)
        
        # 1. Anomaly Detection (Forensic Layer)
        anomaly_result = {'is_anomaly': False, 'anomaly_score': 0.0}
        if anomaly_detector:
             # Convert features dict to DF efficiently
             # Assuming single row
             ft_df = pd.DataFrame([features])
             # Ensure numeric
             ft_df = ft_df.select_dtypes(include=[np.number])
             if not ft_df.empty:
                anomaly_result = anomaly_detector.detect(ft_df)

        # 2. Drift Detection
        drift_report = {}
        if drift_detector and not is_simulation:
             # Similar DF conversion
             ft_df = pd.DataFrame([features])
             # Check drift acts on batch usually, but can check single point Z-score
             drift_report = drift_detector.check_drift(ft_df)
             # Add to buffer
             drift_detector.add_prediction(features)

        # 3. Parallel Service Execution
        loop = asyncio.get_running_loop()
        
        # Delinquency (Ensemble)
        task_delinquency = loop.run_in_executor(None, delinquency_service.predict, features)
        task_fraud = loop.run_in_executor(None, fraud_service.predict, features)
        task_behavior = loop.run_in_executor(None, behavior_service.predict, features)
        
        delinquency_result, fraud_result, behavior_result = await asyncio.gather(
            task_delinquency, task_fraud, task_behavior
        )

        # Stress (Skip in sim to avoid loops or simplify)
        stress_result = await loop.run_in_executor(None, stress_service.predict, features)

        fraud_score = fraud_result.get('fraud_anomaly_score', 0.0)
        
        # 4. Overall Risk Aggregation (Hardened)
        overall_risk_score = calculate_weighted_risk_score(
            delinquency_score=delinquency_result.get('delinquency_score', 0.0),
            fraud_score=fraud_score,
            behavior_score=behavior_result.get('behavior_deviation_score', 0.0),
            stress_score=stress_result.get('stress_risk_score', 0.0)
        )
        
        # 5. SAR Trigger Evaluation
        # Incorporate new Anomaly Detection result
        sar_inputs = {
            'fraud_anomaly_score': fraud_score,
            'delinquency_score': delinquency_result.get('delinquency_score', 0.0),
            'behavior_deviation_score': behavior_result.get('behavior_deviation_score', 0.0),
            'stress_risk_score': stress_result.get('stress_risk_score', 0.0),
            'forensic_anomaly_score': anomaly_result.get('anomaly_score', 0.0),
            'is_forensic_anomaly': anomaly_result.get('is_anomaly', False)
        }
        sar_result = sar_engine.predict(sar_inputs)
        
        # 6. SHAP Explainability
        top_drivers = []
        try:
            from concurrent.futures import TimeoutError as FuturesTimeoutError
            def get_shap_features():
                X_df = delinquency_service.build_delinquency_features(features, fraud_score)
                return explainer_service.get_top_features(X_df, top_n=5)
            
            with ThreadPoolExecutor() as executor:
                future = executor.submit(get_shap_features)
                try:
                     # Increased timeout for better UX, though frontend should handle loading
                    top_drivers = future.result(timeout=3.0) 
                except FuturesTimeoutError:
                    print("[WARN] SHAP timeout")
                    top_drivers = []
        except Exception as e:
            print(f"[WARN] SHAP generation failed: {e}")
            top_drivers = []
        
        if not top_drivers:
            top_drivers = delinquency_result.get('top_risk_drivers', [])

        intervention = delinquency_result.get('intervention', 'Review Required')

        # Build response
        response = RiskPredictionResponse(
            customer_id=customer_id,
            delinquency_score=round(delinquency_result.get('delinquency_score', 0.0), 4),
            fraud_anomaly_score=round(fraud_score, 4),
            fraud_risk_level=fraud_result.get('fraud_risk_level', 'LOW'),
            behavior_deviation_score=round(behavior_result.get('behavior_deviation_score', 0.0), 4),
            stress_risk_score=round(stress_result.get('stress_risk_score', 0.0), 4),
            overall_risk_score=round(overall_risk_score, 4),
            overall_risk_band=determine_risk_band(overall_risk_score),
            intervention=intervention,
            confidence_score=round(delinquency_result.get('confidence_score', 0.0), 4),
            confidence_level=delinquency_result.get('confidence_level', 'LOW'),
            ensemble_breakdown=delinquency_result.get('ensemble_breakdown'),
            drift_report=drift_report, # NEW: Drift Report
            sar_flag=sar_result.get('sar_flag', False),
            sar_reason=sar_result.get('sar_reason', ''),
            top_risk_drivers=[FeatureImportance(**driver) for driver in top_drivers],
            stress_scenarios=stress_result.get('scenarios', {}),
            behavioral_details={
                'spending_deviation': behavior_result.get('spending_deviation', 0.0),
                'utilization_deviation': behavior_result.get('utilization_deviation', 0.0),
                'salary_delay_deviation': behavior_result.get('salary_delay_deviation', 0.0),
                'transaction_frequency_deviation': behavior_result.get('transaction_frequency_deviation', 0.0)
            },
            model_version=config.MODEL_VERSION,
            timestamp=datetime.now().isoformat()
        )
        
        # Logging
        audit_logger.log_prediction(response.model_dump())
        return response
        
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(500, detail=str(e))

@app.post("/api/download-report", tags=["Compliance"])
async def download_report(request: Request):
    """Generates immutable forensic report with SHA256 hash"""
    try:
        body = await request.json()
        customer_id = body.get('customer_id', 'UNKNOWN')
        risk_data = body.get('risk_data', {})
        
        # Generate Report Content (Markdown)
        timestamp = datetime.now().isoformat()
        report_content = f"""
# FINANCIAL FORENSIC RISK REPORT
**Confidential | Internal Use Only**

**Date:** {timestamp}
**Customer ID:** {customer_id}
**Report ID:** {hashlib.md5((str(customer_id)+timestamp).encode()).hexdigest()[:12].upper()}

## 1. Executive Summary
The subject has been analyzed using an Ensemble ML Model comprising XGBoost, LightGBM, and Logistic Regression.
**Overall Risk Band:** {risk_data.get('overall_risk_band', 'N/A')}
**Risk Score:** {risk_data.get('overall_risk_score', 'N/A')}
**Ensemble Confidence:** {risk_data.get('confidence_score', 'N/A')}

## 2. Forensic Analysis
**Fraud Anomaly Score:** {risk_data.get('fraud_anomaly_score', 'N/A')}
**Behavioral Deviation:** {risk_data.get('behavior_deviation_score', 'N/A')}
**SAR Trigger Status:** {'[FLAGGED]' if risk_data.get('sar_flag') else '[CLEAN]'}

## 3. Drift & Anomaly Detection
**Model Drift Status:** {'DRIFT DETECTED' if risk_data.get('drift_report', {}).get('is_drift_detected') else 'STABLE'}
**Anomaly Check:** {risk_data.get('sar_reason', 'No anomalies detected')}

## 4. Key Risk Drivers (SHAP)
"""
        for driver in risk_data.get('top_risk_drivers', []):
             if isinstance(driver, dict):
                 report_content += f"- **{driver.get('feature')}**: {driver.get('importance', 0):.4f} impact\n"
             else:
                 report_content += f"- {driver}\n"

        report_content += f"""
---
**Regulatory Note:** This report is generated in compliance with Basel III framework guidelines for stress testing and model risk management.
**System Version:** {config.API_VERSION}
        """

        # Generate Integrity Hash
        report_hash = hashlib.sha256(report_content.encode('utf-8')).hexdigest()
        
        report_content += f"\n\n**CRYPTO-INTEGRITY HASH:** `{report_hash}`"
        
        return PlainTextResponse(report_content)
        
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(500, detail=str(e))

@app.get("/api/audit/recent", response_model=AuditLogsResponse, tags=["Audit"])
async def get_recent_audits(n: int = 10):
    try:
        logs = audit_logger.get_recent_logs(n)
        return AuditLogsResponse(count=len(logs), logs=logs)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(500, detail=str(e))

try:
    from routes.enterprise import router as enterprise_router, initialize_enterprise_services
    app.include_router(enterprise_router, prefix="/api/enterprise", tags=["Enterprise"])
except Exception as e:
    pass

@app.get("/", tags=["System"])
async def root():
    return {
        "name": config.API_TITLE,
        "version": config.API_VERSION,
        "status": "operational",
        "docs": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8888, reload=False)
