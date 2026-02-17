"""
Risk Decomposition Engine
Breaks down total risk into interpretable components.
"""
import pandas as pd
import numpy as np
from typing import Dict

class RiskDecompositionService:
    """
    Decomposes total risk into:
    - Credit Stress (40%)
    - Behavioral Instability (25%)
    - Fraud Anomaly (20%)
    - Macroeconomic Stress (15%)
    """
    
    def __init__(self):
        # Component weights (must sum to 1.0)
        self.weights = {
            "credit_stress": 0.40,
            "behavioral_instability": 0.25,
            "fraud_anomaly": 0.20,
            "macro_stress": 0.15
        }
    
    def decompose_risk(self, features: pd.DataFrame, total_pd: float) -> Dict:
        """
        Decompose total PD into interpretable components.
        
        Args:
            features: Feature DataFrame
            total_pd: Total probability of default
            
        Returns:
            Dictionary with component scores and contributions
        """
        try:
            # Extract relevant features
            row = features.iloc[0]
            
            # 1. CREDIT STRESS SCORE
            # Based on: debt pressure, utilization, EMI burden
            debt_pressure = row.get("debt_pressure", 0.5)
            utilization = row.get("credit_utilization", 0.5)
            financial_fragility = row.get("financial_fragility", 0.5)
            
            credit_stress = (debt_pressure * 0.4 + utilization * 0.4 + financial_fragility * 0.2)
            credit_stress = np.clip(credit_stress, 0, 1)
            
            # 2. BEHAVIORAL INSTABILITY SCORE
            # Based on: payment patterns, balance volatility
            behavioral_entropy = row.get("behavioral_entropy", 0.2)
            risk_acceleration = abs(row.get("risk_acceleration", 0.0))
            
            behavioral_instability = (behavioral_entropy * 0.6 + risk_acceleration * 0.4)
            behavioral_instability = np.clip(behavioral_instability, 0, 1)
            
            # 3. FRAUD ANOMALY SCORE
            # Based on: fraud score if available
            fraud_score = row.get("fraud_score", row.get("anomaly_score", 0.1))
            fraud_anomaly = np.clip(fraud_score, 0, 1)
            
            # 4. MACROECONOMIC STRESS SCORE
            # Based on: macro sensitivity
            macro_sensitivity = row.get("macro_sensitivity", 0.1)
            macro_stress = np.clip(abs(macro_sensitivity), 0, 1)
            
            # Calculate weighted contributions
            components = {
                "credit_stress": {
                    "score": float(credit_stress),
                    "weight": self.weights["credit_stress"],
                    "contribution": float(credit_stress * self.weights["credit_stress"])
                },
                "behavioral_instability": {
                    "score": float(behavioral_instability),
                    "weight": self.weights["behavioral_instability"],
                    "contribution": float(behavioral_instability * self.weights["behavioral_instability"])
                },
                "fraud_anomaly": {
                    "score": float(fraud_anomaly),
                    "weight": self.weights["fraud_anomaly"],
                    "contribution": float(fraud_anomaly * self.weights["fraud_anomaly"])
                },
                "macro_stress": {
                    "score": float(macro_stress),
                    "weight": self.weights["macro_stress"],
                    "contribution": float(macro_stress * self.weights["macro_stress"])
                }
            }
            
            # Calculate total weighted score
            decomposed_total = sum(c["contribution"] for c in components.values())
            
            # Normalize contributions to match actual PD
            if decomposed_total > 0:
                scaling_factor = total_pd / decomposed_total
                for component in components.values():
                    component["contribution"] *= scaling_factor
            
            # Calculate percentage contributions
            if total_pd > 0:
                for component in components.values():
                    component["percentage"] = (component["contribution"] / total_pd) * 100
            else:
                for component in components.values():
                    component["percentage"] = 0.0
            
            return {
                "total_pd": float(total_pd),
                "components": components,
                "dominant_factor": max(components.items(), key=lambda x: x[1]["contribution"])[0]
            }
            
        except Exception as e:
            print(f"[ERROR] Risk decomposition failed: {e}")
            return {
                "total_pd": float(total_pd),
                "error": str(e),
                "components": {}
            }
