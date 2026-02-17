# Financial Risk & Compliance Intelligence Platform

> **Enterprise-grade ML platform for multi-model risk assessment**

A production-ready full-stack application that runs 5 machine learning models simultaneously to assess financial risk, detect fraud, analyze behavioral patterns, simulate economic stress, and automatically trigger compliance alerts (SAR).

---

## System Architecture

```
Frontend (React)  ←→  Backend (FastAPI)  ←→  5 ML Models
   Port 5190           Port 8080           (XGBoost, IsolationForest, etc.)
```

---

## Quick Start

### 1. Start Backend (FastAPI)

```bash
cd backend
uvicorn app:app --host 127.0.0.1 --port 8080 --reload
```

**Backend will be running at:** `http://localhost:8080`  
**API Documentation:** `http://localhost:8080/docs`

### 2. Start Frontend (React)

```bash
cd frontend
npm install  # first time only
npm run dev
```

**Frontend will be running at:** `http://localhost:5190` (or next available port)

### 3. Test Integration

```bash
python test_integration.py
```

This will verify:
- ✅ Backend health endpoint
- ✅ Prediction endpoint with sample data
- ✅ Frontend accessibility

---

## Demo Flow (for Hackathon/Presentation)

1. **Open Frontend:** Navigate to `http://localhost:5190`
2. **Dashboard:** See system health and 5 ML modules
3. **Risk Assessment:** Click "Risk Assessment" in navbar
4. **Load Sample Data:** Click "Sample Data" button to auto-fill form
5. **Analyze:** Click "Analyze Risk" button
6. **View Results:**
   - Overall risk gauge (circular progress)
   - 4 individual risk cards (delinquency, fraud, behavior, stress)
   - SAR alert (if triggered)
   - Risk breakdown bar chart
   - Top 5 SHAP feature drivers
   - Stress scenario results

---

## Key Features

### Backend (FastAPI)
- **5 ML Models:** Delinquency (XGBoost), Fraud (IsolationForest), Behavior, Stress
- **Model Registry:** Singleton pattern, loads all models once at startup
- **Weighted Scoring:** 50% delinquency + 20% fraud + 15% behavior + 15% stress
- **SHAP Explainability:** Top feature importance for predictions
- **SAR Engine:** Automated Suspicious Activity Report triggering
- **Pydantic Validation:** Request/response schemas
- **Auto-generated Docs:** Swagger UI at `/docs`
- **CORS Enabled:** Frontend integration ready

### Frontend (React + Vite + Tailwind)
- **3 Pages:** Dashboard, Risk Assessment, System Health
- **8 Components:** RiskGauge, RiskCard, RiskBreakdownChart, SarAlert, FeatureImpactTable, CustomerForm, Navbar, LoadingSpinner
- **Dark Mode:** Toggle in navbar with smooth transitions
- **Responsive:** Works on desktop, tablet, mobile
- **Real-time Visualization:** Animated charts and gauges
- **Sample Data:** One-click demo customer data

---

## Tech Stack

### Backend
- FastAPI (async web framework)
- Uvicorn (ASGI server)
- Pydantic (validation)
- Scikit-learn, XGBoost (ML models)
- SHAP (explainability)
- Joblib (model serialization)

### Frontend
- React 18
- Vite 5.4
- Tailwind CSS 3.4
- Recharts (visualizations)
- Axios (HTTP client)
- React Router (navigation)
- Lucide React (icons)

---

## API Endpoints

### Health Check
```http
GET /health
```
Returns: `{ "status": "healthy", "models_loaded": true, "version": "1.0.0" }`

### Risk Prediction
```http
POST /predict
Content-Type: application/json

{
  "customer_id": 12345,
  "features": {
    "balance": 15000.0,
    "credit_utilization": 0.9,
    "salary_delay_days": 5.0,
    ...
  }
}
```

