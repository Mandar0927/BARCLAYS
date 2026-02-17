"""
Enterprise Risk Assessment Endpoint
Comprehensive integration of all risk intelligence services.
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import asyncio
import pandas as pd

# Import all enterprise services
from services.delinquency_service import DelinquencyService
from services.counterfactual_service import CounterfactualService
from services.risk_decomposition_service import RiskDecompositionService
from services.stability_service import StabilityService
from services.policy_engine import PolicyEngine
from services.trajectory_service import TrajectoryService
from services.portfolio_service import portfolio_service
from services.audit_logger import audit_logger
from services.stress_service import StressSimulationService
from services.explainability_service import get_explainability_service
from services.expected_loss_service import ExpectedLossService

try:
    from model_registry import model_registry
except ImportError:
    from backend.model_registry import model_registry

try:
    from schemas.request_schema import CustomerRiskRequest
except ImportError:
    from backend.schemas.request_schema import CustomerRiskRequest

try:
    import config
except ImportError:
    from backend import config

router = APIRouter()

# Global services (initialized on startup)
delinquency_service = None
counterfactual_service = None
risk_decomposition_service = None
stability_service = None
policy_engine = None
trajectory_service = None
stress_service = None
explainer_service = None
el_service = None

def initialize_enterprise_services():
    """Initialize all enterprise services."""
    global delinquency_service, counterfactual_service, risk_decomposition_service
    global stability_service, policy_engine, trajectory_service, stress_service
    global explainer_service, el_service
    
    # Get model artifacts
    ensemble_data = model_registry.get_delinquency_ensemble()
    pipeline = model_registry.delinquency_pipeline
    feature_stats = model_registry.get_feature_stats()
    
    # Initialize services
    delinquency_service = DelinquencyService(
        ensemble_models=ensemble_data,
        feature_stats=feature_stats
    )
    
    stress_service = StressSimulationService(
        model=pipeline,
        delinquency_service=delinquency_service
    )
    
    # Initialize SHAP explainer
    explainer_service = get_explainability_service()
    if pipeline:
        # ALWAYS try to initialize/sync with the current pipeline used in enterprise
        explainer_service.initialize_explainer(
            model=pipeline, 
            feature_names=model_registry.feature_columns,
            force=True
        ) 
    
    counterfactual_service = CounterfactualService(
        model=pipeline,
        explainer=explainer_service.explainer,
        threshold=model_registry.optimal_threshold
    )
    
    risk_decomposition_service = RiskDecompositionService()
    
    stability_service = StabilityService(model=pipeline)
    
    policy_engine = PolicyEngine(
        pd_threshold=model_registry.optimal_threshold
    )
    
    trajectory_service = TrajectoryService()
    
    el_service = ExpectedLossService()
    
    print("[OK] Enterprise services initialized")

@router.post("/predict_enterprise")
async def predict_enterprise_risk(request: CustomerRiskRequest) -> Dict[str, Any]:
    """
    ENTERPRISE RISK ASSESSMENT
    
    Comprehensive risk intelligence including:
    - Base PD prediction
    - Risk decomposition (4 components)
    - Stress testing
    - Stability score
    - Counterfactual recommendations
    - Policy decision
    - Trajectory classification
    - Audit logging
    """
    try:
        print(f"\n[DEBUG] Incoming Enterprise Request for customer: {request.customer_id}")
        customer_id = str(request.customer_id)
        features_dict = request.features
        print(f"[DEBUG] Features received: {list(features_dict.keys())}")
        
        # Phase 1: Get engineered features and base prediction
        loop = asyncio.get_running_loop()
        
        # Build features
        from utils.shared_features import create_features
        
        features_df = create_features(pd.DataFrame([features_dict]))
        
        # 1. BASE PREDICTION
        base_result = await loop.run_in_executor(
            None, delinquency_service.predict, features_dict
        )
        
        base_pd = base_result.get("delinquency_score", 0.0)
        confidence = base_result.get("confidence_score", 0.0)
        
        # Phase 2: Run parallel analytics
        tasks = []
        
        # Prepare Model Features (Filter out extra engineering columns)
        # This prevents "unseen feature" errors in Stability Service and SHAP
        model_features_df = features_df
        if delinquency_service.feature_columns:
            # Only keep columns that are in the model's feature list
            valid_cols = [c for c in delinquency_service.feature_columns if c in features_df.columns]
            
            # Fill missing with 0
            for c in delinquency_service.feature_columns:
                if c not in model_features_df.columns:
                    model_features_df[c] = 0.0
            
            model_features_df = model_features_df[delinquency_service.feature_columns]
        
        # 2. RISK DECOMPOSITION (Needs full features for derivation)
        tasks.append(loop.run_in_executor(
            None, risk_decomposition_service.decompose_risk, features_df, base_pd
        ))
        
        # 3. STRESS TESTING (Takes dict, handles filtering internally)
        tasks.append(loop.run_in_executor(
            None, stress_service.predict, features_dict
        ))
        
        # 4. STABILITY SCORE (Needs filtered model features)
        tasks.append(loop.run_in_executor(
            None, stability_service.calculate_stability, model_features_df
        ))
        
        # 5. COUNTERFACTUAL (Needs filtered model features)
        tasks.append(loop.run_in_executor(
            None, 
            counterfactual_service.generate_counterfactual,
            model_features_df,
            base_pd
        ))
        
        # Execute parallel
        print("[DEBUG] Running parallel analytics (Decomposition, Stress, Stability, Counterfactual)...")
        decomposition_result, stress_result, stability_result, counterfactual_result = await asyncio.gather(*tasks)
        print("[DEBUG] Parallel analytics complete.")
        
        stress_pd = stress_result.get("stress_risk_score", base_pd)
        stress_sensitivity = stress_pd - base_pd
        stability_score = stability_result.get("stability_score", 0.5)
        
        # 5.5 EXPECTED LOSS
        balance = features_dict.get("balance", 10000.0)
        el_result = el_service.calculate_el(
            pd=base_pd,
            balance=balance,
            stress_pd=stress_pd
        )
        
        # REFINED CONFIDENCE: Combine distance-from-margin with prediction stability
        refined_confidence = (confidence * 0.6) + (stability_score * 0.4)
        
        # Phase 3: Sequential decision logic
        
        # 6. POLICY DECISION
        decision_result = policy_engine.make_decision(
            pd=base_pd,
            stress_sensitivity=stress_sensitivity,
            stability_score=stability_score
        )
        
        # 6.5 FEATURE DRIFT MONITORING (BANK-GRADE)
        drift_flags = []
        feature_stats = model_registry.get_feature_stats()
        if feature_stats:
            for feat, stats in feature_stats.items():
                if feat in features_dict:
                    val = float(features_dict[feat])
                    mean = stats.get('mean', 0)
                    std = stats.get('std', 1)
                    if abs(val - mean) > 3 * std: # 3-sigma rule
                        drift_flags.append({
                            "feature": feat,
                            "value": val,
                            "training_mean": mean,
                            "severity": "HIGH" if abs(val - mean) > 5 * std else "MEDIUM"
                        })
        
        # 7. TRAJECTORY CLASSIFICATION
        risk_acceleration = features_df["risk_acceleration"].iloc[0] if "risk_acceleration" in features_df.columns else 0.0
        trajectory_result = trajectory_service.classify_trajectory(
            current_pd=base_pd,
            risk_acceleration=risk_acceleration
        )

        # 8. MULTI-HORIZON PREDICTION (SIMULATED FOR DEMO)
        multi_horizon = {
            "7_day_risk": float(min(1.0, float(base_pd) * 1.05)),
            "15_day_risk": float(min(1.0, float(base_pd) * 1.12)),
            "30_day_risk": float(min(1.0, float(base_pd) * 1.25))
        }
        
        # Phase 4: Aggregation and logging
        
        # Build comprehensive response
        enterprise_response = {
            "customer_id": customer_id,
            "timestamp": pd.Timestamp.now().isoformat(),
            "model_version": config.MODEL_VERSION,
            
            # Core Risk Metrics
            "risk_scores": {
                "delinquency_score": float(base_pd),
                "stress_pd": float(stress_pd),
                "stress_sensitivity": float(stress_sensitivity),
                "confidence_score": float(refined_confidence),
                "stability_score": float(stability_score),
                "multi_horizon": multi_horizon
            },
            
            # Financial Impact
            "expected_loss": el_result,
            
            # Risk Decomposition
            "risk_decomposition": decomposition_result,
            
            # Decision & Interventions
            "decision": decision_result,
            "interventions": decision_result.get("interventions", []),
            
            # Monitoring
            "drift_monitoring": {
                "drift_detected": len(drift_flags) > 0,
                "flags": drift_flags
            },
            
            # Counterfactual
            "counterfactual": counterfactual_result,
            
            # Trajectory
            "trajectory": trajectory_result,
            
            # Stress Details
            "stress_scenarios": stress_result.get("scenarios", {}),
            
            # Stability Details
            "stability_details": {
                "confidence_category": stability_result.get("confidence_category"),
                "std_deviation": stability_result.get("std_deviation")
            },
            
            # Feature Importance (SHAP - Real-time calculation)
            "top_risk_drivers": explainer_service.get_top_features(model_features_df)[:5]
        }
        
        # 8. AUDIT LOGGING
        audit_logger.log_prediction(
            customer_id=customer_id,
            input_features=features_dict,
            prediction_result={
                **enterprise_response,
                "delinquency_score": base_pd, # For compatibility with old logger
                "decision": decision_result["decision"]
            }
        )
        
        # 9. PORTFOLIO TRACKING
        portfolio_service.add_prediction(
            customer_id=customer_id,
            prediction={
                "delinquency_score": base_pd,
                "stress_pd": stress_pd,
                "decision": decision_result["decision"],
                "balance": features_dict.get("balance", 10000.0)
            }
        )
        
        print(f"[DEBUG] Enterprise prediction successful for {customer_id}")
        return enterprise_response
        
    except Exception as e:
        print(f"[ERROR] Enterprise prediction failed: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/portfolio_summary")
async def get_portfolio_summary() -> Dict[str, Any]:
    """Get portfolio-level analytics."""
    try:
        summary = portfolio_service.get_portfolio_summary()
        histogram = portfolio_service.get_risk_histogram()
        
        return {
            **summary,
            "risk_histogram": histogram
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/model_health")
async def get_model_health() -> Dict[str, Any]:
    """Get model health and drift status."""
    try:
        audit_stats = audit_logger.get_statistics()
        
        # Simple drift detection (placeholder)
        drift_status = "GREEN" if audit_stats.get("avg_pd", 0) < 0.5 else "YELLOW"
        
        return {
            "model_version": config.MODEL_VERSION,
            "drift_status": drift_status,
            "total_predictions": audit_stats.get("total_predictions", 0),
            "avg_pd": audit_stats.get("avg_pd", 0.0),
            "high_risk_percentage": audit_stats.get("high_risk_percentage", 0.0),
            "decision_breakdown": audit_stats.get("decision_breakdown", {}),
            "last_check": pd.Timestamp.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/audit/{customer_id}")
async def get_customer_audit_history(customer_id: str) -> Dict[str, Any]:
    """Get audit history for a specific customer."""
    try:
        history = audit_logger.get_customer_history(customer_id)
        return {
            "customer_id": customer_id,
            "total_predictions": len(history),
            "history": history
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
