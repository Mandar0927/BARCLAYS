"""
SAR (Suspicious Activity Report) Trigger Engine
Implements rule-based logic to flag high-risk customers requiring SAR filing

Author: Advanced Risk Analytics Team
Version: 1.0.0
"""

class SAREngine:
    """
    SAR trigger logic based on compliance rules
    Combines fraud, delinquency, behavior, and stress scores
    """
    
    def __init__(self):
        self.thresholds = {
            'fraud_high': 0.8,
            'delinquency_high': 0.75,
            'behavior_high': 0.6,
            'stress_high': 0.85
        }
        
    def evaluate_sar_trigger(self, scores):
        """
        Evaluate if SAR should be triggered
        
        Args:
            scores: dict with keys:
                - fraud_anomaly_score
                - delinquency_score
                - behavior_deviation_score
                - stress_risk_score
                
        Returns:
            dict with sar_flag and sar_reason
        """
        fraud_score = scores.get('fraud_anomaly_score', 0)
        delinquency_score = scores.get('delinquency_score', 0)
        behavior_score = scores.get('behavior_deviation_score', 0)
        stress_score = scores.get('stress_risk_score', 0)
        
        reasons = []
        triggered = False
        
        # Condition 1: High fraud anomaly
        if fraud_score > self.thresholds['fraud_high']:
            triggered = True
            reasons.append(f"High fraud anomaly detected (score: {fraud_score:.3f})")
            
        # Condition 2: High delinquency + high behavioral deviation
        if (delinquency_score > self.thresholds['delinquency_high'] and 
            behavior_score > self.thresholds['behavior_high']):
            triggered = True
            reasons.append(
                f"High delinquency risk ({delinquency_score:.3f}) combined with "
                f"unusual behavioral deviation ({behavior_score:.3f})"
            )
            
        # Condition 3: High stress vulnerability
        if stress_score > self.thresholds['stress_high']:
            triggered = True
            reasons.append(f"Critical stress vulnerability detected (score: {stress_score:.3f})")
            
        # Compile reason
        if triggered:
            sar_reason = "; ".join(reasons)
        else:
            sar_reason = "No SAR trigger conditions met"
            
        return {
            'sar_flag': triggered,
            'sar_reason': sar_reason,
            'triggered_conditions': len(reasons)
        }
        
    def predict(self, scores):
        """
        Predict SAR flag
        
        Args:
            scores: dict of all risk scores
            
        Returns:
            dict with sar_flag and sar_reason
        """
        return self.evaluate_sar_trigger(scores)

# Singleton instance
_sar_engine = None

def get_sar_engine():
    """Get singleton SAR engine"""
    global _sar_engine
    if _sar_engine is None:
        _sar_engine = SAREngine()
    return _sar_engine