Returns:
```json
{
  "customer_id": 12345,
  "delinquency_score": 0.78,
  "fraud_anomaly_score": 0.66,
  "behavior_deviation_score": 0.72,
  "stress_risk_score": 0.88,
  "overall_risk_score": 0.76,
  "overall_risk_band": "HIGH",
  "sar_flag": true,
  "sar_reason": "...",
  "top_risk_drivers": [
    { "feature": "credit_utilization", "importance": 1.6958 }
  ],
  "stress_scenarios": { ... },
  "model_version": "1.0.0",
  "timestamp": "2026-02-15T14:00:00"
}
```

### Audit Logs
```http
GET /api/audit/recent?n=10
```

---

## Sample Integration Test Results

```
======================================================================
TESTING FRONTEND-BACKEND INTEGRATION
======================================================================

[1/3] Testing /health endpoint...
Status Code: 200
[OK] Backend Status: healthy
[OK] Models Loaded: True
[OK] API Version: 1.0.0

[2/3] Testing /predict endpoint...
Status Code: 200

[OK] RISK ASSESSMENT RESULTS:
  Customer ID: 12345
  Overall Risk Score: 25.8%
  Overall Risk Band: LOW

  Individual Scores:
    - Delinquency: 0.0%
    - Fraud Anomaly: 53.8%
    - Behavior Deviation: 50.0%
    - Stress Risk: 50.0%

  SAR Triggered: False

  Top 3 Risk Drivers (SHAP):
    1. risky_spend_ratio: 1.6958
    2. obligation_pressure: 0.6901
    3. expense_volatility: 0.6197

[3/3] Frontend Accessibility...
[OK] Frontend accessible at http://localhost:5190
[OK] HTML loaded (711 bytes)

======================================================================
INTEGRATION TEST COMPLETE
======================================================================
```

---

## Project Structure

```
.
├── backend/
│   ├── app.py                    # Main FastAPI application
│   ├── config.py                 # Configuration management
│   ├── model_registry.py         # Model loading singleton
│   ├── schemas/
│   │   ├── request_schema.py     # API request validation
│   │   └── response_schema.py    # API response models
│   ├── services/
│   │   ├── delinquency_service.py
│   │   ├── fraud_service.py
│   │   ├── behavior_service.py
│   │   ├── stress_service.py
│   │   ├── sar_service.py
│   │   ├── explainability_service.py
│   │   └── audit_service.py
│   ├── utils/
│   │   └── feature_pipeline.py   # Feature engineering
│   └── models/                   # Trained ML models
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── PredictionPage.jsx
│   │   │   └── HealthStatus.jsx
│   │   ├── components/
│   │   │   ├── Navbar.jsx
│   │   │   ├── CustomerForm.jsx
│   │   │   ├── RiskGauge.jsx
│   │   │   ├── RiskCard.jsx
│   │   │   ├── RiskBreakdownChart.jsx
│   │   │   ├── SarAlert.jsx
│   │   │   ├── FeatureImpactTable.jsx
│   │   │   └── LoadingSpinner.jsx
│   │   ├── services/
│   │   │   └── api.js            # Axios API client
│   │   ├── App.jsx
│   │   └── main.jsx
│   └── package.json
│
└── test_integration.py           # End-to-end integration test
```

---

## Production Features

✅ **Multi-Model Intelligence** - 5 ML models working together  
✅ **Real-time Scoring** - Sub-second predictions  
✅ **Explainable AI** - SHAP feature importance  
✅ **Compliance Ready** - Automated SAR triggering  
✅ **Enterprise UI** - Professional banking aesthetic  
✅ **Dark Mode** - Full theme support  
✅ **Responsive** - Works on all devices  
✅ **Type-Safe** - Pydantic validation  
✅ **Auto-Documented** - Swagger UI  
✅ **Production-Ready** - Error handling, logging, CORS  

---

## Troubleshooting

### Backend not running
```bash
cd backend
uvicorn app:app --host 127.0.0.1 --port 8080 --reload
```

### Frontend shows "Backend Connection Failed"
- Ensure backend is running on port 8080
- Check CORS settings in `backend/config.py`

### Port already in use
- Frontend will automatically find next available port
- Backend: change port in uvicorn command

---

## Contributors

Built as part of the Financial Risk & Compliance Intelligence Engine project.

---

## License

This project is for demonstration and educational purposes.
