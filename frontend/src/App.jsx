import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import DashboardLayout from './components/DashboardLayout';
import LandingPage from './pages/LandingPage';
import Dashboard from './pages/Dashboard';
import PredictionPage from './pages/PredictionPage';
import StressPage from './pages/StressPage';
import FraudPage from './pages/FraudPage';
import CompliancePage from './pages/CompliancePage';
import ReportsPage from './pages/ReportsPage';
import RiskDashboard from './pages/RiskDashboard';
import InterventionQueuePage from './pages/InterventionQueuePage';
import FeatureStorePage from './pages/FeatureStorePage';

function App() {
  return (
    <Router>
      <Routes>
        {/* Public Landing Page */}
        <Route path="/" element={<LandingPage />} />

        {/* Protected Dashboard Routes */}
        <Route path="/dashboard" element={<DashboardLayout children={<Dashboard />} />} />
        <Route path="/risk-dashboard" element={<DashboardLayout children={<RiskDashboard />} />} />
        <Route path="/intervention-queue" element={<DashboardLayout children={<InterventionQueuePage />} />} />
        <Route path="/predict" element={<DashboardLayout children={<PredictionPage />} />} />
        <Route path="/stress" element={<DashboardLayout children={<StressPage />} />} />
        <Route path="/fraud" element={<DashboardLayout children={<FraudPage />} />} />
        <Route path="/compliance" element={<DashboardLayout children={<CompliancePage />} />} />
        <Route path="/reports" element={<DashboardLayout children={<ReportsPage />} />} />
        <Route path="/risk-intelligence" element={<DashboardLayout children={<RiskDashboard />} />} />
        <Route path="/feature-store" element={<DashboardLayout children={<FeatureStorePage />} />} />
      </Routes>
    </Router>
  );
}

export default App;
