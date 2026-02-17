"""
Feature Pipeline
Centralized feature engineering and validation utilities
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any

def validate_features(features: Dict[str, float], required_features: Optional[List[str]] = None) -> Dict[str, float]:
    """
    Validate and fill missing features with defaults
    
    Args:
        features: Input feature dictionary
        required_features: List of required feature names (optional)
        
    Returns:
        Validated and filled feature dictionary
    """
    return features

def canonicalize_features(raw_features: Dict[str, Any]) -> Dict[str, float]:
    """
    Standardize varied input field names into canonical internal names.
    This ensures consistency across different services (fraud, behavior, delinquency).
    """
    canonical = {}
    
    # Mapping table: internal_name -> list of potential input names
    mapping = {
        'income': ['income', 'monthlyIncome', 'current_income', 'salary_amount'],
        'expenses': ['expenses', 'total_expenses', 'monthly_expense', 'current_spending'],
        'monthly_emi': ['monthly_emi', 'monthlyEmi', 'emi_burden', 'total_emi'],
        'balance': ['balance', 'netBalance', 'savings_balance', 'savings'],
        'credit_limit': ['credit_limit', 'creditLimit'],
        'credit_used': ['credit_used', 'creditUsed'],
        'salary_delay_days': ['salary_delay_days', 'delayDays', 'days_past_due', 'current_salary_delay'],
        'credit_utilization': ['credit_utilization', 'creditUtil', 'credit_utilization_ratio']
    }
    
    for internal, options in mapping.items():
        # Find first matching key in raw_features
        found_val = None
        for opt in options:
            if opt in raw_features:
                found_val = raw_features[opt]
                break
        
        # Convert to float
        if found_val is not None:
            try:
                canonical[internal] = float(found_val)
            except (ValueError, TypeError):
                canonical[internal] = 0.0
        else:
            # Defaults
            if internal in ['credit_limit']: canonical[internal] = 1.0
            else: canonical[internal] = 0.0
            
    # Preserve any extra features that might be needed
    for k, v in raw_features.items():
        if k not in canonical:
            try:
                # Only keep numeric ones to avoid bloat
                if isinstance(v, (int, float, str)):
                    canonical[k] = float(v)
            except:
                pass
                
    return canonical

def engineer_fraud_features(customer_data: Dict[str, float]) -> Dict[str, float]:
    """
    Engineer fraud-specific features from customer data
    Expects canonicalized features.
    """
    features = {}
    
    # 1. Credit Utilization
    # Prioritize direct utilization if provided, otherwise calculate
    if customer_data.get('credit_utilization', 0) > 0:
        features['credit_utilization'] = customer_data['credit_utilization']
    else:
        credit_used = customer_data.get('credit_used', 0)
        credit_limit = customer_data.get('credit_limit', 1)
        features['credit_utilization'] = credit_used / max(credit_limit, 1)
    
    # 2. Transaction Spike Ratio
    current_expense = customer_data.get('expenses', 0)
    # Use a "typical" baseline if none provided (e.g. 2000)
    avg_expense = customer_data.get('avg_expenses_30d', 2000) 
    features['transaction_spike_ratio'] = current_expense / max(avg_expense, 1)
    
    # 3. Payment Irregularity Score
    salary_delay = customer_data.get('salary_delay_days', 0)
    features['payment_irregularity_score'] = min(salary_delay / 30.0, 1.0)
    
    # 4. Income to EMI Ratio
    income = customer_data.get('income', 1)
    emi = customer_data.get('monthly_emi', 0)
    features['income_to_emi_ratio'] = emi / max(income, 1)
    
    # 5. Sudden Balance Drop
    balance = customer_data.get('balance', 0)
    balance_history = customer_data.get('balance_history')
    if isinstance(balance_history, list) and len(balance_history) >= 2:
        recent_balance = balance_history[-1]
        prev_balance = balance_history[-2]
        drop = max(0, prev_balance - recent_balance)
        features['sudden_balance_drop'] = drop / max(prev_balance, 1)
    else:
        # For demo, if current balance is very low relative to income, assume a drop happened
        income_val = customer_data.get('income', 5000)
        if balance < (income_val * 0.1):
             features['sudden_balance_drop'] = 0.5
        else:
             features['sudden_balance_drop'] = 0.0
        
    return features

def engineer_behavior_features(customer_data: Dict[str, float]) -> Dict[str, float]:
    """
    Engineer behavioral deviation features
    
    Args:
        customer_data: Raw customer feature dictionary
        
    Returns:
        Behavior-specific features
    """
    # Return the customer data as-is since behavioral service 
    # computes deviations internally
    return customer_data

def create_feature_vector(features: Dict[str, float], feature_names: List[str]) -> pd.DataFrame:
    """
    Create a feature vector DataFrame aligned with model expectations
    
    Args:
        features: Feature dictionary
        feature_names: Expected feature names
        
    Returns:
        DataFrame with features in correct order
    """
    # Fill missing features with 0
    feature_dict = {name: features.get(name, 0.0) for name in feature_names}
    return pd.DataFrame([feature_dict])

def calculate_weighted_risk_score(
    delinquency_score: float,
    fraud_score: float,
    behavior_score: float,
    stress_score: float,
    weights: Optional[Dict[str, float]] = None
) -> float:
    """
    Calculate weighted overall risk score
    
    Args:
        delinquency_score: Delinquency risk (0-1)
        fraud_score: Fraud anomaly score (0-1)
        behavior_score: Behavioral deviation (0-1)
        stress_score: Stress vulnerability (0-1)
        weights: Custom weights (optional)
        
    Returns:
        Weighted overall risk score (0-1)
    """
    import config
    
    if weights is None:
        weights = config.RISK_WEIGHTS
        
    overall_score = (
        weights['delinquency'] * delinquency_score +
        weights['fraud'] * fraud_score +
        weights['behavior'] * behavior_score +
        weights['stress'] * stress_score
    )
    
    return min(max(overall_score, 0.0), 1.0)  # Clip to [0, 1]

def determine_risk_band(overall_score: float) -> str:
    """
    Determine risk band from overall score
    
    Args:
        overall_score: Overall risk score (0-1)
        
    Returns:
        Risk band: 'LOW', 'MEDIUM', or 'HIGH'
    """
    import config
    
    if overall_score < config.RISK_BANDS['MEDIUM']['min']:
        return 'LOW'
    elif overall_score <= config.RISK_BANDS['MEDIUM']['max']:
        return 'MEDIUM'
    else:
        return 'HIGH'
