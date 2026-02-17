"""
Automated Test Suite - Financial Risk & Compliance Intelligence Engine
Using pytest for continuous validation

Run with: pytest test_ml_system.py -v
"""

import pytest
import numpy as np
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / 'backend'))

import config
from model_registry import model_registry
from services.delinquency_service import DelinquencyService
from services.fraud_service import FraudService
from services.behavior_service import BehaviorAnalysisService
from services.stress_service import StressSimulationService
from services.sar_service import SAREngine
from services.explainability_service import get_explainability_service
from utils.feature_pipeline import calculate_weighted_risk_score, create_feature_vector

# Fixtures
@pytest.fixture(scope="module")
def setup_models():
    """Load all models once for the entire test suite"""
    model_registry.load_all_models()
    return model_registry

@pytest.fixture
def sample_features():
    """Sample customer features for testing"""
    return {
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

@pytest.fixture
def delinquency_service(setup_models):
    """Delinquency service instance"""
    ensemble_data = setup_models.get_delinquency_ensemble()
    feature_stats = setup_models.get_feature_stats()
    # Note: calibrated_stack and optimal_threshold are in ensemble_data if using get_delinquency_ensemble
    # or we can access them directly if needed, but the service init expects them.
    # Let's match app.py init pattern
    return DelinquencyService(
        ensemble_models=ensemble_data,
        feature_stats=feature_stats,
        calibrated_model=ensemble_data.get('calibrated_stack'), 
        optimal_threshold=ensemble_data.get('optimal_threshold', 0.5)
    )

@pytest.fixture
def fraud_service(setup_models):
    """Fraud service instance"""
    return FraudService(model=setup_models.get_fraud_model())

@pytest.fixture
def behavior_service():
    """Behavior service instance"""
    return BehaviorAnalysisService()

@pytest.fixture
def stress_service(setup_models):
    """Stress service instance"""
    return StressSimulationService(model=setup_models.get_delinquency_model())

@pytest.fixture
def sar_engine():
    """SAR engine instance"""
    return SAREngine()

# ===========================
# TEST CLASS 1: Model Loading
# ===========================
class TestModelLoading:
    """Test model loading and integrity"""
    
    def test_model_files_exist(self):
        """Check all required model files exist"""
        assert config.DELINQUENCY_MODEL_PATH.exists(), "Delinquency model not found"
        assert config.FRAUD_MODEL_PATH.exists(), "Fraud model not found"
        assert config.FEATURE_LIST_PATH.exists(), "Feature list not found"
    
    def test_models_load_successfully(self, setup_models):
        """Verify all models load without errors"""
        assert setup_models.get_delinquency_model() is not None, "Delinquency model failed to load"
        assert setup_models.get_fraud_model() is not None, "Fraud model failed to load"
        assert setup_models.get_feature_names() is not None, "Feature names failed to load"
    
    def test_feature_count(self, setup_models):
        """Check feature list has expected count"""
        features = setup_models.get_feature_names()
        assert len(features) > 0, "Feature list is empty"
        print(f"Feature count: {len(features)}")

# =====================================
# TEST CLASS 2: Feature Consistency
# =====================================
class TestFeatureConsistency:
    """Test feature consistency and validation"""
    
    def test_no_duplicate_features(self, setup_models):
        """Check for duplicate feature names"""
        features = setup_models.get_feature_names()
        duplicates = [f for f in features if features.count(f) > 1]
        assert len(duplicates) == 0, f"Duplicate features found: {set(duplicates)}"
    
    def test_feature_names_not_empty(self, setup_models):
        """Ensure no empty feature names"""
        features = setup_models.get_feature_names()
        empty = [f for f in features if not f or f.strip() == ""]
        assert len(empty) == 0, "Empty feature names found"

# =============================
# TEST CLASS 3: Predictions
# =============================
class TestPredictions:
    """Test prediction functionality"""
    
    def test_delinquency_prediction_returns_score(self, delinquency_service, sample_features):
        """Delinquency service returns valid score"""
        result = delinquency_service.predict(sample_features)
        assert 'delinquency_score' in result, "delinquency_score not in result"
    
    def test_fraud_prediction_returns_score(self, fraud_service, sample_features):
        """Fraud service returns valid score"""
        result = fraud_service.predict(sample_features)
        assert 'fraud_anomaly_score' in result, "fraud_anomaly_score not in result"
    
    def test_behavior_prediction_returns_score(self, behavior_service, sample_features):
        """Behavior service returns valid score"""
        result = behavior_service.predict(sample_features)
        assert 'behavior_deviation_score' in result, "behavior_deviation_score not in result"
    
    def test_stress_prediction_returns_score(self, stress_service, sample_features):
        """Stress service returns valid score"""
        result = stress_service.predict(sample_features)
        assert 'stress_risk_score' in result, "stress_risk_score not in result"
    
    def test_no_nan_values(self, delinquency_service, fraud_service, 
                           behavior_service, stress_service, sample_features):
        """All predictions return non-NaN values"""
        delinq = delinquency_service.predict(sample_features)['delinquency_score']
        fraud = fraud_service.predict(sample_features)['fraud_anomaly_score']
        behavior = behavior_service.predict(sample_features)['behavior_deviation_score']
        stress = stress_service.predict(sample_features)['stress_risk_score']
        
        assert not np.isnan(delinq), "Delinquency score is NaN"
        assert not np.isnan(fraud), "Fraud score is NaN"
        assert not np.isnan(behavior), "Behavior score is NaN"
        assert not np.isnan(stress), "Stress score is NaN"
    
    def test_no_infinite_values(self, delinquency_service, fraud_service,
                                behavior_service, stress_service, sample_features):
        """All predictions return finite values"""
        delinq = delinquency_service.predict(sample_features)['delinquency_score']
        fraud = fraud_service.predict(sample_features)['fraud_anomaly_score']
        behavior = behavior_service.predict(sample_features)['behavior_deviation_score']
        stress = stress_service.predict(sample_features)['stress_risk_score']
        
        assert np.isfinite(delinq), "Delinquency score is infinite"
        assert np.isfinite(fraud), "Fraud score is infinite"
        assert np.isfinite(behavior), "Behavior score is infinite"
        assert np.isfinite(stress), "Stress score is infinite"

# ===============================
# TEST CLASS 4: Range Validation
# ===============================
class TestRangeValidation:
    """Test output ranges are valid"""
    
    def test_scores_in_valid_range(self, delinquency_service, fraud_service,
                                    behavior_service, stress_service, sample_features):
        """All scores must be between 0 and 1"""
        delinq = delinquency_service.predict(sample_features)['delinquency_score']
        fraud = fraud_service.predict(sample_features)['fraud_anomaly_score']
        behavior = behavior_service.predict(sample_features)['behavior_deviation_score']
        stress = stress_service.predict(sample_features)['stress_risk_score']
        
        assert 0 <= delinq <= 1, f"Delinquency score out of range: {delinq}"
        assert 0 <= fraud <= 1, f"Fraud score out of range: {fraud}"
        assert 0 <= behavior <= 1, f"Behavior score out of range: {behavior}"
        assert 0 <= stress <= 1, f"Stress score out of range: {stress}"
    
    def test_weighted_score_in_range(self, delinquency_service, fraud_service,
                                     behavior_service, stress_service, sample_features):
        """Overall weighted score is in [0, 1]"""
        delinq = delinquency_service.predict(sample_features)['delinquency_score']
        fraud = fraud_service.predict(sample_features)['fraud_anomaly_score']
        behavior = behavior_service.predict(sample_features)['behavior_deviation_score']
        stress = stress_service.predict(sample_features)['stress_risk_score']
        
        overall = calculate_weighted_risk_score(delinq, fraud, behavior, stress)
        assert 0 <= overall <= 1, f"Overall score out of range: {overall}"

# ===================================
# TEST CLASS 5: Stress Simulation
# ===================================
class TestStressSimulation:
    """Test stress scenario logic"""
    
    def test_stress_scenarios_generated(self, stress_service, sample_features):
        """Stress service returns all scenarios"""
        result = stress_service.predict(sample_features)
        scenarios = result.get('scenarios', {})
        
        expected_scenarios = ['income_drop', 'interest_rise', 'emi_increase']
        for scenario in expected_scenarios:
            assert scenario in scenarios, f"Missing scenario: {scenario}"
    
    def test_stress_scenarios_valid_scores(self, stress_service, sample_features):
        """All stress scenario scores are valid"""
        result = stress_service.predict(sample_features)
        scenarios = result.get('scenarios', {})
        
        for scenario, score in scenarios.items():
            assert 0 <= score <= 1, f"Scenario {scenario} score out of range: {score}"

# ===========================
# TEST CLASS 6: SAR Logic
# ===========================
class TestSARLogic:
    """Test SAR trigger logic"""
    
    def test_high_fraud_triggers_sar(self, sar_engine):
        """High fraud score should trigger SAR"""
        result = sar_engine.predict({
            'fraud_anomaly_score': 0.85,
            'delinquency_score': 0.3,
            'behavior_deviation_score': 0.2,
            'stress_risk_score': 0.3
        })
        assert result['sar_flag'] == True, "SAR should trigger on high fraud"
    
    def test_low_scores_no_sar(self, sar_engine):
        """Low scores should not trigger SAR"""
        result = sar_engine.predict({
            'fraud_anomaly_score': 0.2,
            'delinquency_score': 0.2,
            'behavior_deviation_score': 0.2,
            'stress_risk_score': 0.2
        })
        assert result['sar_flag'] == False, "SAR should not trigger on low scores"
    
    def test_sar_reason_provided(self, sar_engine):
        """SAR triggers should include a reason"""
        result = sar_engine.predict({
            'fraud_anomaly_score': 0.85,
            'delinquency_score': 0.3,
            'behavior_deviation_score': 0.2,
            'stress_risk_score': 0.3
        })
        if result['sar_flag']:
            assert 'sar_reason' in result, "SAR reason not provided"
            assert len(result['sar_reason']) > 0, "SAR reason is empty"

# ==============================
# TEST CLASS 7: Explainability
# ==============================
class TestExplainability:
    """Test SHAP explainability"""
    
    def test_shap_initializes(self, setup_models):
        """SHAP explainer initializes successfully"""
        explainer = get_explainability_service()
        explainer.initialize_explainer()
        assert explainer.explainer is not None, "SHAP explainer not initialized"
    
    def test_shap_returns_features(self, setup_models, sample_features):
        """SHAP returns top features"""
        explainer = get_explainability_service()
        explainer.initialize_explainer()
        
        feature_names = setup_models.get_feature_names()
        X = create_feature_vector(sample_features, feature_names)
        top_features = explainer.get_top_features(X, top_n=5)
        
        assert len(top_features) > 0, "No features returned"
        assert len(top_features) <= 5, "Too many features returned"
    
    def test_shap_feature_importance_values(self, setup_models, sample_features):
        """SHAP feature importances are valid numbers"""
        explainer = get_explainability_service()
        explainer.initialize_explainer()
        
        feature_names = setup_models.get_feature_names()
        X = create_feature_vector(sample_features, feature_names)
        top_features = explainer.get_top_features(X, top_n=5)
        
        for feature in top_features:
            importance = feature.get('importance')
            assert not np.isnan(importance), f"Importance is NaN for {feature.get('feature')}"
            assert np.isfinite(importance), f"Importance is infinite for {feature.get('feature')}"

# ============================
# TEST CLASS 8: Performance
# ============================
class TestPerformance:
    """Test performance benchmarks"""
    
    def test_prediction_performance(self, delinquency_service, fraud_service,
                                    behavior_service, stress_service, sample_features):
        """Full prediction should complete in under 300ms"""
        import time
        
        start = time.time()
        delinquency_service.predict(sample_features)
        fraud_service.predict(sample_features)
        behavior_service.predict(sample_features)
        stress_service.predict(sample_features)
        elapsed_ms = (time.time() - start) * 1000
        
        assert elapsed_ms < 300, f"Prediction too slow: {elapsed_ms:.2f}ms"

# ============================
# TEST CLASS 9: Config
# ============================
class TestConfiguration:
    """Test configuration and weights"""
    
    def test_risk_weights_sum_to_one(self):
        """Risk weights should sum to 1.0"""
        weights = config.RISK_WEIGHTS
        total = sum(weights.values())
        assert abs(total - 1.0) < 0.01, f"Weights don't sum to 1.0: {total}"
    
    def test_cors_origins_configured(self):
        """CORS origins should be configured"""
        assert len(config.CORS_ORIGINS) > 0, "No CORS origins configured"
    
    def test_sar_thresholds_valid(self):
        """SAR thresholds should be in valid range"""
        for key, value in config.SAR_THRESHOLDS.items():
            assert 0 <= value <= 1, f"Invalid SAR threshold {key}: {value}"

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
