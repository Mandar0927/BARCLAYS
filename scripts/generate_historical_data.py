import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

def generate_historical_data(n_customers=500, n_months=12):
    print(f"Generating {n_months} months of historical data for {n_customers} customers...")
    
    data = []
    
    for cust_id in range(1, n_customers + 1):
        # Base stats for customer
        base_income = np.random.uniform(40000, 150000)
        base_expenses = base_income * np.random.uniform(0.3, 0.7)
        base_emi = base_income * np.random.uniform(0.1, 0.4)
        credit_limit = base_income * np.random.uniform(1, 3)
        
        # Risk cohort: 10% are high risk
        is_risky = np.random.random() < 0.1
        
        # Monthly records
        history = []
        util_hist = []
        balance_hist = []
        prev_balance = base_income * 0.5
        
        for m in range(n_months):
            # Seasonal spending (Dec spike, Jan drop)
            seasonal_factor = 1.2 if m == 11 else (0.8 if m == 0 else 1.0)
            
            income = base_income + np.random.normal(0, 1000)
            expenses = base_expenses * seasonal_factor + np.random.normal(0, 2000)
            monthly_emi = base_emi
            
            if is_risky and m > 6:
                income *= 0.8
                salary_delay_days = np.random.randint(5, 15)
                gambling_spend = income * np.random.uniform(0.1, 0.3)
                credit_used = credit_limit * np.random.uniform(0.8, 0.95)
                min_payment_only = 1
            else:
                salary_delay_days = np.random.randint(0, 3)
                gambling_spend = np.random.uniform(0, 500)
                credit_used = credit_limit * np.random.uniform(0.1, 0.4)
                min_payment_only = 0
            
            balance = prev_balance + (income - expenses - monthly_emi)
            balance = max(balance, 500)
            
            util = credit_used / credit_limit
            util_hist.append(util)
            balance_hist.append(balance)
            
            # Keep hist slices for the record (passed as lists/strings for the engineer)
            util_history = util_hist[-4:]
            balance_7d = balance_hist[-7:]
            
            record = {
                'customer_id': cust_id,
                'month': m + 1,
                'income': income,
                'expenses': expenses,
                'monthly_emi': monthly_emi,
                'balance': balance,
                'prev_balance': prev_balance,
                'credit_limit': credit_limit,
                'credit_used': credit_used,
                'salary_delay_days': salary_delay_days,
                'utility_delay_days': np.random.randint(0, 5) if is_risky else 0,
                'gambling_spend': gambling_spend,
                'min_payment_only': min_payment_only,
                'utilization_history': util_history,
                'balance_7d_history': balance_7d,
                'target': 1 if (monthly_emi / (income + 1) > 0.4 and util > 0.8) else 0
            }
            history.append(record)
            prev_balance = balance
        
        data.extend(history)
        
    df = pd.DataFrame(data)
    
    # Save
    if not os.path.exists('data'): os.makedirs('data')
    df.to_csv('data/banking_historical_12m.csv', index=False)
    print(f"Dataset saved to data/banking_historical_12m.csv with {len(df)} rows.")

if __name__ == "__main__":
    generate_historical_data()
