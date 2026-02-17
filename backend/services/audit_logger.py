"""
Audit Logging Service
Comprehensive logging for compliance and governance.
"""
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

try:
    import config
except ImportError:
    from backend import config

class AuditLogger:
    """
    Audit trail for all predictions and decisions.
    Stores comprehensive logs for regulatory compliance.
    """
    
    def __init__(self, log_file: Optional[Path] = None):
        """
        Args:
            log_file: Path to audit log file
        """
        if log_file is None:
            log_file = config.LOGS_DIR / "audit_log.json"
        
        self.log_file = log_file
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize log file if doesn't exist
        if not self.log_file.exists():
            with open(self.log_file, 'w') as f:
                json.dump([], f)
    
    def log_prediction(
        self,
        prediction_data: Dict,
        model_version: str = config.MODEL_VERSION
    ):
        """
        Log a prediction event from the full response object.
        
        Args:
            prediction_data: Dictionary validation of RiskPredictionResponse
            model_version: Model version used
        """
        # Read existing logs
        try:
            with open(self.log_file, 'r') as f:
                logs = json.load(f)
        except:
            logs = []
        
        # Extract fields from the flattened response structure
        customer_id = str(prediction_data.get("customer_id", "UNKNOWN"))
        
        # Create audit entry
        audit_entry = {
            "timestamp": datetime.now().isoformat(),
            "customer_id": customer_id,
            "model_version": model_version,
            "overall_risk_score": prediction_data.get("overall_risk_score"),
            "overall_risk_band": prediction_data.get("overall_risk_band"),
            "fraud_score": prediction_data.get("fraud_anomaly_score"),
            "sar_flag": prediction_data.get("sar_flag", False),
            "sar_reason": prediction_data.get("sar_reason", ""),
            "input_features": "Check request logs (optimized for storage)", # Full features often redundant here if logged in request
            "prediction_details": {
                "delinquency": prediction_data.get("delinquency_score"),
                "confidence": prediction_data.get("confidence_score"),
                "stress_score": prediction_data.get("stress_risk_score"),
                "behavior_score": prediction_data.get("behavior_deviation_score")
            },
            "top_drivers": [d.get('feature') if isinstance(d, dict) else str(d) for d in prediction_data.get("top_risk_drivers", [])][:3]
        }
        
        # Append and save
        logs.append(audit_entry)
        
        # Keep only last 10000 entries to prevent file from growing too large
        if len(logs) > 10000:
            logs = logs[-10000:]
        
        with open(self.log_file, 'w') as f:
            json.dump(logs, f, indent=2)
            
    def get_recent_logs(self, n: int = 20) -> List[Dict]:
        """Get the most recent n logs."""
        try:
            with open(self.log_file, 'r') as f:
                logs = json.load(f)
            return logs[-n:] if logs else []
        except:
            return []
    
    def get_customer_history(self, customer_id: str) -> List[Dict]:
        """
        Retrieve audit history for a specific customer.
        
        Args:
            customer_id: Customer identifier
            
        Returns:
            List of audit entries
        """
        try:
            with open(self.log_file, 'r') as f:
                logs = json.load(f)
            
            customer_logs = [log for log in logs if log.get("customer_id") == customer_id]
            return customer_logs
        except:
            return []
    
    def get_statistics(self) -> Dict:
        """
        Get audit log statistics.
        
        Returns:
            Dictionary with audit statistics
        """
        try:
            with open(self.log_file, 'r') as f:
                logs = json.load(f)
            
            total_predictions = len(logs)
            
            if total_predictions == 0:
                return {
                    "total_predictions": 0,
                    "avg_pd": 0.0,
                    "decision_breakdown": {}
                }
            
            # Calculate stats
            decisions = [log["prediction"]["decision"] for log in logs if log.get("prediction", {}).get("decision")]
            pds = [log["prediction"]["delinquency_score"] for log in logs 
                   if log.get("prediction", {}).get("delinquency_score") is not None]
            
            from collections import Counter
            decision_counts = Counter(decisions)
            
            return {
                "total_predictions": total_predictions,
                "avg_pd": sum(pds) / len(pds) if pds else 0.0,
                "decision_breakdown": dict(decision_counts),
                "high_risk_count": sum(1 for pd in pds if pd > 0.6),
                "high_risk_percentage": (sum(1 for pd in pds if pd > 0.6) / len(pds) * 100) if pds else 0.0
            }
        except:
            return {
                "total_predictions": 0,
                "error": "Could not read audit log"
            }

# Global audit logger instance
audit_logger = AuditLogger()
