# 🚀 Server Access Information

## ✅ SERVERS RUNNING

### 🎨 Frontend (React App)
**URL:** http://localhost:5188

**Features:**
- Dashboard with system health
- Risk Assessment page with customer form
- Real-time risk visualization
- SAR alerts
- SHAP feature importance
- Dark/light mode toggle

### ⚙️ Backend (FastAPI)
**URL:** http://localhost:8080

**API Documentation:** http://localhost:8080/docs

**Key Endpoints:**
- `GET /health` - System health check
- `POST /predict` - Risk prediction
- `GET /api/audit/recent` - Recent audit logs

---

## 🎯 Quick Demo Flow

1. **Open Frontend:** http://localhost:5188
2. **Navigate:** Click "Risk Assessment" in navbar
3. **Load Sample Data:** Click "Sample Data" button
4. **Submit:** Click "Analyze Risk"
5. **View Results:**
   - Overall Risk Gauge (circular)
   - 4 Individual Risk Cards (delinquency, fraud, behavior, stress)
   - SAR Alert (if triggered)
   - Risk Breakdown Chart
   - Top 5 SHAP Features
   - Stress Scenarios

---

## 🔧 System Status

**Backend:** Running on port 8080 ✅  
**Frontend:** Running on port 5188 ✅  
**Models:** All 5 ML models loaded ✅  
**CORS:** Frontend port configured ✅  
**Performance:** ~180ms inference time ✅

---

## 📊 ML Models Active

1. **Delinquency Risk** (XGBoost)
2. **Fraud Anomaly** (IsolationForest)
3. **Behavior Deviation** (Rule-based)
4. **Stress Simulation** (Scenario-based)
5. **SAR Engine** (Compliance triggers)

Plus:
- SHAP Explainability
- Audit Logging
- Feature Engineering Pipeline

---

## 🛠️ If You Need to Restart

### Backend:
```bash
cd backend
uvicorn app:app --host 127.0.0.1 --port 8080 --reload
```

### Frontend:
```bash
cd frontend
npm run dev
```

---

**Last Updated:** 2026-02-15 14:26  
**Status:** FULLY OPERATIONAL ✅
