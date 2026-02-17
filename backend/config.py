"""
Application Configuration
Centralized configuration management for the Financial Risk & Compliance Intelligence Engine
"""

import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).parent
MODELS_DIR = BASE_DIR.parent / "models"
LOGS_DIR = BASE_DIR.parent / "logs"

# Ensure directories exist
LOGS_DIR.mkdir(exist_ok=True)

# Model paths
DELINQUENCY_PIPELINE_PATH = MODELS_DIR / "delinquency_pipeline_dynamic.pkl"
FEATURE_COLUMNS_PATH = MODELS_DIR / "feature_rows_dynamic.pkl"
DELINQUENCY_MODEL_PATH = MODELS_DIR / "delinquency_model_advanced.pkl"
DELINQUENCY_RF_PATH = MODELS_DIR / "rf.pkl"
DELINQUENCY_LR_PATH = MODELS_DIR / "lr.pkl"
DELINQUENCY_SCALER_PATH = MODELS_DIR / "scaler.pkl"
CALIBRATED_STACK_PATH = MODELS_DIR / "calibrated_stack.pkl"
OPTIMAL_THRESHOLD_PATH = MODELS_DIR / "optimal_threshold.json"
FEATURE_STATS_PATH = MODELS_DIR / "training_stats.json"
FRAUD_MODEL_PATH = MODELS_DIR / "fraud_model.pkl"
FEATURE_LIST_PATH = MODELS_DIR / "model_features.json"
MASTER_MODEL_PATH = MODELS_DIR / "delinquency_engine_final.pkl"
MASTER_FEATURE_PATH = MODELS_DIR / "feature_names_final.pkl"
MASTER_MODEL_PATH = MODELS_DIR / "delinquency_engine_final.pkl"
MASTER_FEATURE_PATH = MODELS_DIR / "feature_names_final.pkl"

# Model version
MODEL_VERSION = "v1.3.0_dynamic"

# API Configuration
API_TITLE = "Financial Risk & Compliance Intelligence Engine"
API_VERSION = "1.0.0"
API_DESCRIPTION = """
Enterprise-grade ML platform for:
- Pre-Delinquency Risk Assessment
- Fraud Anomaly Detection
- Behavioral Deviation Analysis
- Economic Stress Simulation
- Automated SAR Triggers
- Explainable AI (SHAP)
"""

# CORS settings  
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5000",
    "http://localhost:5173",
    "http://localhost:5174",
    "http://localhost:5175",
    "http://localhost:5176",
    "http://localhost:5177",
    "http://localhost:5178",
    "http://localhost:5179",
    "http://localhost:5180",
    "http://localhost:5181",
    "http://localhost:5182",
    "http://localhost:5183",
    "http://localhost:5184",
    "http://localhost:5185",
    "http://localhost:5186",
    "http://localhost:5187",
    "http://localhost:5188",
    "http://localhost:5189",
    "http://localhost:5190",  # Current frontend port
    "http://localhost:8000",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",
    "http://127.0.0.1:5175",
    "http://127.0.0.1:8000",
]

# Audit logging
AUDIT_LOG_PATH = LOGS_DIR / "prediction_audit_log.csv"

# Risk scoring weights
RISK_WEIGHTS = {
    "delinquency": 0.5,
    "fraud": 0.2,
    "behavior": 0.15,
    "stress": 0.15
}

# Risk band thresholds
RISK_BANDS = {
    "LOW": {"min": 0.0, "max": 0.4},
    "MEDIUM": {"min": 0.4, "max": 0.7},
    "HIGH": {"min": 0.7, "max": 1.0}
}

# SAR trigger thresholds
SAR_THRESHOLDS = {
    'fraud_high': 0.8,
    'delinquency_high': 0.75,
    'behavior_high': 0.6,
    'stress_high': 0.85
}
