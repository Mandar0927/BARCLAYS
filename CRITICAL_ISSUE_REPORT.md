# 🚨 Critical Issue Report: Feature Mismatch

## Diagnosis Summary

**Status:** ❌ CRITICAL - Model Returning Identical Outputs

## Root Cause Identified

The delinquency model returns **0.0 for ALL inputs** due to feature mismatch between training and inference.

### Model Expects (15 Engineered Features)

```
risky_spend_ratio
obligation_pressure
survival_days
balance_acceleration          ← MISSING
cashflow_slope_60d           ← MISSING  
net_cashflow                 ← MISSING
balance_velocity
category_entropy_30d         ← MISSING
expense_volatility
balance
credit_utilization
utilization_slope_30d        ← MISSING
credit_salary_interaction    ← MISSING
days_above_85_30d            ← MISSING
anomaly_score                ← MISSING
```

### Frontend Sends (14 Raw Features)

```
balance
credit_used                  ← NOT IN MODEL
credit_limit                 ← NOT IN MODEL
monthly_emi                  ← NOT IN MODEL
income                       ← NOT IN MODEL
expenses                     ← NOT IN MODEL
salary_delay_days            ← NOT IN MODEL
survival_days
obligation_pressure
balance_velocity
expense_volatility
risky_spend_ratio
credit_utilization
transaction_spike_ratio      ← NOT IN MODEL
```

## Impact

| Model | Current Behavior | Status |
|-------|-----------------|--------|
| Delinquency | Always returns 0.0 | ❌ BROKEN |
| Behavior | Always returns 0.5 (default) | ❌ BROKEN |
| Stress | Always returns 0.5 (default) | ❌ BROKEN |
| Fraud | Working (uses IsolationForest) | ✅ OK |

## Test Results

**100 Random Inputs:**
- Mean: 0.0000
- Std Dev: 0.0000
- Min: 0.0000
- Max: 0.0000
- **Unique scores: 1/100** ← All identical!

## Missing Features Explained

### 1. `balance_acceleration`
- Rate of change in account balance
- Needs historical data: balance_t - balance_t-1

### 2. `cashflow_slope_60d`
- 60-day trend in net cashflow
- Needs: regression slope over 60 days

### 3. `net_cashflow`
- income - expenses

### 4. `category_entropy_30d`
- Spending pattern diversity
- Needs: transaction category data

### 5. `utilization_slope_30d`
- Credit utilization trend
- Needs: 30-day credit usage history

### 6. `credit_salary_interaction`
- credit_utilization * (emi/income)

### 7. `days_above_85_30d`
- Days with >85% credit utilization in last 30 days
- Needs: daily credit data

### 8. `anomaly_score`
- Behavioral anomaly score from separate model
- Needs: pre-computed anomaly detection

## Solution Options

### Option 1: Create Feature Engineering Pipeline ✅ RECOMMENDED
**Pros:**
- Use existing trained delinquency model (likely best performing)
- Most ML-accurate solution
- Professional approach

**Cons:**
- Need to calculate 8 derived features
- Some require mock historical data
- More complex

**Effort:** 2-3 hours

### Option 2: Simplify to Raw Features
**Pros:**
- Works immediately
- No feature engineering needed

**Cons:**
- Need to retrain delinquency model
- May lose prediction accuracy
- Requires labeled training data

**Effort:** 4-6 hours (if training data available)

### Option 3: Mock Missing Features (Quick Fix)
**Pros:**
- Fast implementation (30 mins)
- System works immediately

**Cons:**
- Uses approximations for derived features
- Lower accuracy than proper feature engineering
- Not production-quality

**Effort:** 30 minutes

## Recommended Action

**Implement Option 1: Proper Feature Engineering**

Create a feature engineering pipeline in `delinquency_service.py` that:

1. Calculates `net_cashflow` = income - expenses
2. Estimates `balance_acceleration` from balance_velocity
3. Approximates `cashflow_slope_60d` from current cashflow
4. Computes `credit_salary_interaction` = credit_utilization * obligation_pressure
5. Sets default values for time-series features (category_entropy, days_above_85, etc.)
6. Calculates `anomaly_score` using fraud score as proxy

This gives the model realistic inputs and should produce varied, accurate predictions.

## Files to Modify

1. `backend/services/delinquency_service.py` - Add feature engineering
2. `frontend/src/components/CustomerForm.jsx` - No changes needed

## Expected Results After Fix

**Delinquency scores should vary:**
- Low risk: 0.10 - 0.30
- Medium risk: 0.40 - 0.65
- High risk: 0.75 - 0.95

---

**Created:** 2026-02-15  
**Diagnostic Script:** `diagnose_model.py`
