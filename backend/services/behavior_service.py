"""
Behavioral Deviation Score Service
Measures deviation from customer's historical average behavior

Author: Advanced Risk Analytics Team
Version: 1.0.0
"""

import numpy as np
import pandas as pd

class BehaviorAnalysisService:
    """
    Behavioral deviation analysis
    Compares current behavior to historical baselines
    """
    
    def __init__(self):
        self.lookback_periods = {
            '3m': 90,
            '6m': 180
        }
        
    def calculate_deviation_score(self, customer_data):
        """
        Calculate behavioral deviation score
        
        Args:
            customer_data: dict with keys:
                - current_spending
                - avg_spending_3m
                - avg_spending_6m
                - std_spending_6m
                - current_utilization
                - avg_utilization_6m
                - std_utilization_6m
                - current_salary_delay
                - avg_salary_delay_6m
                - std_salary_delay_6m
                
        Returns:
            dict with behavior_deviation_score
        """
        deviations = []
        
        # 1. Spending Deviation
        current_spending = customer_data.get('expenses', 0)
        income = customer_data.get('income', 5000)
        
        # Logic: If no historical average, assume current spending is the normal behavior 
        # unless it's extremely high relative to income.
        avg_spending_6m = customer_data.get('avg_spending_6m')
        if avg_spending_6m is None:
            # Proxy: If current spending > 80% of income, it's a deviation
            avg_spending_6m = income * 0.4 
            std_spending_6m = income * 0.1
        else:
            std_spending_6m = customer_data.get('std_spending_6m', avg_spending_6m * 0.2)
        
        spending_dev = abs(current_spending - avg_spending_6m) / max(std_spending_6m, 1)
        # Cap individual deviations to avoid one feature dominating
        deviations.append(min(spending_dev, 4.0)) 
        
        # 2. Credit Utilization Deviation
        current_util = customer_data.get('credit_utilization', 0)
        avg_util_6m = customer_data.get('avg_utilization_6m', 0.3)
        std_util_6m = customer_data.get('std_utilization_6m', 0.1)
        
        util_dev = abs(current_util - avg_util_6m) / max(std_util_6m, 0.01)
        deviations.append(min(util_dev, 4.0))
        
        # 3. Salary Delay Deviation
        current_delay = customer_data.get('salary_delay_days', 0)
        avg_delay_6m = customer_data.get('avg_salary_delay_6m', 0)
        std_delay_6m = customer_data.get('std_salary_delay_6m', 2)
        
        delay_dev = abs(current_delay - avg_delay_6m) / max(std_delay_6m, 1)
        deviations.append(min(delay_dev, 4.0))
        
        # 4. Transaction Frequency Deviation
        current_txn_count = customer_data.get('current_txn_count_30d', 30)
        avg_txn_count_6m = customer_data.get('avg_txn_count_6m', 30)
        std_txn_count_6m = customer_data.get('std_txn_count_6m', 5)
        
        txn_dev = abs(current_txn_count - avg_txn_count_6m) / max(std_txn_count_6m, 1)
        deviations.append(min(txn_dev, 4.0))
        
        # Aggregate deviation score (average of z-scores)
        avg_deviation = np.mean(deviations)
        
        # Normalize to 0-1 using a shifted sigmoid to make 0 deviation = low score
        # Using 0.8 as a center point so that small deviations stay low
        normalized_score = 1 / (1 + np.exp(-1.5 * (avg_deviation - 1.0)))
        
        return {
            'behavior_deviation_score': float(normalized_score),
            'avg_z_score': float(avg_deviation),
            'spending_deviation': float(spending_dev),
            'utilization_deviation': float(util_dev),
            'salary_delay_deviation': float(delay_dev),
            'transaction_frequency_deviation': float(txn_dev)
        }
        
    def predict(self, customer_data):
        """
        Predict behavioral deviation
        
        Args:
            customer_data: dict of customer features
            
        Returns:
            dict with behavior_deviation_score and components
        """
        return self.calculate_deviation_score(customer_data)

# Singleton instance
_behavior_service = None

def get_behavior_service():
    """Get singleton behavior analysis service"""
    global _behavior_service
    if _behavior_service is None:
        _behavior_service = BehaviorAnalysisService()
    return _behavior_service
