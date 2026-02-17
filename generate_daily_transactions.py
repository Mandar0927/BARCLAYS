"""
Advanced Daily Transaction Data Generator
Generates 365 days of daily transaction data for advanced risk modeling.
Supports feature engineering for:
- 30-day rolling averages
- Velocity and acceleration of balance
- Spending entropy
- Granular expense categorization
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

# Set random seeds for reproducibility
np.random.seed(42)
random.seed(42)

def generate_daily_data(n_customers=1000, days=365):
    """
    Generate daily transaction-level data
    """
    print(f"[INFO] Generating daily data for {n_customers} customers over {days} days...")
    
    data = []
    start_date = datetime(2023, 1, 1)
    
    # Expense categories
    categories = ['Food', 'Transport', 'Shopping', 'Utility', 'Entertainment', 'Health', 'Lending App', 'Gambling']
    
    for customer_id in range(1, n_customers + 1):
        if customer_id % 100 == 0:
            print(f"  [OK] Processing customer {customer_id}/{n_customers}")
            
        # ---------------------------------------------------------
        # 1. Customer Profile
        # ---------------------------------------------------------
        will_default = np.random.random() < 0.25  # 25% default rate
        
        # Base financial stats
        monthly_income = np.random.randint(30000, 150000)
        base_daily_expense = (monthly_income * 0.60) / 30
        
        # Credit limit
        credit_limit = monthly_income * 3
        
        # Risk factors (intensify if defaulter)
        if will_default:
            default_start_day = np.random.randint(270, 360) # Defaults late in the year
            risk_velocity = "High"
        else:
            default_start_day = 9999
            risk_velocity = "Low"
            
        # Initial state
        current_balance = monthly_income * np.random.uniform(0.5, 2.0)
        credit_used = credit_limit * np.random.uniform(0.1, 0.3)
        salary_day = np.random.randint(1, 5)
        
        # ---------------------------------------------------------
        # 2. Daily Simulation
        # ---------------------------------------------------------
        for day_idx in range(days):
            current_date = start_date + timedelta(days=day_idx)
            is_weekend = current_date.weekday() >= 5
            day_of_month = current_date.day
            
            # Stress factor (ramps up before default)
            distance_to_default = default_start_day - day_idx
            if will_default and distance_to_default < 90 and distance_to_default > 0:
                stress = 1.0 - (distance_to_default / 90.0) # 0 to 1
            elif will_default and distance_to_default <= 0:
                stress = 1.0 # Max stress
            else:
                stress = 0.0
                
            # --- Income Event ---
            income_today = 0
            
            # Calculate effective salary day (with delay for stressed users)
            effective_salary_day = salary_day
            if stress > 0:
                effective_salary_day += int(stress * 15) # Delay up to 15 days
            
            salary_delay = max(0, effective_salary_day - salary_day)
            
            if day_of_month == effective_salary_day:
                # Add variance to income
                variance = 1.0 - (stress * 0.2) # Income drops up to 20% under stress
                income_today = monthly_income * variance
                current_balance += income_today
            
            # --- Expense Event ---
            # Base expense randomness
            daily_spend = base_daily_expense * np.random.uniform(0.5, 1.5)
            
            # Category selection
            if stress > 0.5:
                # Risky spending patterns
                cat_weights = [0.2, 0.1, 0.05, 0.1, 0.1, 0.05, 0.2, 0.2] # High Lending/Gambling
            else:
                # Normal spending
                cat_weights = [0.3, 0.2, 0.2, 0.1, 0.15, 0.05, 0.0, 0.0]
                
            category = random.choices(categories, weights=cat_weights, k=1)[0]
            
            # Risky Spend Multipliers
            if category == 'Gambling' or category == 'Lending App':
                daily_spend *= (1 + stress * 2) # Spend increases with stress
            
            # Weekend spikes
            if is_weekend and category in ['Shopping', 'Entertainment']:
                daily_spend *= 1.5
                
            expenses_today = daily_spend
            
            # Update Balance
            current_balance -= expenses_today
            
            # --- Credit Usage ---
            # If balance is low, use credit card
            credit_spend = 0
            if current_balance < 5000:
                credit_spend = expenses_today * 0.8 # Move 80% of expense to credit
                current_balance += credit_spend # Refund balance, move to debt
                credit_used += credit_spend
                
            # Interest / Bill Payments
            monthly_obligation = monthly_income * 0.4 # EMI + expected bill
            
            # Pay credit card bill on day 10
            if day_of_month == 10:
                payment_capacity = current_balance - 2000 # Leave small buffer
                min_due = credit_used * 0.05
                
                if payment_capacity >= credit_used:
                    payment = credit_used # Pay full
                elif payment_capacity >= min_due:
                    payment = payment_capacity # Pay what you can
                else:
                    payment = 0 # Missed payment
                    
                credit_used -= payment
                current_balance -= payment
                
            # Cap credit used
            if credit_used > credit_limit:
                credit_used = credit_limit # Maxed out
            
            # --- Feature Inputs ---
            # We record state at end of day
            
            # Target Logic: Will default in next 30 days?
            # Creating a binary target for the specific day prediction
            target = 1 if (will_default and (default_start_day - day_idx) <= 30 and (default_start_day - day_idx) > 0) else 0

            record = {
                'customer_id': customer_id,
                'date': current_date.strftime('%Y-%m-%d'),
                'day_idx': day_idx,
                'month': current_date.month,
                
                # Financial State
                'image_balance': float(current_balance), # SNAPSHOT
                'income': float(income_today),
                'expenses': float(expenses_today),
                'category': category,
                
                # Credit State
                'credit_used': float(credit_used),
                'credit_limit': float(credit_limit),
                
                # Metadata for Features
                'salary_delay_days': int(salary_delay),
                'monthly_emi': float(monthly_income * 0.2), # Fixed EMI
                'utility_delay_days': int(stress * 10) if day_of_month == 15 else 0, # Simulated utility delay
                
                # Risky Buckets
                'gambling_spend': expenses_today if category == 'Gambling' else 0.0,
                'lending_app_spend': expenses_today if category == 'Lending App' else 0.0,
                
                # Target
                'will_default_next_month': target,
                'is_defaulter_cohort': 1 if will_default else 0
            }
            
            data.append(record)
            
    # Convert to DataFrame
    df = pd.DataFrame(data)
    
    # Rename for consistency with advanced formulas
    df = df.rename(columns={'image_balance': 'balance'})
    
    print("\n[SUCCESS] Daily transaction data generated!")
    print(f"Total Rows: {len(df)}")
    print(f"Columns: {list(df.columns)}")
    
    return df

if __name__ == "__main__":
    df = generate_daily_data(n_customers=1000, days=365)
    
    output_path = "banking_daily_data.csv"
    df.to_csv(output_path, index=False)
    print(f"[SAVED] Data saved to {output_path}")
    
    # Validation check
    print("\n[CHECK] Sample of high risk spending:")
    risky = df[df['gambling_spend'] > 0].head()
    print(risky[['customer_id', 'date', 'gambling_spend', 'balance']])
