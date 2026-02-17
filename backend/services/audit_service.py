"""
Model Audit Logger
Logs all predictions for compliance tracking and model monitoring

Author: Advanced Risk Analytics Team
Version: 1.0.0
"""

import os
import csv
from datetime import datetime
import json

class AuditLogger:
    """
    Audit logging system for model predictions
    Ensures compliance with regulatory requirements
    """
    
    def __init__(self, log_path='logs/prediction_audit_log.csv'):
        self.log_path = log_path
        self.ensure_log_file()
        
    def ensure_log_file(self):
        """Create log file with headers if it doesn't exist"""
        if not os.path.exists(self.log_path):
            os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
            with open(self.log_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'timestamp',
                    'customer_id',
                    'delinquency_score',
                    'fraud_score',
                    'behavior_score',
                    'stress_score',
                    'overall_risk_band',
                    'sar_flag',
                    'sar_reason',
                    'top_5_features',
                    'model_version',
                    'input_features_json'
                ])
                
    def log_prediction(self, prediction_data):
        """
        Log a prediction to audit trail
        
        Args:
            prediction_data: dict with keys:
                - customer_id
                - delinquency_score
                - fraud_anomaly_score
                - behavior_deviation_score
                - stress_risk_score
                - overall_risk_band
                - sar_flag
                - sar_reason
                - top_risk_drivers (list of dicts)
                - input_features (dict)
                - model_version
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Extract top 5 features
        top_drivers = prediction_data.get('top_risk_drivers', [])[:5]
        top_features_str = json.dumps([
            {'feature': d['feature'], 'importance': d['importance']} 
            for d in top_drivers
        ])
        
        # Convert input features to JSON
        input_features_json = json.dumps(prediction_data.get('input_features', {}))
        
        row = [
            timestamp,
            prediction_data.get('customer_id'),
            prediction_data.get('delinquency_score', 0),
            prediction_data.get('fraud_anomaly_score', 0),
            prediction_data.get('behavior_deviation_score', 0),
            prediction_data.get('stress_risk_score', 0),
            prediction_data.get('overall_risk_band', 'UNKNOWN'),
            prediction_data.get('sar_flag', False),
            prediction_data.get('sar_reason', ''),
            top_features_str,
            prediction_data.get('model_version', '1.0.0'),
            input_features_json
        ]
        
        # Append to log file
        with open(self.log_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(row)
            
    def get_recent_logs(self, n=10):
        """
        Get the most recent n log entries
        
        Args:
            n: number of recent logs to retrieve
            
        Returns:
            list of dicts
        """
        if not os.path.exists(self.log_path):
            return []
            
        with open(self.log_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            logs = list(reader)
            return logs[-n:]

# Singleton instance
_audit_logger = None

def get_audit_logger():
    """Get singleton audit logger"""
    global _audit_logger
    if _audit_logger is None:
        _audit_logger = AuditLogger()
    return _audit_logger
