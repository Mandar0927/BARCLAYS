"""
Risk Trajectory Classification Service
Classifies customers based on risk trends and patterns.
"""
import numpy as np
from typing import Dict, Optional
from enum import Enum

class RiskTrajectory(str, Enum):
    STABLE_LOW = "Stable Low"
    RISING_RISK = "Rising Risk"
    VOLATILE = "Volatile Risk"
    CHRONIC_HIGH = "Chronic High"

class TrajectoryService:
    """
    Classifies customer risk trajectory based on history and trends.
    """
    
    def __init__(self):
        self.low_threshold = 0.3
        self.high_threshold = 0.7
        self.rising_threshold = 0.1
        self.volatility_threshold = 0.15
    
    def classify_trajectory(
        self,
        current_pd: float,
        risk_acceleration: float = 0.0,
        historical_variance: float = 0.0,
        prev_pd: Optional[float] = None
    ) -> Dict:
        """
        Classify risk trajectory.
        
        Args:
            current_pd: Current PD score
            risk_acceleration: Rate of change in risk
            historical_variance: Variance in historical PD
            prev_pd: Previous PD score
            
        Returns:
            Dictionary with trajectory classification
        """
        # Calculate trend if previous PD available
        if prev_pd is not None:
            trend = current_pd - prev_pd
        else:
            trend = risk_acceleration
        
        # Decision logic
        if current_pd < self.low_threshold and abs(trend) < 0.05 and historical_variance < 0.1:
            trajectory = RiskTrajectory.STABLE_LOW
            severity = "LOW"
            action = "Monitor quarterly"
            
        elif current_pd >= self.high_threshold and historical_variance < 0.15:
            trajectory = RiskTrajectory.CHRONIC_HIGH
            severity = "CRITICAL"
            action = "Immediate intervention required"
            
        elif trend > self.rising_threshold:
            trajectory = RiskTrajectory.RISING_RISK
            severity = "MEDIUM_HIGH"
            action = "Enhanced monitoring and early intervention"
            
        elif historical_variance > self.volatility_threshold:
            trajectory = RiskTrajectory.VOLATILE
            severity = "MEDIUM"
            action = "Investigate root cause of volatility"
            
        else:
            # Default to stable or rising based on trend
            if trend > 0.05:
                trajectory = RiskTrajectory.RISING_RISK
                severity = "MEDIUM"
            else:
                trajectory = RiskTrajectory.STABLE_LOW
                severity = "LOW"
            action = "Standard monitoring"
        
        return {
            "trajectory": trajectory.value,
            "severity": severity,
            "current_pd": float(current_pd),
            "trend": float(trend),
            "historical_variance": float(historical_variance),
            "recommended_action": action,
            "indicators": {
                "is_rising": trend > self.rising_threshold,
                "is_volatile": historical_variance > self.volatility_threshold,
                "is_high_risk": current_pd > self.high_threshold
            }
        }
