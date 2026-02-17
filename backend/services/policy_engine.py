"""
Decision Policy Engine
Separates ML prediction from business decision logic.
"""
from typing import Dict, Optional
from enum import Enum

class DecisionType(str, Enum):
    APPROVE = "APPROVE"
    REVIEW = "REVIEW"
    REJECT = "REJECT"

class PolicyEngine:
    """
    Rule-based decision engine.
    Translates risk scores into business decisions.
    """
    
    def __init__(
        self,
        pd_threshold: float = 0.5,
        stress_sensitivity_threshold: float = 0.15,
        stability_threshold: float = 0.4
    ):
        """
        Args:
            pd_threshold: PD above which decision is non-automatic
            stress_sensitivity_threshold: Stress sensitivity requiring review
            stability_threshold: Minimum stability for auto-approval
        """
        self.pd_threshold = pd_threshold
        self.stress_sensitivity_threshold = stress_sensitivity_threshold
        self.stability_threshold = stability_threshold
    
    def make_decision(
        self,
        pd: float,
        stress_sensitivity: Optional[float] = None,
        stability_score: Optional[float] = None,
        fraud_score: Optional[float] = None
    ) -> Dict:
        """
        Make credit decision based on risk and stability metrics.
        
        Args:
            pd: Probability of default
            stress_sensitivity: How much PD increases under stress
            stability_score: Prediction stability (0-1)
            fraud_score: Fraud risk score (0-1)
            
        Returns:
            Dictionary with decision and rationale
        """
        reasons = []
        decision = DecisionType.APPROVE
        risk_level = "LOW"
        
        # 1. PRIMARY DECISION BASED ON PD
        if pd < self.pd_threshold * 0.6:  # Very low risk
            decision = DecisionType.APPROVE
            risk_level = "LOW"
            reasons.append(f"Low risk score ({pd:.1%})")
        
        elif pd < self.pd_threshold:  # Moderate risk
            decision = DecisionType.APPROVE
            risk_level = "MEDIUM"
            reasons.append(f"Moderate risk score ({pd:.1%})")
            
        elif pd < self.pd_threshold * 1.3:  # Borderline
            decision = DecisionType.REVIEW
            risk_level = "MEDIUM_HIGH"
            reasons.append(f"Borderline risk score ({pd:.1%})")
            
        else:  # High risk
            decision = DecisionType.REJECT
            risk_level = "HIGH"
            reasons.append(f"High risk score ({pd:.1%})")
        
        # 2. STRESS SENSITIVITY CHECK
        if stress_sensitivity is not None and stress_sensitivity > self.stress_sensitivity_threshold:
            if decision == DecisionType.APPROVE:
                decision = DecisionType.REVIEW
                reasons.append(f"High stress sensitivity ({stress_sensitivity:.1%})")
            else:
                reasons.append(f"Vulnerable to economic stress ({stress_sensitivity:.1%})")
        
        # 3. STABILITY CHECK
        if stability_score is not None and stability_score < self.stability_threshold:
            if decision == DecisionType.APPROVE:
                decision = DecisionType.REVIEW
                reasons.append(f"Low prediction stability ({stability_score:.2f})")
        
        # 4. FRAUD CHECK
        if fraud_score is not None and fraud_score > 0.7:
            decision = DecisionType.REJECT
            risk_level = "CRITICAL"
            reasons.append(f"High fraud risk ({fraud_score:.1%})")
        
        # 5. FINAL OVERRIDE: Very high risk always rejects
        if pd > 0.85:
            decision = DecisionType.REJECT
            risk_level = "CRITICAL"
            if "Very high risk" not in " ".join(reasons):
                reasons.append("Very high probability of default")
        
        # 6. INTERVENTION ENGINE (BANK-GRADE)
        interventions = []
        if decision == DecisionType.REJECT:
            interventions.append({
                "action": "Immediate Disbursement Halt",
                "priority": "HIGH",
                "rationale": "Risk score exceeding maximum tolerance"
            })
            if pd > 0.9:
                interventions.append({
                    "action": "Trigger Internal Audit",
                    "priority": "MEDIUM",
                    "rationale": "Extreme risk indicates potential data anomaly or severe distress"
                })
        elif decision == DecisionType.REVIEW:
            if stress_sensitivity and stress_sensitivity > 0.2:
                interventions.append({
                    "action": "Collateral Refresh",
                    "priority": "MEDIUM",
                    "rationale": "High vulnerability to economic stress"
                })
            interventions.append({
                "action": "Soft SMS Reminder",
                "priority": "LOW",
                "rationale": "Pre-emptive communication for borderline profiles"
            })
        elif decision == DecisionType.APPROVE:
            if pd > 0.05: # Catch Prime customers as well for proactive health
                interventions.append({
                    "action": "Offer Payment Holiday",
                    "priority": "LOW",
                    "rationale": "Proactive liquidity offer for high-quality borrowers to ensure continued resilience."
                })
        
        return {
            "decision": decision.value,
            "risk_level": risk_level,
            "pd": float(pd),
            "stress_sensitivity": float(stress_sensitivity) if stress_sensitivity else None,
            "stability_score": float(stability_score) if stability_score else None,
            "fraud_score": float(fraud_score) if fraud_score else None,
            "reasons": reasons,
            "interventions": interventions, # NEW
            "requires_review": decision == DecisionType.REVIEW,
            "auto_approved": decision == DecisionType.APPROVE and pd < self.pd_threshold * 0.6
        }
