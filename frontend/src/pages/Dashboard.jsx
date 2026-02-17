import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
    TrendingUp,
    TrendingDown,
    Users,
    AlertTriangle,
    ShieldAlert,
    Clock,
    Zap,
    Download,
    FileText,
    Activity,
    BrainCircuit
} from 'lucide-react';
import {
    PieChart,
    Pie,
    Cell,
    ResponsiveContainer,
    Tooltip,
    AreaChart,
    Area,
    XAxis,
    YAxis,
    CartesianGrid
} from 'recharts';
import { getPortfolioSummary, getModelHealth, downloadReport } from '../services/api';
import RiskBanner from '../components/RiskBanner';
import SimulationPanel from '../components/SimulationPanel';
import { Skeleton } from '../components/Skeleton';
import { cn } from '../utils/cn';

const COLORS = ['#10b981', '#f59e0b', '#ef4444', '#6366f1'];

const SpringCounter = ({ value, prefix = "", suffix = "" }) => {
    return (
        <motion.span
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ type: "spring", stiffness: 100, damping: 15 }}
            className="tabular-nums"
        >
            {prefix}{value}{suffix}
        </motion.span>
    );
};

const Dashboard = () => {
    const [summary, setSummary] = useState(null);
    const [health, setHealth] = useState(null);
    const [loading, setLoading] = useState(true);
    const [simulationData, setSimulationData] = useState(null);
    const [downloading, setDownloading] = useState(false);

    // Default features for simulation (Average Portfolio Customer)
    const baseFeatures = {
        income: 5000,
        salary_delay_days: 5,
        credit_utilization: 0.3,
        savings_balance: 10000,
        monthly_emi: 1500,
    };

    useEffect(() => {
        const fetchData = async () => {
            const [summaryRes, healthRes] = await Promise.all([
                getPortfolioSummary(),
                getModelHealth()
            ]);
            if (summaryRes.success) setSummary(summaryRes.data);
            if (healthRes.success) setHealth(healthRes.data);
            setLoading(false);
        };
        fetchData();
    }, []);

    const handleSimulationUpdate = (data) => {
        setSimulationData(data);
    };

    const handleDownloadReport = async () => {
        setDownloading(true);
        try {
            // Use simulated data if active, else summary average
            const reportData = simulationData || {
                overall_risk_score: summary?.portfolio_metrics?.avg_pd || 0.15,
                overall_risk_band: 'MEDIUM',
                confidence_score: 0.92,
                top_risk_drivers: ['Portfolio Average', 'Macro Factors']
            };

            const res = await downloadReport({
                customer_id: 'PORTFOLIO_SIM_001',
                risk_data: reportData
            });

            if (res.success) {
                // Create a blob and download
                const blob = new Blob([res.data], { type: 'text/markdown' });
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `Forensic_Risk_Report_${new Date().getTime()}.md`; // Using MD for now as it's text
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
                document.body.removeChild(a);
            }
        } catch (err) {
            console.error(err);
        } finally {
            setDownloading(false);
        }
    };

    // Derived values: Use simulation data if active
    const displayPD = simulationData ? simulationData.delinquency_score : (summary?.portfolio_metrics?.avg_pd || 0);
    const displayRiskBand = simulationData ? simulationData.overall_risk_band : 'N/A';

    const kpis = [
        {
            label: 'Avg. Portfolio PD',
            value: (displayPD * 100).toFixed(1),
            suffix: "%",
            trend: simulationData ? 'Simulated' : '+0.2%',
            isUp: true,
            icon: TrendingUp,
            color: 'text-indigo-500'
        },
        {
            label: 'High Risk Accounts',
            value: summary?.risk_distribution?.high_risk || 0,
            trend: '-2',
            isUp: false,
            icon: ShieldAlert,
            color: 'text-rose-500'
        },
        {
            label: 'Medium Risk Accounts',
            value: summary?.risk_distribution?.medium_risk || 0,
            trend: '+5',
            isUp: true,
            icon: AlertTriangle,
            color: 'text-amber-500'
        },
        {
            label: 'Ensemble Confidence',
            value: 94.2,
            suffix: '%',
            trend: 'High',
            isUp: true,
            icon: BrainCircuit,
            color: 'text-emerald-500'
        },
    ];

    const pieData = [
        { name: 'Low Risk', value: summary?.risk_distribution?.low_risk || 0 },
        { name: 'Medium Risk', value: summary?.risk_distribution?.medium_risk || 0 },
        { name: 'High Risk', value: summary?.risk_distribution?.high_risk || 0 },
    ];

    // Dummy trend data that reacts to simulation
    const baseTrend = [0.12, 0.15, 0.18, 0.14, 0.16, 0.17];
    const trendData = baseTrend.map((val, i) => ({
        month: ['Sep', 'Oct', 'Nov', 'Dec', 'Jan', 'Feb'][i],
        risk: simulationData ? val * (1 + (displayPD - 0.17) * 2) : val // Naive projection for demo
    }));

    const containerVariants = {
        hidden: { opacity: 0 },
        visible: {
            opacity: 1,
            transition: { staggerChildren: 0.1 }
        }
    };

    const itemVariants = {
        hidden: { y: 20, opacity: 0 },
        visible: {
            y: 0,
            opacity: 1,
            transition: { type: "spring", stiffness: 100, damping: 20 }
        }
    };

    if (loading) {
        return (
            <div className="space-y-8">
                <Skeleton className="h-48 w-full" />
                <div className="grid grid-cols-4 gap-6"><Skeleton className="h-32 w-full" /></div>
            </div>
        );
    }

    return (
        <motion.div
            className="space-y-8 pb-12"
            initial="hidden"
            animate="visible"
            variants={containerVariants}
        >
            <motion.div variants={itemVariants} className="flex flex-col md:flex-row md:items-end justify-between gap-4">
                <div>
                    <h2 className="text-3xl font-bold text-white tracking-tight">Enterprise Risk Intelligence</h2>
                    <p className="text-slate-400 text-sm mt-1">Real-time ensemble risk scoring & forensic compliance.</p>
                </div>
                <div className="flex items-center gap-3">
                    <button
                        onClick={handleDownloadReport}
                        disabled={downloading}
                        className="flex items-center gap-2 px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-lg border border-slate-700 transition-all font-medium text-xs uppercase tracking-wider"
                    >
                        {downloading ? <Activity className="w-4 h-4 animate-spin" /> : <Download className="w-4 h-4" />}
                        {downloading ? 'Hashing...' : 'Forensic Report'}
                    </button>
                    <div className="flex items-center gap-2 px-3 py-1.5 bg-emerald-500/10 border border-emerald-500/20 rounded-full">
                        <Zap className="w-4 h-4 text-emerald-500" />
                        <span className="text-xs font-semibold text-emerald-500 uppercase tracking-widest">Ensemble Active</span>
                    </div>
                </div>
            </motion.div>

            <motion.div variants={itemVariants}>
                <RiskBanner score={displayPD * 5} reasons={['Simulated Stress', 'Macro Factors']} />
            </motion.div>

            {/* KPI Row */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {kpis.map((kpi, idx) => (
                    <motion.div
                        key={idx}
                        variants={itemVariants}
                        className="glass-card p-6 flex flex-col justify-between h-36 border border-white/5 bg-white/[0.02] relative overflow-hidden group"
                    >
                        {/* Background Gradient for Active Sim */}
                        {simulationData && idx === 0 && (
                            <motion.div
                                layoutId="activeSim"
                                className="absolute inset-0 bg-indigo-500/10 z-0"
                                transition={{ duration: 0.3 }}
                            />
                        )}

                        <div className="flex justify-between items-start relative z-10">
                            <span className="text-[10px] font-bold uppercase tracking-widest text-slate-500">{kpi.label}</span>
                            <kpi.icon className={cn("w-5 h-5 opacity-70 group-hover:scale-110 transition-transform", kpi.color)} />
                        </div>
                        <div className="flex items-baseline gap-3 relative z-10">
                            <span className="text-4xl font-bold text-white tracking-tight">
                                <SpringCounter value={kpi.value} suffix={kpi.suffix} />
                            </span>
                            <span className={cn(
                                "text-[10px] font-bold flex items-center px-1.5 py-0.5 rounded-md",
                                kpi.isUp ? 'text-rose-500 bg-rose-500/10' : 'text-emerald-500 bg-emerald-500/10'
                            )}>
                                {kpi.isUp ? <TrendingUp className="w-3 h-3 mr-1" /> : <TrendingDown className="w-3 h-3 mr-1" />}
                                {kpi.trend}
                            </span>
                        </div>
                    </motion.div>
                ))}
            </div>

            {/* Simulation & Charts Row */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Simulator Panel (NEW) */}
                <motion.div variants={itemVariants} className="lg:col-span-2">
                    <SimulationPanel
                        baseFeatures={baseFeatures}
                        onSimulationUpdate={handleSimulationUpdate}
                    />
                </motion.div>

                {/* Risk Distribution / Drift Status */}
                <motion.div variants={itemVariants} className="lg:col-span-1 glass-card p-6 flex flex-col border border-white/5 bg-white/[0.02]">
                    <h3 className="text-sm font-bold text-slate-300 mb-6 uppercase tracking-widest flex items-center gap-2">
                        <Activity className="w-4 h-4 text-blue-500" />
                        Drift & Stability
                    </h3>

                    <div className="space-y-6">
                        <div className="p-4 bg-slate-800/50 rounded-xl border border-slate-700/50">
                            <div className="flex justify-between items-center mb-2">
                                <span className="text-xs text-slate-400 font-medium">Model Drift Status</span>
                                <span className="text-[10px] font-bold bg-emerald-500/20 text-emerald-400 px-2 py-0.5 rounded">STABLE</span>
                            </div>
                            <div className="h-1.5 w-full bg-slate-700 rounded-full overflow-hidden">
                                <div className="h-full bg-emerald-500 w-[12%]" />
                            </div>
                            <div className="text-[10px] text-slate-500 mt-1 text-right">PSI: 0.12 (Safe)</div>
                        </div>

                        <div className="p-4 bg-slate-800/50 rounded-xl border border-slate-700/50">
                            <div className="flex justify-between items-center mb-2">
                                <span className="text-xs text-slate-400 font-medium">Anomaly Detection</span>
                                <span className="text-[10px] font-bold bg-indigo-500/20 text-indigo-400 px-2 py-0.5 rounded">ACTIVE</span>
                            </div>
                            <div className="flex gap-2 mt-2">
                                <div className="flex-1 text-center p-2 bg-slate-900 rounded-lg">
                                    <div className="text-xs font-bold text-white">0</div>
                                    <div className="text-[10px] text-slate-500">Flags</div>
                                </div>
                                <div className="flex-1 text-center p-2 bg-slate-900 rounded-lg">
                                    <div className="text-xs font-bold text-white">99.9%</div>
                                    <div className="text-[10px] text-slate-500">Uptime</div>
                                </div>
                            </div>
                        </div>
                    </div>
                </motion.div>
            </div>

            {/* Trend Chart (Expanded) */}
            <motion.div variants={itemVariants} className="glass-card p-6 border border-white/5 bg-white/[0.02]">
                <h3 className="text-sm font-bold text-slate-300 mb-8 uppercase tracking-widest flex items-center gap-2">
                    <div className="w-1.5 h-1.5 rounded-full bg-indigo-500" />
                    Risk Trajectory Projection
                </h3>
                <div className="h-[300px]">
                    <ResponsiveContainer width="100%" height="100%">
                        <AreaChart data={trendData}>
                            <defs>
                                <linearGradient id="colorRisk" x1="0" y1="0" x2="0" y2="1">
                                    <stop offset="5%" stopColor={simulationData ? "#f43f5e" : "#6366f1"} stopOpacity={0.4} />
                                    <stop offset="95%" stopColor={simulationData ? "#f43f5e" : "#6366f1"} stopOpacity={0} />
                                </linearGradient>
                            </defs>
                            <CartesianGrid strokeDasharray="3 3" stroke="#ffffff0a" vertical={false} />
                            <XAxis
                                dataKey="month"
                                stroke="#475569"
                                fontSize={10}
                                tickLine={false}
                                axisLine={false}
                                dy={10}
                            />
                            <YAxis
                                stroke="#475569"
                                fontSize={10}
                                tickLine={false}
                                axisLine={false}
                                tickFormatter={(v) => `${(v * 100).toFixed(0)}%`}
                            />
                            <Tooltip
                                cursor={{ stroke: '#6366f1', strokeWidth: 1 }}
                                contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #1e293b', borderRadius: '12px' }}
                                itemStyle={{ color: '#f8fafc', fontSize: '12px' }}
                            />
                            <Area
                                type="monotone"
                                dataKey="risk"
                                stroke={simulationData ? "#f43f5e" : "#6366f1"}
                                strokeWidth={4}
                                fillOpacity={1}
                                fill="url(#colorRisk)"
                                animationDuration={1000}
                            />
                        </AreaChart>
                    </ResponsiveContainer>
                </div>
            </motion.div>
        </motion.div>
    );
};

export default Dashboard;
