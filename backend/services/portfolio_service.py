"""
Portfolio Summary Service
Aggregates risk metrics across customer portfolio.
"""
import pandas as pd
import numpy as np
from typing import Dict, List
from datetime import datetime

class PortfolioService:
    """
    Portfolio-level risk analytics.
    Aggregates individual predictions into portfolio view.
    """
    
    def __init__(self, lgd: float = 0.45, ead_multiplier: float = 1.0):
        """
        Args:
            lgd: Loss Given Default (typically 40-50% for unsecured credit)
            ead_multiplier: Exposure at Default multiplier
        """
        self.lgd = lgd
        self.ead_multiplier = ead_multiplier
        self.predictions_log = []
    
    def add_prediction(self, customer_id: str, prediction: Dict):
        """
        Add a prediction to portfolio log.
        
        Args:
            customer_id: Customer identifier
            prediction: Prediction dictionary
        """
        self.predictions_log.append({
            "customer_id": customer_id,
            "timestamp": datetime.now().isoformat(),
            "pd": prediction.get("delinquency_score", 0.0),
            "stress_pd": prediction.get("stress_pd", prediction.get("delinquency_score", 0.0)),
            "decision": prediction.get("decision", "UNKNOWN"),
            "exposure": prediction.get("exposure", prediction.get("balance", 10000.0))
        })
    
    def calculate_expected_loss(self, pd: float, exposure: float) -> float:
        """
        Calculate Expected Loss.
        EL = PD × Exposure × LGD
        """
        return pd * exposure * self.lgd
    
    def get_portfolio_summary(self) -> Dict:
        """
        Generate portfolio summary metrics.
        
        Returns:
            Dictionary with portfolio analytics
        """
        if not self.predictions_log:
            return {
                "total_customers": 0,
                "avg_pd": 0.0,
                "expected_loss": 0.0,
                "message": "No predictions in portfolio yet"
            }
        
        df = pd.DataFrame(self.predictions_log)
        
        # 1. Basic Stats
        total_customers = len(df)
        avg_pd = df["pd"].mean()
        median_pd = df["pd"].median()
        
        # 2. Expected Loss
        df["expected_loss"] = df.apply(
            lambda row: self.calculate_expected_loss(row["pd"], row["exposure"]),
            axis=1
        )
        total_expected_loss = df["expected_loss"].sum()
        
        # 3. Risk Distribution
        risk_distribution = {
            "low_risk": len(df[df["pd"] < 0.3]),
            "medium_risk": len(df[(df["pd"] >= 0.3) & (df["pd"] < 0.6)]),
            "high_risk": len(df[df["pd"] >= 0.6])
        }
        
        # 4. Top Risky Accounts
        top_risky = df.nlargest(10, "pd")[["customer_id", "pd", "expected_loss"]].to_dict("records")
        
        # 5. Stress Exposure
        df["stress_increase"] = df["stress_pd"] - df["pd"]
        avg_stress_sensitivity = df["stress_increase"].mean()
        
        # 6. Decision Distribution
        decision_breakdown = df["decision"].value_counts().to_dict()
        
        # 7. High Risk Percentage
        high_risk_pct = (len(df[df["pd"] > 0.6]) / total_customers) * 100
        
        return {
            "portfolio_metrics": {
                "total_customers": int(total_customers),
                "avg_pd": float(avg_pd),
                "median_pd": float(median_pd),
                "total_expected_loss": float(total_expected_loss),
                "avg_exposure": float(df["exposure"].mean()),
                "high_risk_percentage": float(high_risk_pct)
            },
            "risk_distribution": risk_distribution,
            "stress_exposure": {
                "avg_stress_sensitivity": float(avg_stress_sensitivity),
                "stress_vulnerable_count": int(len(df[df["stress_increase"] > 0.15]))
            },
            "top_10_risky_accounts": top_risky,
            "decision_breakdown": decision_breakdown,
            "last_updated": datetime.now().isoformat()
        }
    
    def get_risk_histogram(self, bins: int = 10) -> Dict:
        """Get PD distribution histogram."""
        if not self.predictions_log:
            return {"bins": [], "counts": []}
        
        df = pd.DataFrame(self.predictions_log)
        counts, bin_edges = np.histogram(df["pd"], bins=bins, range=(0, 1))
        
        return {
            "bins": bin_edges.tolist(),
            "counts": counts.tolist()
        }

# Global portfolio instance
portfolio_service = PortfolioService()
