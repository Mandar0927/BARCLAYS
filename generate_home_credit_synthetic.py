import pandas as pd
import numpy as np
import os

def generate_synthetic_home_credit(num_customers=1000, output_dir='data_home_credit'):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    np.random.seed(42)
    sk_ids = np.arange(100001, 100001 + num_customers)
    
    # 1. application_train.csv
    app_train = pd.DataFrame({
        'SK_ID_CURR': sk_ids,
        'TARGET': np.random.choice([0, 1], size=num_customers, p=[0.92, 0.08]),
        'AMT_INCOME_TOTAL': np.random.normal(50000, 15000, num_customers).clip(10000, 200000),
        'AMT_CREDIT': np.random.normal(500000, 200000, num_customers).clip(100000, 2000000),
        'AMT_ANNUITY': np.random.normal(25000, 8000, num_customers).clip(5000, 100000),
        'DAYS_EMPLOYED': np.random.randint(-5000, -100, num_customers),
        'EXT_SOURCE_1': np.random.uniform(0, 1, num_customers),
        'EXT_SOURCE_2': np.random.uniform(0, 1, num_customers),
        'EXT_SOURCE_3': np.random.uniform(0, 1, num_customers),
        'CONSTANT_COL': 1.0, # To test cleaning
        'MISSING_COL': np.nan # To test cleaning
    })
    # Add some actual missingness
    app_train.loc[np.random.choice(app_train.index, 50), 'EXT_SOURCE_1'] = np.nan
    app_train.to_csv(f'{output_dir}/application_train.csv', index=False)
    
    # 2. bureau.csv
    bureau_data = []
    for sk_id in sk_ids:
        num_loans = np.random.randint(0, 10)
        for i in range(num_loans):
            bureau_data.append({
                'SK_ID_CURR': sk_id,
                'SK_ID_BUREAU': 5000000 + len(bureau_data),
                'CREDIT_ACTIVE': np.random.choice(['Closed', 'Active'], p=[0.7, 0.3]),
                'DAYS_CREDIT': np.random.randint(-2500, -10),
                'AMT_CREDIT_MAX_OVERDUE': np.random.choice([0, np.random.uniform(1000, 5000)], p=[0.9, 0.1]),
                'AMT_CREDIT_SUM': np.random.uniform(10000, 1000000),
                'AMT_CREDIT_SUM_OVERDUE': np.random.choice([0, np.random.uniform(100, 1000)], p=[0.95, 0.05])
            })
    bureau = pd.DataFrame(bureau_data)
    bureau.to_csv(f'{output_dir}/bureau.csv', index=False)
    
    # 3. installments_payments.csv
    inst_data = []
    for sk_id in sk_ids:
        num_inst = np.random.randint(5, 20)
        for i in range(1, num_inst + 1):
            days_inst = -30 * i
            delay = np.random.choice([0, np.random.randint(1, 10)], p=[0.8, 0.2])
            inst_data.append({
                'SK_ID_CURR': sk_id,
                'NUM_INSTALMENT_NUMBER': i,
                'DAYS_INSTALMENT': days_inst,
                'DAYS_ENTRY_PAYMENT': days_inst + delay,
                'AMT_INSTALMENT': 5000,
                'AMT_PAYMENT': 5000 if np.random.random() > 0.05 else 4000
            })
    inst = pd.DataFrame(inst_data)
    inst.to_csv(f'{output_dir}/installments_payments.csv', index=False)
    
    print(f"Synthetic datasets generated in {output_dir}")
    print(f"App Train: {app_train.shape}")
    print(f"Bureau: {bureau.shape}")
    print(f"Installments: {inst.shape}")

if __name__ == "__main__":
    generate_synthetic_home_credit()
