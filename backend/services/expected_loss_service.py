"""
Expected Loss Service
Calculates potential financial loss based on default probability.
Formula: EL = PD * EAD * LGD
"""
from typing import Dict, Any, Optional

class ExpectedLossService:
    """
    Calculates expected loss and related financial impact metrics.
    """
    
    def __init__(self, lgd_default: float = 0.45):
        """
        Args:
            lgd_default: Default Loss Given Default percentage (0.45 is standard for unsecured)
        """
        self.lgd_default = lgd_default
    
    def calculate_el(self, pd: float, balance: float, stress_pd: Optional[float] = None) -> Dict[str, Any]:
        """
        Calculate Expected Loss.
        
        Args:
            pd: Probability of Default (0-1)
            balance: Current outstanding balance (Exposure)
            stress_pd: PD under economic stress
            
        Returns:
            Dictionary with EL metrics
        """
        # Exposure At Default (EAD)
        ead = balance
        
        # Base Expected Loss
        expected_loss = pd * ead * self.lgd_default
        
        # Stress Expected Loss
        stress_el = (stress_pd if stress_pd is not None else pd) * ead * self.lgd_default
        
        # Impact categorization
        if expected_loss > 5000:
            severity = "CRITICAL"
        elif expected_loss > 1000:
            severity = "SIGNIFICANT"
        elif expected_loss > 200:
            severity = "MODERATE"
        else:
            severity = "LOW"
            
        return {
            "expected_loss": float(expected_loss),
            "stress_expected_loss": float(stress_el),
            "exposure_at_default": float(ead),
            "loss_given_default": float(self.lgd_default),
            "el_severity": severity,
            "loss_provision_required": float(expected_loss * 1.1)  # Buffer for uncertainty
        }

def get_el_service():
    return ExpectedLossService()
