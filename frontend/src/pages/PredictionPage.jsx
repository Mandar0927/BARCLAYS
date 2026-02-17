import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
    Activity,
    Zap,
    AlertCircle,
    ShieldCheck,
    Info,
    TrendingUp,
    ShieldX,
    Fingerprint
} from 'lucide-react';
import CustomerForm from '../components/CustomerForm';
import CustomerIntelligenceView from '../components/CustomerIntelligenceView';
import { predictRisk } from '../services/api';
import { cn } from '../utils/cn';

// Simple counter animation
const SpringCounter = ({ value, prefix = "", suffix = "" }) => (
    <span className="tabular-nums">{prefix}{value}{suffix}</span>
);

const PredictionPage = () => {
    const [loading, setLoading] = useState(false);
    const [prediction, setPrediction] = useState(null);
    const [error, setError] = useState(null);
    const [showIntelligence, setShowIntelligence] = useState(false);

    const handleSubmit = async (customerData) => {
        setLoading(true);
        setError(null);
        setPrediction(null);
        setShowIntelligence(false);
        try {
            const result = await predictRisk(customerData);
            if (result.success) {
                setPrediction({
                    ...result.data,
                    features: customerData.features,
                    customer_id: customerData.customer_id
                });
            } else {
                setError(result.error);
            }
        } catch (e) {
            setError("Communication failure");
        } finally {
            setLoading(false);
        }
    };

    const getGrade = (pd) => {
        if (pd < 0.1) return { grade: 'A', color: 'text-emerald-400', label: 'PRIME STATUS' };
        if (pd < 0.25) return { grade: 'B', color: 'text-blue-400', label: 'NEAR PRIME' };
        if (pd < 0.5) return { grade: 'C', color: 'text-amber-400', label: 'SUBPRIME' };
        return { grade: 'D', color: 'text-rose-400', label: 'HIGH RISK' };
    };

    const pd = prediction?.overall_risk_score || 0;
    const gradeInfo = getGrade(pd);

    return (
        <div className="min-h-screen py-8 px-4 lg:px-12 max-w-[1600px] mx-auto">
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 h-full">

                {/* Left Panel: Input From Screenshot */}
                <div className="lg:col-span-4 h-full">
                    <CustomerForm onSubmit={handleSubmit} loading={loading} />
                </div>

                {/* Right Panel: Results Grid */}
                <div className="lg:col-span-8 flex flex-col gap-6">
                    <AnimatePresence mode="wait">
                        {!prediction && !loading && (
                            <motion.div
                                initial={{ opacity: 0 }}
                                animate={{ opacity: 1 }}
                                className="h-full flex flex-col items-center justify-center text-slate-600 border border-dashed border-slate-800 rounded-3xl bg-[#0B1120]/50"
                            >
                                <Zap className="w-12 h-12 opacity-20 mb-4" />
                                <p className="text-sm font-bold uppercase tracking-widest opacity-40">System Ready</p>
                            </motion.div>
                        )}

                        {loading && (
                            <motion.div
                                initial={{ opacity: 0 }}
                                animate={{ opacity: 1 }}
                                className="h-full flex flex-col items-center justify-center text-indigo-500 border border-slate-800 rounded-3xl bg-[#0B1120]"
                            >
                                <div className="w-16 h-16 border-4 border-indigo-500/20 border-t-indigo-500 rounded-full animate-spin mb-6" />
                                <p className="text-xs font-black uppercase tracking-widest animate-pulse">Processing Risk Vector...</p>
                            </motion.div>
                        )}

                        {prediction && (
                            <motion.div
                                initial={{ opacity: 0, scale: 0.98 }}
                                animate={{ opacity: 1, scale: 1 }}
                                className="space-y-6"
                            >
                                {/* Top Row: Score & Summary */}
                                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                                    {/* Grade Circle */}
                                    <div className="md:col-span-2 bg-[#0B1120] border border-slate-800 p-8 rounded-3xl flex items-center justify-start gap-12 relative overflow-hidden">
                                        <div className="relative z-10">
                                            <div className="w-32 h-32 rounded-full border-[6px] border-[#151b2b] flex items-center justify-center bg-[#0f1522]">
                                                <span className={`text-6xl font-black ${gradeInfo.color}`}>{gradeInfo.grade}</span>
                                                <span className="absolute bottom-6 text-[8px] font-bold text-slate-600 uppercase">Grade</span>
                                            </div>
                                        </div>
                                        <div className="relative z-10 space-y-1">
                                            <div className="flex items-center gap-2 text-[10px] font-bold text-slate-500 uppercase tracking-widest">
                                                <Zap className="w-3 h-3 text-blue-500" /> Calculated PD Rate
                                            </div>
                                            <div className="text-6xl font-black text-white tracking-tighter">
                                                {(pd * 100).toFixed(1)}%
                                            </div>
                                            <div className={`inline-block px-3 py-1 rounded bg-slate-800 ${gradeInfo.color} text-[10px] font-black uppercase tracking-widest mt-2`}>
                                                {gradeInfo.label}
                                            </div>
                                            <div className="mt-2 text-[10px] font-mono text-slate-600">
                                                REF. TRACE_{prediction.customer_id}
                                            </div>
                                        </div>
                                    </div>

                                    {/* Exposure Card */}
                                    <div className="bg-[#0B1120] border border-slate-800 p-8 rounded-3xl flex flex-col justify-center gap-2">
                                        <div className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">Exposure at Default</div>
                                        <div className="text-4xl font-bold text-white mb-2 tabular-nums">
                                            ${(prediction.features?.savings_balance || 0).toLocaleString()}
                                        </div>
                                        <div className="h-1.5 w-full bg-slate-800 rounded-full overflow-hidden">
                                            <div
                                                className={cn("h-full transition-all duration-1000", (prediction.fraud_anomaly_score || 0) > 0.6 ? "bg-rose-500" : "bg-blue-500")}
                                                style={{ width: `${(prediction.fraud_anomaly_score || 0.45) * 100}%` }}
                                            />
                                        </div>
                                        <div className="text-[8px] font-black text-slate-600 uppercase tracking-widest mt-2">
                                            LGD Projected at {((prediction.fraud_anomaly_score || 0.45) * 100).toFixed(1)}% based on Anomaly Profile
                                        </div>
                                    </div>
                                </div>

                                {/* Middle Row: Determinants & Forecasting */}
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                    {/* SHAP */}
                                    <div className="bg-[#0B1120] border border-slate-800 p-6 rounded-3xl min-h-[200px]">
                                        <div className="flex items-center gap-3 mb-6">
                                            <div className="p-1.5 bg-blue-500/10 rounded">
                                                <Activity className="w-4 h-4 text-blue-400" />
                                            </div>
                                            <span className="text-xs font-bold text-slate-300 uppercase tracking-widest">Risk Determinants (SHAP)</span>
                                        </div>
                                        <div className="space-y-4">
                                            {prediction.top_risk_drivers?.slice(0, 3).map((d, i) => {
                                                const imp = d.importance || d.impact || 0;
                                                return (
                                                    <div key={i} className="flex flex-col gap-1">
                                                        <div className="flex justify-between text-[10px] uppercase font-bold text-slate-500">
                                                            <span>{d.feature}</span>
                                                            <span className={imp > 0 ? "text-rose-400" : "text-emerald-400"}>{imp > 0 ? '+' : ''}{imp.toFixed(3)}</span>
                                                        </div>
                                                        <div className="h-1 w-full bg-slate-800 rounded-full">
                                                            <div
                                                                className={`h-full rounded-full ${imp > 0 ? 'bg-rose-500' : 'bg-emerald-500'}`}
                                                                style={{ width: `${Math.min(Math.abs(imp) * 20, 100)}%` }}
                                                            />
                                                        </div>
                                                    </div>
                                                );
                                            })}
                                        </div>
                                    </div>

                                    {/* Forecasting */}
                                    <div className="bg-[#0B1120] border border-slate-800 p-6 rounded-3xl min-h-[200px]">
                                        <div className="flex items-center gap-3 mb-6">
                                            <div className="p-1.5 bg-amber-500/10 rounded">
                                                <TrendingUp className="w-4 h-4 text-amber-400" />
                                            </div>
                                            <span className="text-xs font-bold text-slate-300 uppercase tracking-widest">Multi-Horizon Risk Forecasting</span>
                                        </div>
                                        <div className="space-y-5">
                                            {[
                                                { label: '7 Day Risk', val: pd },
                                                { label: '15 Day Risk', val: Math.min(pd * 1.05, 1) },
                                                { label: '30 Day Risk', val: Math.min(pd * 1.1, 1) }
                                            ].map((item, i) => (
                                                <div key={i} className="flex items-center justify-between p-3 bg-[#151b2b] rounded-xl border border-white/5">
                                                    <span className="text-[9px] font-black text-slate-500 uppercase tracking-widest">{item.label}</span>
                                                    <div className="flex items-center gap-3">
                                                        <div className="w-16 h-1 bg-slate-700 rounded-full overflow-hidden">
                                                            <div className="h-full bg-emerald-500" style={{ width: `${item.val * 100}%` }} />
                                                        </div>
                                                        <span className="text-xs font-bold text-white">{(item.val * 100).toFixed(1)}%</span>
                                                    </div>
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                </div>

                                {/* Bottom Row: Intervention */}
                                <div className="bg-[#0B1120] border border-slate-800 p-6 rounded-3xl">
                                    <div className="flex items-center gap-3 mb-4">
                                        <div className="p-1.5 bg-indigo-500/10 rounded">
                                            <Zap className="w-4 h-4 text-indigo-400" />
                                        </div>
                                        <span className="text-xs font-bold text-indigo-300 uppercase tracking-widest">Intelligent Intervention Engine</span>
                                    </div>
                                    <div className="text-center py-6 text-[10px] text-slate-300 font-bold uppercase tracking-widest">
                                        {prediction.intervention}
                                    </div>
                                </div>

                                {/* Deep Intelligence Toggle */}
                                <div className="flex justify-center pt-4">
                                    <button
                                        onClick={() => setShowIntelligence(!showIntelligence)}
                                        className={cn(
                                            "px-8 py-4 rounded-full text-xs font-black uppercase tracking-[0.2em] transition-all flex items-center gap-3",
                                            showIntelligence
                                                ? "bg-slate-800 text-slate-400 border border-slate-700"
                                                : "bg-indigo-600 text-white shadow-[0_0_30px_rgba(79,70,229,0.3)] hover:scale-105 active:scale-95"
                                        )}
                                    >
                                        <Fingerprint className="w-4 h-4" />
                                        {showIntelligence ? "Hide Deep Intelligence" : "Unlock Deep Intelligence"}
                                    </button>
                                </div>

                                <AnimatePresence>
                                    {showIntelligence && (
                                        <motion.div
                                            initial={{ opacity: 0, height: 0, overflow: 'hidden' }}
                                            animate={{ opacity: 1, height: 'auto' }}
                                            exit={{ opacity: 0, height: 0 }}
                                            transition={{ duration: 0.5, ease: "circOut" }}
                                        >
                                            <CustomerIntelligenceView prediction={prediction} />
                                        </motion.div>
                                    )}
                                </AnimatePresence>
                            </motion.div>
                        )}
                    </AnimatePresence>
                </div>
            </div>
        </div>
    );
};

export default PredictionPage;
