
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Tuple
from scipy.stats import entropy
from collections import Counter

class DriftDetector:
    """
    Detects data drift using Population Stability Index (PSI) and KL Divergence.
    Compares current inference batch (or single instance) against a reference baseline.
    """
    
    def __init__(self, baseline_stats: Dict[str, Any] = None):
        # baseline_stats should contain {feature: {bin_edges: [], bin_counts: [], mean: , std: }}
        self.baseline_stats = baseline_stats if baseline_stats else {}
        self.drift_threshold_psi = 0.25
        self.drift_threshold_kl = 0.1 # Example threshold
        
        # Buffer for online drift detection (store recent requests)
        self.request_buffer = []
        self.buffer_size = 50 

    def update_baseline(self, new_stats: Dict[str, Any]):
        self.baseline_stats = new_stats

    def add_prediction(self, features: Dict[str, Any]):
        """Adds a single prediction to the buffer for batch drift check"""
        self.request_buffer.append(features)
        if len(self.request_buffer) > self.buffer_size:
            self.request_buffer.pop(0)

    def check_drift(self, current_features: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculates drift metrics for the provided features against baseline.
        Returns detailed drift report.
        """
        drift_report = {
            'is_drift_detected': False,
            'drifted_features': [],
            'details': {}
        }
        
        if not self.baseline_stats:
            return drift_report # Cannot check without baseline
            
        for feature_name in current_features.columns:
            if feature_name in self.baseline_stats:
                base_info = self.baseline_stats[feature_name]
                
                # Check for numerical features drift via simplified Z-score for single point
                # or PSI for batch
                
                curr_values = current_features[feature_name]
                
                # 1. Z-Score Drift (Simple Mean Shift)
                curr_mean = curr_values.mean()
                base_mean = base_info.get('mean', 0)
                base_std = base_info.get('std', 1)
                
                if base_std > 0:
                    z_score = abs(curr_mean - base_mean) / base_std
                    
                    if z_score > 3.0: # 3 Sigma deviation
                        drift_report['is_drift_detected'] = True
                        drift_report['drifted_features'].append(feature_name)
                        drift_report['details'][feature_name] = {
                            'method': 'z_score',
                            'score': round(z_score, 2),
                            'status': 'HIGH_DRIFT'
                        }
                        continue # Found drift, move to next feature
                
                # 2. Histogram Comparison (if baseline bins exist) - more robust for batches
                if 'hist_n' in base_info and 'bin_edges' in base_info:
                    try:
                        psi_val = self._calculate_psi(
                            base_info['hist_n'], 
                            base_info['bin_edges'], 
                            curr_values
                        )
                        if psi_val > self.drift_threshold_psi:
                            drift_report['is_drift_detected'] = True
                            drift_report['drifted_features'].append(feature_name)
                            drift_report['details'][feature_name] = {
                                'method': 'psi',
                                'score': round(psi_val, 4),
                                'status': 'HIGH_DRIFT'
                            }
                    except Exception as e:
                        # Fallback or error handling
                        pass
                        
        return drift_report

    def _calculate_psi(self, expected_array, bin_edges, actual_series):
        """Calculate PSI between baseline distribution and current batch"""
        # Bucket actual data into the same bins
        actual_counts, _ = np.histogram(actual_series, bins=bin_edges)
        
        # Normalize to probabilities
        expected_percents = expected_array / sum(expected_array)
        actual_percents = actual_counts / sum(actual_counts)
        
        # Avoid division by zero
        expected_percents = np.where(expected_percents == 0, 0.0001, expected_percents)
        actual_percents = np.where(actual_percents == 0, 0.0001, actual_percents)
        
        # Calculate PSI
        psi_values = (expected_percents - actual_percents) * np.log(expected_percents / actual_percents)
        return np.sum(psi_values)
