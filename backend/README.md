# Production FastAPI Backend - Quick Start

## 🚀 Financial Risk & Compliance Intelligence Engine

Enterprise-grade ML platform with 5 integrated risk assessment modules.

---

## Quick Start

### 1. Start the Server
```bash
cd backend
uvicorn app:app --host 127.0.0.1 --port 8080 --reload
```

### 2. Access Interactive Docs
```
http://localhost:8080/docs
```

### 3. Test the API
```bash
python test_fastapi.py
```

---

## API Endpoints

### Health Check
```bash
curl http://localhost:8080/health
```

### Risk Prediction
```bash
curl -X POST http://localhost:8080/predict \
  -H "Content-Type: application/json" \
  -d @test_request.json
```

---

## Architecture

### Weighted Risk Scoring
```
overall_risk_score = 
    50% × delinquency_score +
    20% × fraud_score +
    15% × behavior_score +
    15% × stress_score
```

### Risk Bands
- **LOW**: < 0.4
- **MEDIUM**: 0.4 - 0.7
- **HIGH**: > 0.7

---

## Key Features

✅ **FastAPI** - Modern, fast, auto-documented  
✅ **Pydantic Validation** - Type-safe requests/responses  
✅ **Model Registry** - Load once, use many times  
✅ **SHAP Explainability** - Top 5 feature drivers  
✅ **Weighted Scoring** - Sophisticated risk aggregation  
✅ **CORS Enabled** - Frontend-ready  
✅ **Auto Docs** - Interactive Swagger UI at `/docs`  
✅ **Audit Logging** - Every prediction logged  
✅ **Production Ready** - Multi-worker support  

---

## Response Format

```json
{
  "customer_id": 12345,
  "delinquency_score": 0.78,
  "fraud_anomaly_score": 0.66,
  "behavior_deviation_score": 0.72,
  "stress_risk_score": 0.81,
  "overall_risk_score": 0.76,
  "overall_risk_band": "HIGH",
  "sar_flag": true,
  "sar_reason": "High delinquency under stress",
  "top_risk_drivers": [
    {"feature": "expense_volatility", "importance": 0.401},
    {"feature": "risky_spend_ratio", "importance": 0.315}
  ],
  "model_version": "v1.0.0"
}
```

---

## Production Deployment

```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## 🎯 For Hackathons / Demos

**Pitch Points:**
- ✅ Multi-model risk architecture (5 ML modules)
- ✅ Fraud detection layer (IsolationForest)
- ✅ Behavioral analytics (deviation scoring)
- ✅ Stress testing engine (economic scenarios)
- ✅ Automated SAR triggers (compliance)
- ✅ Explainable AI (SHAP)
- ✅ Production API (FastAPI + OpenAPI docs)
- ✅ Full audit logging
