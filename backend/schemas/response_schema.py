"""
Response Schemas
Pydantic models for API response serialization
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any, Union
from datetime import datetime

class FeatureImportance(BaseModel):
    """Feature importance model"""
    feature: str = Field(..., description="Feature name")
    importance: float = Field(..., description="Importance value")
    
class StressScenarios(BaseModel):
    """Stress test scenario results"""
    income_drop: float = Field(..., description="20% income drop scenario score")
    interest_rise: float = Field(..., description="Interest rate +2% scenario score")
    emi_increase: float = Field(..., description="EMI +15% scenario score")

class RiskPredictionResponse(BaseModel):
    """Complete risk prediction response"""
    
    customer_id: Union[str, int] = Field(..., description="Customer identifier")
    
    # Individual risk scores
    delinquency_score: float = Field(..., ge=0, le=1, description="Pre-delinquency risk score")
    fraud_anomaly_score: float = Field(..., ge=0, le=1, description="Fraud anomaly detection score")
    behavior_deviation_score: float = Field(..., ge=0, le=1, description="Behavioral deviation score")
    stress_risk_score: float = Field(..., ge=0, le=1, description="Economic stress vulnerability score")
    
    # Aggregated risk metrics
    overall_risk_score: float = Field(..., ge=0, le=1, description="Weighted overall risk score")
    overall_risk_band: str = Field(..., description="Risk classification: LOW, MEDIUM, or HIGH")
    intervention: str = Field(..., description="Recommended action based on risk score")
    
    # NEW: Ensemble & Reliability
    confidence_score: Optional[float] = Field(None, description="Prediction confidence level (0-1)")
    confidence_level: Optional[str] = Field(None, description="Confidence category: HIGH, MEDIUM, LOW")
    ensemble_breakdown: Optional[Dict[str, float]] = Field(None, description="Individual model scores (XGB, RF, LR)")
    drift_report: Optional[Dict] = Field(None, description="Feature drift detection results")
    
    # Fraud details
    fraud_risk_level: str = Field(..., description="Fraud risk level: LOW, MEDIUM, or HIGH")
    
    # SAR compliance
    sar_flag: bool = Field(..., description="Suspicious Activity Report trigger flag")
    sar_reason: str = Field(..., description="Reason for SAR flag")
    
    # Explainability
    top_risk_drivers: List[FeatureImportance] = Field(..., description="Top contributing features")
    
    # Stress testing details
    stress_scenarios: Optional[Dict[str, float]] = Field(None, description="Individual stress scenario scores")
    
    # Behavioral details
    behavioral_details: Optional[Dict[str, float]] = Field(None, description="Granular behavioral deviation components")
    
    # Metadata
    model_version: str = Field(..., description="Model version")
    timestamp: str = Field(..., description="Prediction timestamp (ISO format)")
    
    model_config = {
        "protected_namespaces": (),
        "json_schema_extra": {
            "example": {
                "customer_id": 12345,
                "delinquency_score": 0.78,
                "confidence_score": 0.92,
                "confidence_level": "HIGH",
                "overall_risk_score": 0.76,
                "overall_risk_band": "HIGH",
                "sar_flag": True,
                "model_version": "v1.2.0"
            }
        }
    }

class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    models_loaded: bool = Field(..., description="Whether all models are loaded")
    version: str = Field(..., description="API version")
    model_status: Dict[str, Any] = Field(..., description="Individual model load status")

    model_config = {
        "protected_namespaces": ()
    }

class ModelMetricsResponse(BaseModel):
    """Business and ML performance metrics"""
    total_predictions: int
    sar_trigger_rate: float
    avg_risk_score: float
    model_drift_alert: bool
    drift_details: List[Dict]
    version: str

    model_config = {"protected_namespaces": ()}

class AuditLogEntry(BaseModel):
    """Single audit log entry"""
    timestamp: str
    customer_id: str
    delinquency_score: str
    fraud_score: str
    behavior_score: str
    stress_score: str
    overall_risk_band: str
    sar_flag: str
    sar_reason: str
    model_version: str

    model_config = {"protected_namespaces": ()}

class AuditLogsResponse(BaseModel):
    """Audit logs response"""
    count: int = Field(..., description="Number of log entries")
    logs: List[Dict] = Field(..., description="Log entries")

    model_config = {"protected_namespaces": ()}
