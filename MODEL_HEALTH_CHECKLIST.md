# ✅ Quick Model Health Checklist

## 🔍 How to Know Your ML Model is Working

Use this quick checklist to verify your model is working properly!

---

## 📋 **BASIC HEALTH CHECK (5 Minutes)**

### ✅ Step 1: Model Files Exist
```bash
ls ./models/
```

**Should see:**
- ✅ `delinquency_model_advanced.pkl` 
- ✅ `feature_names_advanced.json`
- ✅ `model_metadata_advanced.json`

**If missing:** Run `python train_model_advanced.py`

---

### ✅ Step 2: Check Model Performance

Open `./models/model_metadata_advanced.json`:

```json
{
  "roc_auc": 0.8547,  // Should be > 0.75
  "precision": 0.8123,
  "recall": 0.7245
}
```

**Performance Guide:**
- 🎯 **ROC-AUC > 0.85** = Excellent! 
- ✅ **ROC-AUC 0.80-0.85** = Very Good
- ✅ **ROC-AUC 0.75-0.80** = Good (Acceptable)
- ⚠️ **ROC-AUC 0.70-0.75** = Fair (Needs improvement)
- ❌ **ROC-AUC < 0.70** = Poor (Retrain needed)

---

### ✅ Step 3: Look at Plots

Check `./plots/` folder for these files:

1. **`confusion_matrix.png`** ✅
   - Should show correct predictions in diagonal
   - Top-left and bottom-right should be big numbers

2. **`roc_curve.png`** ✅
   - Curve should be well above diagonal line
   - Higher curve = better model

3. **`feature_importance.png`** ✅
   - Top features should make sense:
     - salary_delay_days ✅
     - credit_utilization ✅
     - financial_stress_score ✅
     - balance features ✅

---

### ✅ Step 4: Test Prediction

```bash
python predict_customer_advanced.py
```

**Should see:**
```
Risk Score: 0.82
Risk Level: High
Top Features: salary_delay_days, credit_utilization...
```

**Good signs:**
- ✅ Risk scores between 0 and 1
- ✅ High-risk customers have high scores (>0.7)
- ✅ Low-risk customers have low scores (<0.3)
- ✅ No error messages

---

## 🧪 **DETAILED VALIDATION (Run Script)**

### Run Automated Validation:

```bash
python validate_model.py
```

This runs **8 comprehensive checks:**

1. ✅ **Model Loads** - Can load the saved model
2. ✅ **Prediction Works** - Can make predictions
3. ✅ **Output Format** - Probabilities are valid (0-1)
4. ✅ **Performance** - ROC-AUC meets threshold
5. ✅ **Distribution** - Predictions are well-distributed
6. ✅ **Features** - Important features make sense
7. ✅ **Sanity** - High-risk customers score higher
8. ✅ **Edge Cases** - Handles extreme values

**Expected Output:**
```
📊 VALIDATION SUMMARY
   Total Checks: 8
   Passed: 8
   Failed: 0
   Pass Rate: 100.0%

🎉 EXCELLENT! All validation checks passed!
```

---

## 🚨 **COMMON ISSUES & FIXES**

### Issue 1: ROC-AUC Too Low (<0.75)

**Symptoms:**
```
ROC-AUC Score: 0.68
```

**Fixes:**
1. Generate more data: Change `n_customers=2000` in `generate_temporal_data.py`
2. Check feature engineering: Verify temporal features calculated correctly
3. Retrain: `python train_model_advanced.py`

---

### Issue 2: Model Predicts All Same Value

**Symptoms:**
```
All predictions: 0.5
No variance in risk scores
```

**Fixes:**
1. Check class imbalance in data
2. Verify `scale_pos_weight` in training
3. Check if features have variance: `df.describe()`

---

### Issue 3: "File Not Found" Errors

**Symptoms:**
```
FileNotFoundError: banking_temporal_data.csv
```

**Fixes:**
```bash
# Regenerate data
python generate_temporal_data.py

# Retrain model
python train_model_advanced.py
```

---

### Issue 4: Predictions Don't Make Sense

**Symptoms:**
- Healthy customers getting high risk scores
- Risky customers getting low scores

**Fixes:**
1. Check feature signs (some should increase risk, some decrease)
2. Verify time-based split is correct (no data leakage)
3. Check SHAP explanations: `python model_explainability_advanced.py`

---

## 📊 **VISUAL INDICATORS**

### ✅ GOOD MODEL - ROC Curve:
```
    1.0 ┤     ╭─────────
        │    ╭╯
        │   ╭╯
        │  ╭╯
        │ ╭╯
    0.0 └─┴──────────
        0.0         1.0
```
**Curve hugs top-left corner = Good!**

### ❌ BAD MODEL - ROC Curve:
```
    1.0 ┤          ╭──
        │        ╭╯
        │      ╭╯
        │    ╭╯
        │  ╭╯
    0.0 └─┴─────────
        0.0         1.0
```
**Curve near diagonal = Random guessing!**

---

## 🎯 **QUICK SANITY CHECKS**

### Test 1: Extreme High Risk
```python
# Customer with all bad signals
risk_score = model.predict({
    'salary_delay_days': 15,
    'credit_utilization': 0.95,
    'savings_drawdown_ratio': 0.80,
    'failed_autodebit_count': 5
})
```
**Expected:** risk_score > 0.70 ✅

---

### Test 2: Extreme Low Risk
```python
# Customer with all good signals
risk_score = model.predict({
    'salary_delay_days': 0,
    'credit_utilization': 0.15,
    'current_balance': 50000,
    'failed_autodebit_count': 0
})
```
**Expected:** risk_score < 0.30 ✅

---

## 📈 **PERFORMANCE BENCHMARKS**

| Metric | Minimum | Good | Excellent |
|--------|---------|------|-----------|
| ROC-AUC | 0.75 | 0.80 | 0.85+ |
| Precision | 0.70 | 0.75 | 0.80+ |
| Recall | 0.65 | 0.70 | 0.75+ |
| Prediction Time | <100ms | <50ms | <10ms |

---

## ✅ **FINAL CHECKLIST**

Before considering your model "working properly":

- [ ] Model files exist in `./models/`
- [ ] ROC-AUC > 0.75 (ideally > 0.80)
- [ ] Confusion matrix shows good predictions
- [ ] ROC curve is above diagonal
- [ ] Top features make financial sense
- [ ] Can make predictions without errors
- [ ] High-risk customers score higher than low-risk
- [ ] Predictions vary (not all same value)
- [ ] Handles edge cases without crashing
- [ ] SHAP explanations make sense
- [ ] Passes automated validation script

---

## 🚀 **READY TO USE?**

If you can check ✅ on these:

- ✅ ROC-AUC > 0.75
- ✅ Predictions work
- ✅ Validation script passes
- ✅ Plots look good
- ✅ Sanity checks pass

**Then YES! Your model is working properly and ready to use!** 🎉

---

## 📞 **STILL NOT SURE?**

Run the automated validation:
```bash
python validate_model.py
```

It will tell you exactly what's working and what's not!

---

## 💡 **QUICK COMMANDS**

```bash
# Full validation
python validate_model.py

# Check model metadata
cat ./models/model_metadata_advanced.json

# Test prediction
python predict_customer_advanced.py

# View plots
open ./plots/roc_curve.png

# Retrain if needed
python train_model_advanced.py
```

---

**Remember:** A working model should:
1. Load without errors ✅
2. Make sensible predictions ✅  
3. Achieve ROC-AUC > 0.75 ✅
4. Have explainable feature importance ✅
5. Pass validation checks ✅

**If all 5 are true → Your model works! 🎉**
