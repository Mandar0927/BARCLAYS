"""
Request Schemas
Pydantic models for API request validation
"""

from pydantic import BaseModel, Field, field_validator
from typing import Dict, Optional, Any, Union

class CustomerRiskRequest(BaseModel):
    """Request schema for risk prediction endpoint"""
    
    customer_id: Union[str, int] = Field(..., description="Unique customer identifier")
    
    features: Dict[str, Any] = Field(
        ...,
        description="Customer financial features as key-value pairs (supports floats, lists, etc.)"
    )
    
    @field_validator('features')
    @classmethod
    def validate_features(cls, v):
        """Ensure features dict is not empty"""
        if not v:
            raise ValueError("Features dictionary cannot be empty")
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "customer_id": 12345,
                "features": {
                    "balance": 15000,
                    "credit_used": 45000,
                    "credit_limit": 50000,
                    "monthly_emi": 8000,
                    "income": 50000,
                    "expenses": 25000,
                    "salary_delay_days": 5,
                    "survival_days": 15,
                    "obligation_pressure": 0.16,
                    "balance_velocity": -100,
                    "expense_volatility": 0.13,
                    "risky_spend_ratio": 0.05
                }
            }
        }

class SimulationRequest(BaseModel):
    """Request schema for scenario simulation"""
    features: Dict[str, Any] = Field(..., description="Base customer features")
    income_change_pct: float = Field(default=-0.2, description="Percentage change in income (e.g., -0.2 for 20% drop)")
    interest_rate_change: float = Field(default=0.02, description="Change in interest rate (e.g., 0.02 for +2%)")
    emi_increase_pct: float = Field(default=0.15, description="Percentage increase in EMI")
    
    class Config:
        json_schema_extra = {
            "example": {
                "features": {"income": 50000, "balance": 15000},
                "income_change_pct": -0.3,
                "interest_rate_change": 0.05
            }
        }
