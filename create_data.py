import pandas as pd
import numpy as np

# Generate 10,000 synthetic banking customers
n = 10000
np.random.seed(42)

data = {
    'cust_id': [f"CUST_{i:04d}" for i in range(n)],
    'salary_delay': np.random.poisson(2, n),
    'upi_lender_freq': np.random.randint(0, 8, n),
    'savings_drop_pct': np.random.uniform(0, 0.6, n),
    'failed_debits': np.random.choice([0, 1, 2, 3], n, p=[0.75, 0.15, 0.07, 0.03]),
    'utility_delay_days': np.random.randint(0, 10, n)
}

df = pd.DataFrame(data)

# Logic: High risk if salary is late (>5 days) OR frequent failed debits
risk_formula = (df['salary_delay'] * 0.4) + (df['failed_debits'] * 0.5) + (df['upi_lender_freq'] * 0.1)
df['will_default_4w'] = (risk_formula > 2.5).astype(int)

df.to_csv('delinquency_signals.csv', index=False)
print("delinquency_signals.csv generated with 10,000 rows.")
