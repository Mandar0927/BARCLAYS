import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
    Activity,
    ShieldAlert,
    TrendingUp,
    TrendingDown,
    Zap,
    Clock,
    FileText,
    BrainCircuit,
    Info,
    RefreshCw,
    Fingerprint
} from 'lucide-react';
import {
    ResponsiveContainer,
    Radar,
    RadarChart,
    PolarGrid,
    PolarAngleAxis,
    BarChart,
    Bar,
    XAxis,
    YAxis,
    Tooltip,
    Cell,
    LineChart,
    Line,
    CartesianGrid
} from 'recharts';
import { cn } from '../utils/cn';

const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length && payload[0].value !== undefined) {
        return (
            <div className="bg-slate-900 border border-white/10 p-3 rounded-lg shadow-xl">
                <p className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-1">{label}</p>
                <p className="text-xs font-bold text-white">
                    Value: <span className="text-blue-400">{typeof payload[0].value === 'number' ? payload[0].value.toFixed(2) : payload[0].value}</span>
                </p>
            </div>
        );
    }
    return null;
};

const CustomerIntelligenceView = ({ prediction }) => {
    const [simulatedScore, setSimulatedScore] = useState(null);
    const [isSimulating, setIsSimulating] = useState(false);

    if (!prediction) return (
        <div className="flex flex-col items-center justify-center p-20 glass-card">
            <BrainCircuit className="w-12 h-12 text-slate-700 animate-pulse mb-4" />
            <p className="text-slate-500 text-xs font-black uppercase tracking-widest">Awaiting Probe Sequence...</p>
        </div>
    );

    const score = simulatedScore !== null ? simulatedScore : (prediction.delinquency_score * 100);
    const riskLevel = score > 70 ? 'CRITICAL' : score > 40 ? 'ELEVATED' : 'STABLE';
    const riskColor = score > 70 ? 'text-rose-400' : score > 40 ? 'text-amber-400' : 'text-emerald-400';
    const riskBg = score > 70 ? 'bg-rose-500/10 border-rose-500/20' : score > 40 ? 'bg-amber-500/10 border-amber-500/20' : 'bg-emerald-500/10 border-emerald-500/20';

    const behaviorDetails = prediction.behavioral_details || {};
    const behaviorData = [
        { subject: 'Spending', A: (behaviorDetails.spending_deviation || 0) * 20, fullMark: 100 },
        { subject: 'Utilization', A: (behaviorDetails.utilization_deviation || 0) * 20, fullMark: 100 },
        { subject: 'Salary', A: (behaviorDetails.salary_delay_deviation || 0) * 20, fullMark: 100 },
        { subject: 'Frequency', A: (behaviorDetails.transaction_frequency_deviation || 0) * 20, fullMark: 100 },
        { subject: 'Forecast', A: (prediction.delinquency_score || 0) * 100, fullMark: 100 },
    ];

    const shapData = (prediction.top_risk_drivers || []).map(d => ({
        name: d.feature,
        value: Math.abs(d.importance || 0),
        isPositive: (d.importance || 0) > 0
    }));

    const timelineData = [
        { name: 'Sep', score: 35 },
        { name: 'Oct', score: 32 },
        { name: 'Nov', score: 45 },
        { name: 'Dec', score: 42 },
        { name: 'Jan', score: 38 },
        { name: 'Feb', score: score },
    ];

    const [adjustments, setAdjustments] = useState({
        income_shock_adj: 0,
        utilization_adj: 0,
        savings_drop_adj: 0,
        salary_delay_adj: 0
    });

    const handleSimulation = async (type, val) => {
        setIsSimulating(true);
        const floatVal = parseFloat(val);

        const newAdjustments = { ...adjustments, [type]: floatVal };
        setAdjustments(newAdjustments);

        try {
            const { simulateScenario } = await import('../services/api');
            const res = await simulateScenario({
                customer_id: prediction.customer_id,
                features: prediction.features,
                adjustments: newAdjustments
            });

            if (res.success) {
                setSimulatedScore(res.data.simulated_score * 100);
            }
        } catch (err) {
            console.error("Simulation failed:", err);
        } finally {
            setIsSimulating(false);
        }
    };

    return (
        <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-8 animate-fadeIn"
        >
            {/* Legend/Status Header */}
            <div className="flex items-center justify-between px-4">
                <div className="flex items-center gap-2">
                    <Activity className="w-4 h-4 text-blue-500" />
                    <span className="text-[10px] font-black text-slate-500 uppercase tracking-[0.3em]">Forensic Profile: {prediction.customer_id || 'PROBE-001'}</span>
                </div>
                <div className="flex items-center gap-4">
                    <div className="flex items-center gap-1.5">
                        <div className={cn("w-1.5 h-1.5 rounded-full", (prediction.confidence_score || 0) > 0.8 ? "bg-emerald-500" : "bg-amber-500")} />
                        <span className="text-[9px] font-bold text-slate-500 uppercase tracking-widest">Ensemble Confidence: {((prediction.confidence_score || 0) * 100).toFixed(1)}%</span>
                    </div>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
                {/* Left Column: Gauge & Key Metrics */}
                <div className="lg:col-span-5 space-y-8">
                    <div className="glass-card p-10 flex flex-col items-center relative overflow-hidden">
                        <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-transparent via-blue-500/50 to-transparent" />

                        {/* Gauge Visual */}
                        <div className="relative w-64 h-64 mb-6">
                            <svg className="w-full h-full transform -rotate-90">
                                <circle
                                    cx="128" cy="128" r="110"
                                    fill="transparent"
                                    stroke="currentColor"
                                    strokeWidth="12"
                                    className="text-slate-900"
                                />
                                <motion.circle
                                    cx="128" cy="128" r="110"
                                    fill="transparent"
                                    stroke="currentColor"
                                    strokeWidth="12"
                                    strokeDasharray={2 * Math.PI * 110}
                                    initial={{ strokeDashoffset: 2 * Math.PI * 110 }}
                                    animate={{ strokeDashoffset: (2 * Math.PI * 110) * (1 - score / 100) }}
                                    transition={{ duration: 1.5, ease: "circOut" }}
                                    className={cn("transition-colors duration-500", riskColor.replace('text-', 'stroke-'))}
                                    strokeLinecap="round"
                                />
                            </svg>
                            <div className="absolute inset-0 flex flex-col items-center justify-center">
                                <motion.span
                                    key={score}
                                    initial={{ scale: 0.8, opacity: 0 }}
                                    animate={{ scale: 1, opacity: 1 }}
                                    className="text-6xl font-black text-white tracking-tighter"
                                >
                                    {score.toFixed(0)}
                                </motion.span>
                                <span className={cn("text-[10px] font-black uppercase tracking-[0.2em] mt-1", riskColor)}>
                                    Risk Score
                                </span>
                            </div>
                        </div>

                        <div className={cn("px-4 py-1.5 rounded-full text-[10px] font-black tracking-[0.2em] border", riskBg, riskColor)}>
                            {riskLevel} RISK PROFILE
                        </div>

                        <div className="mt-8 grid grid-cols-2 gap-4 w-full">
                            <div className="p-4 bg-slate-900/50 border border-white/5 rounded-2xl flex flex-col items-center">
                                <span className="text-[9px] font-black text-slate-500 uppercase tracking-widest mb-1">Stability Trend</span>
                                <div className="flex items-center gap-1 text-emerald-400">
                                    <TrendingDown className="w-4 h-4" />
                                    <span className="text-sm font-bold">-2.4%</span>
                                </div>
                            </div>
                            <div className="p-4 bg-slate-900/50 border border-white/5 rounded-2xl flex flex-col items-center">
                                <span className="text-[9px] font-black text-slate-500 uppercase tracking-widest mb-1">Confidence</span>
                                <div className={cn("flex items-center gap-1", (prediction.confidence_score || 0) > 0.8 ? "text-blue-400" : "text-amber-400")}>
                                    <ShieldAlert className="w-4 h-4" />
                                    <span className="text-sm font-bold uppercase">{prediction.confidence_level || 'UNKNOWN'}</span>
                                </div>
                            </div>
                        </div>
                    </div>

                    <div className={cn("glass-card p-8 border-l-4 bg-blue-500/[0.02]", prediction.overall_risk_band === 'HIGH' ? "border-l-rose-500" : prediction.overall_risk_band === 'MEDIUM' ? "border-l-amber-500" : "border-l-emerald-500")}>
                        <h4 className="text-xs font-black text-white uppercase tracking-widest mb-4 flex items-center gap-2">
                            <BrainCircuit className="w-4 h-4 text-blue-400" />
                            Next-Best-Action (AI)
                        </h4>
                        <p className="text-slate-400 text-sm leading-relaxed mb-6">
                            {prediction.intervention || "Based on the internal model trajectory, no immediate intervention is required at this time. Routine monitoring is recommended."}
                        </p>
                        <button className="w-full btn-premium flex items-center justify-center gap-2">
                            <FileText className="w-4 h-4" /> {prediction.overall_risk_band === 'HIGH' ? "Initiate Escalation Protocol" : "Download Forensic Dossier"}
                        </button>
                    </div>
                </div>

                {/* Right Column: SHAP & Radar */}
                <div className="lg:col-span-7 space-y-8">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                        {/* Radar Chart */}
                        <div className="glass-card p-6">
                            <h4 className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-6 flex items-center gap-2">
                                <Zap className="w-4 h-4 text-amber-400" />
                                Risk Decomposition
                            </h4>
                            <div className="h-[220px]">
                                <ResponsiveContainer width="100%" height="100%">
                                    <RadarChart cx="50%" cy="50%" outerRadius="80%" data={behaviorData}>
                                        <defs>
                                            <linearGradient id="radarGrad" x1="0" y1="0" x2="1" y2="1">
                                                <stop offset="0%" stopColor="#3b82f6" stopOpacity={0.8} />
                                                <stop offset="100%" stopColor="#2563eb" stopOpacity={0.3} />
                                            </linearGradient>
                                        </defs>
                                        <PolarGrid stroke="#ffffff0a" />
                                        <PolarAngleAxis dataKey="subject" tick={{ fill: '#64748b', fontSize: 10, fontWeight: 'bold' }} />
                                        <Radar
                                            name="Profile"
                                            dataKey="A"
                                            stroke="#3b82f6"
                                            strokeWidth={2}
                                            fill="url(#radarGrad)"
                                            fillOpacity={0.6}
                                        />
                                    </RadarChart>
                                </ResponsiveContainer>
                            </div>
                        </div>

                        {/* SHAP Bars */}
                        <div className="glass-card p-6">
                            <h4 className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-6 flex items-center gap-2">
                                <TrendingUp className="w-4 h-4 text-indigo-400" />
                                Top Risk Drivers (SHAP)
                            </h4>
                            <div className="space-y-4">
                                {shapData.map((d, i) => (
                                    <div key={i} className="flex flex-col gap-1">
                                        <div className="flex justify-between text-[9px] font-black uppercase text-slate-500 tracking-tighter">
                                            <span>{d.name}</span>
                                            <span className={d.isPositive ? "text-rose-400" : "text-emerald-400"}>
                                                {d.isPositive ? '+' : '-'}{d.value}
                                            </span>
                                        </div>
                                        <div className="h-1.5 w-full bg-slate-900 rounded-full overflow-hidden">
                                            <motion.div
                                                initial={{ width: 0 }}
                                                animate={{ width: `${d.value * 20}%` }}
                                                className={cn("h-full", d.isPositive ? "bg-rose-500" : "bg-emerald-500")}
                                            />
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>

                    {/* Simulation Panel */}
                    <div className="glass-card p-8 group overflow-hidden relative">
                        {isSimulating && (
                            <div className="absolute inset-0 bg-blue-500/5 animate-pulse pointer-events-none" />
                        )}
                        <h4 className="text-xs font-black text-white uppercase tracking-widest mb-8 flex items-center gap-3">
                            <RefreshCw className={cn("w-4 h-4 text-blue-400", isSimulating && "animate-spin")} />
                            "What-If" Intelligence Simulator
                        </h4>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-10 mb-8">
                            <div className="space-y-6">
                                <div className="space-y-3">
                                    <div className="flex justify-between text-[10px] font-black text-slate-500 uppercase tracking-widest">
                                        <span>Income Sensitivity</span>
                                        <span className="text-white">{(adjustments.income_shock_adj * 100).toFixed(0)}%</span>
                                    </div>
                                    <input
                                        type="range"
                                        min="-0.5"
                                        max="0.5"
                                        step="0.05"
                                        value={adjustments.income_shock_adj}
                                        className="w-full h-1 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-blue-500"
                                        onChange={(e) => handleSimulation('income_shock_adj', e.target.value)}
                                    />
                                </div>
                                <div className="space-y-3">
                                    <div className="flex justify-between text-[10px] font-black text-slate-500 uppercase tracking-widest">
                                        <span>Utilization Offset</span>
                                        <span className="text-white">{(adjustments.utilization_adj * 100).toFixed(0)}%</span>
                                    </div>
                                    <input
                                        type="range"
                                        min="-0.2"
                                        max="0.5"
                                        step="0.05"
                                        value={adjustments.utilization_adj}
                                        className="w-full h-1 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-blue-500"
                                        onChange={(e) => handleSimulation('utilization_adj', e.target.value)}
                                    />
                                </div>
                            </div>

                            <div className="bg-slate-900/50 rounded-2xl p-6 border border-white/5 flex flex-col items-center justify-center relative overflow-hidden">
                                <div className="text-[9px] font-black text-slate-500 uppercase tracking-[0.3em] mb-2">Simulated Delta</div>
                                <div className={cn("text-3xl font-black tabular-nums tracking-tighter", simulatedScore ? "text-blue-400" : "text-slate-700")}>
                                    {simulatedScore ? `${(simulatedScore - (prediction.delinquency_score * 100)).toFixed(2)}%` : "0.00%"}
                                </div>
                                <div className="absolute bottom-0 right-0 p-2 opacity-5">
                                    <Zap className="w-12 h-12 text-blue-500" />
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* Timeline */}
                    <div className="glass-card p-8">
                        <h4 className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-8 flex items-center gap-2">
                            <Clock className="w-4 h-4 text-slate-500" />
                            6-Month Risk Trajectory
                        </h4>
                        <div className="h-[200px]">
                            <ResponsiveContainer width="100%" height="100%">
                                <LineChart data={timelineData}>
                                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#ffffff0a" />
                                    <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: '#64748b', fontSize: 10, fontWeight: 'bold' }} />
                                    <YAxis hide />
                                    <Tooltip content={<CustomTooltip />} />
                                    <Line
                                        type="monotone"
                                        dataKey="score"
                                        stroke="#3b82f6"
                                        strokeWidth={4}
                                        dot={{ fill: '#3b82f6', strokeWidth: 2, r: 4, stroke: '#0f172a' }}
                                        activeDot={{ r: 6, strokeWidth: 0 }}
                                        animationDuration={1500}
                                    />
                                </LineChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </div>
            </div>
        </motion.div>
    );
};

export default CustomerIntelligenceView;
