"""
Stress Simulation Score Service
Simulates economic stress scenarios and re-runs delinquency model
"""

import numpy as np
import pandas as pd
from typing import Dict, Any

class StressSimulationService:
    """
    Stress testing under economic shock scenarios
    Re-runs delinquency model on stressed features
    """
    
    def __init__(self, model=None, delinquency_service=None):
        """Initialize with delinquency model and service for feature engineering"""
        self.model = model
        self.delinquency_service = delinquency_service
        
    def predict_granular(self, features: Dict[str, float], adjustments: Dict[str, float]) -> Dict[str, Any]:
        """
        Apply granular user-defined adjustments and predict risk.
        
        Adjustments keys:
        - salary_delay_adj (additive days)
        - utilization_adj (additive ratio)
        - savings_drop_adj (multiplicative factor, e.g. 0.3 means 30% drop)
        - income_shock_adj (multiplicative factor, e.g. -0.2 means 20% drop)
        - emi_missed_count_adj (additive count)
        """
        simulation_features = features.copy()
        
        # Apply adjustments
        # 1. Salary Delay
        if 'salary_delay_adj' in adjustments:
            current_delay = simulation_features.get('salary_delay_days', 0)
            simulation_features['salary_delay_days'] = max(0, current_delay + adjustments['salary_delay_adj'])
            
        # 2. Utilization
        if 'utilization_adj' in adjustments:
            current_util = simulation_features.get('credit_utilization', 0)
            simulation_features['credit_utilization'] = min(1.0, max(0.0, current_util + adjustments['utilization_adj']))
            
        # 3. Savings Drop
        if 'savings_drop_adj' in adjustments:
            # If we track savings balance
            current_savings = simulation_features.get('savings_balance', 0)
            drop_factor = 1.0 - adjustments['savings_drop_adj']
            simulation_features['savings_balance'] = current_savings * drop_factor
            # Also update drawdown percent if tracked
            simulation_features['savings_drawdown_percent'] = adjustments['savings_drop_adj']

        # 4. Income Shock
        if 'income_shock_adj' in adjustments:
            current_income = simulation_features.get('income', 0)
            shock_factor = 1.0 + adjustments['income_shock_adj'] # shock is usually negative
            simulation_features['income'] = current_income * shock_factor
            
        # 5. EMI Missed (proxy for Delinquency History)
        if 'emi_missed_count_adj' in adjustments:
            # We might not have a direct feature for this, but could affect 'bureau_score' or similar
            # For now, let's assume we map it to 'salary_delay_days' multiplier or similar if direct feat missing
            # or just 'past_due_days'
            pass

        # Re-calculate derived ratios
        if simulation_features.get('income', 1) > 0:
            simulation_features['emi_income_ratio'] = simulation_features.get('monthly_emi', 0) / simulation_features['income']

        # Run Prediction
        result = {}
        if self.delinquency_service:
             # Use the service prediction
             # We might need to bypass some checks or use a specific method
             pred = self.delinquency_service.predict(simulation_features)
             result = pred
        else:
             # Fallback
             X = pd.DataFrame([simulation_features])
             prob = self.model.predict_proba(X)[0][1]
             result = {'delinquency_score': prob}
             
        return {
            'original_score': 0.0, # To be filled by key logic if needed
            'simulated_score': result.get('delinquency_score', 0),
            'simulated_features': simulation_features,
            'risk_band': result.get('risk_band', 'UNKNOWN'),
            'shap_values': result.get('top_risk_drivers', []) # Reuse shap from main service if available
        }
        
    def predict(self, customer_data: Dict[str, float]) -> Dict:
        # Legacy method for basic stress test
        return self.predict_under_stress(customer_data)

    def apply_stress_scenario(self, features: Dict[str, float], scenario: str) -> Dict[str, float]:
        """
        Apply stress transformation to features (Legacy/Standard Scenarios)
        """
        stressed = features.copy()
        income_key = 'current_income' if 'current_income' in features else 'income'
        emi_key = 'emi_amount' if 'emi_amount' in features else 'monthly_emi'
        
        if scenario == 'income_drop':
            val = float(features.get(income_key, 0))
            stressed[income_key] = val * 0.7
        elif scenario == 'interest_rise':
            val = float(features.get(emi_key, 0))
            stressed[emi_key] = val * 1.20
        elif scenario == 'emi_increase':
            val = float(features.get(emi_key, 0))
            stressed[emi_key] = val * 1.25
        return stressed
        
    def predict_under_stress(self, customer_features: Dict[str, float]) -> Dict:
        """Run standard suite of stress tests"""
        if self.model is None and not self.delinquency_service:
            return {'stress_risk_score': 0.0, 'scenarios': {}, 'error': 'Model not loaded'}
            
        scenarios = ['income_drop', 'interest_rise', 'emi_increase']
        scenario_results = {}
        probabilities = []
        
        for scenario in scenarios:
            stressed_features = self.apply_stress_scenario(customer_features, scenario)
            try:
                if self.delinquency_service:
                    res = self.delinquency_service.predict(stressed_features)
                    prob = res.get('delinquency_score', 0.5)
                else:
                    X = pd.DataFrame([stressed_features])
                    prob = self.model.predict_proba(X)[0][1]
            except:
                prob = 0.5
            probabilities.append(prob)
            scenario_results[scenario] = float(prob)
            
        stress_score = np.mean(probabilities)
        return {
            'stress_risk_score': float(stress_score),
            'scenarios': scenario_results,
            'max_stress_scenario': max(scenario_results, key=scenario_results.get)
        }
