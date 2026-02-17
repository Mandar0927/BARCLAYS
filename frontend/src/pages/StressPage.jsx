import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
    Zap,
    RotateCcw,
    TrendingUp,
    TrendingDown,
    ArrowRight,
    ShieldAlert,
    DollarSign,
    Activity,
    History,
    BarChart3
} from 'lucide-react';
import {
    ResponsiveContainer,
    AreaChart,
    Area,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    BarChart,
    Bar,
    Cell
} from 'recharts';
import { simulateScenario } from '../services/api';
import { predictRisk } from '../services/api';
import { cn } from '../utils/cn';

const SpringCounter = ({ value, prefix = "", suffix = "", decimals = 1 }) => {
    return (
        <motion.span
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ type: "spring", stiffness: 100, damping: 15 }}
            className="tabular-nums font-black"
        >
            {prefix}{parseFloat(value).toFixed(decimals)}{suffix}
        </motion.span>
    );
};

const StressPage = () => {
    const [basePrediction, setBasePrediction] = useState(null);
    const [simPrediction, setSimPrediction] = useState(null);
    const [loading, setLoading] = useState(false);
    const [scenarios, setScenarios] = useState({
        income_change_pct: -20,
        emi_increase_pct: 15,
        interest_rate_change: 1.5
    });

    useEffect(() => {
        const init = async () => {
            setLoading(true);
            const res = await predictRisk({
                customer_id: 12345,
                features: {
                    balance: 15000, income: 55000, credit_used: 10000, monthly_emi: 5000, credit_utilization: 0.4
                }
            });
            if (res.success) setBasePrediction(res.data);
            setLoading(false);
        };
        init();
    }, []);

    const runSimulation = async () => {
        setLoading(true);
        const payload = {
            features: basePrediction?.input_features || {
                balance: 15000, income: 55000, credit_used: 10000, monthly_emi: 5000, credit_utilization: 0.4
            },
            income_change_pct: scenarios.income_change_pct / 100,
            emi_increase_pct: scenarios.emi_increase_pct / 100,
            interest_rate_change: scenarios.interest_rate_change / 100
        };

        const res = await simulateScenario(payload);
        if (res.success) {
            setSimPrediction(res.data);
        } else {
            console.error(res.error);
        }
        setLoading(false);
    };

    const handleSlider = (e) => {
        setScenarios({ ...scenarios, [e.target.name]: parseFloat(e.target.value) });
    };

    const reset = () => {
        setScenarios({ income_change_pct: -20, emi_increase_pct: 15, interest_rate_change: 1.5 });
        setSimPrediction(null);
    };

    const basePD = basePrediction?.risk_scores?.delinquency_score || basePrediction?.overall_risk_score || 0.12;
    const simPD = simPrediction?.overall_risk_score || basePD * 1.5;
    const delta = simPD - basePD;

    const chartData = [
        { name: 'Baseline', value: basePD * 100, color: '#10b981' },
        { name: 'Stressed', value: simPD * 100, color: '#ef4444' },
    ];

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
            y: 0, opacity: 1,
            transition: { type: "spring", stiffness: 100, damping: 20 }
        }
    };

    return (
        <motion.div
            className="space-y-6 pb-12"
            initial="hidden"
            animate="visible"
            variants={containerVariants}
        >
            <motion.div variants={itemVariants}>
                <h2 className="text-3xl font-bold text-white tracking-tight">Economic Stress Simulator</h2>
                <p className="text-slate-400 text-sm mt-1">Simulate portfolio sensitivity to systemic macroeconomic shocks.</p>
            </motion.div>

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
                {/* Controls */}
                <motion.div variants={itemVariants} className="lg:col-span-4 space-y-6">
                    <div className="glass-card p-6 space-y-10 bg-white/[0.02] border border-white/5">
                        <div className="flex justify-between items-center">
                            <h3 className="text-xs font-bold text-slate-300 uppercase tracking-widest flex items-center gap-3">
                                <div className="p-1.5 bg-amber-500/10 rounded-lg">
                                    <Zap className="w-4 h-4 text-amber-500" />
                                </div>
                                Scenario Parameters
                            </h3>
                            <button onClick={reset} className="p-2 hover:bg-white/5 rounded-lg text-slate-500 hover:text-slate-300 transition-all">
                                <RotateCcw className="w-4 h-4" />
                            </button>
                        </div>

                        <div className="space-y-8">
                            {[
                                { name: 'income_change_pct', label: 'Income Shock %', value: scenarios.income_change_pct, min: -50, max: 0, step: 5, color: 'rose', unit: '%' },
                                { name: 'emi_increase_pct', label: 'EMI Inflation %', value: scenarios.emi_increase_pct, min: 0, max: 50, step: 5, color: 'amber', unit: '%' },
                                { name: 'interest_rate_change', label: 'Interbank Rate Hike', value: scenarios.interest_rate_change, min: 0, max: 10, step: 0.5, color: 'indigo', unit: '%' }
                            ].map((slider) => (
                                <div key={slider.name} className="space-y-4">
                                    <div className="flex justify-between text-[10px] font-black uppercase tracking-widest">
                                        <span className="text-slate-500">{slider.label}</span>
                                        <span className={cn(slider.color === 'rose' ? 'text-rose-400' : slider.color === 'amber' ? 'text-amber-400' : 'text-indigo-400')}>
                                            {slider.value > 0 ? '+' : ''}{slider.value}{slider.unit}
                                        </span>
                                    </div>
                                    <input
                                        type="range"
                                        name={slider.name}
                                        min={slider.min}
                                        max={slider.max}
                                        step={slider.step}
                                        value={slider.value}
                                        onChange={handleSlider}
                                        className={cn(
                                            "w-full h-1.5 bg-slate-900 rounded-lg appearance-none cursor-pointer accent-current",
                                            slider.color === 'rose' ? 'text-rose-500' : slider.color === 'amber' ? 'text-amber-500' : 'text-indigo-500'
                                        )}
                                    />
                                </div>
                            ))}
                        </div>

                        <button
                            onClick={runSimulation}
                            disabled={loading}
                            className="w-full bg-indigo-600 hover:bg-indigo-500 disabled:bg-slate-800 disabled:text-slate-600 text-white py-4 rounded-xl font-black text-xs uppercase tracking-[0.2em] transition-all active:scale-95 flex items-center justify-center gap-3 shadow-lg shadow-indigo-600/20 border border-indigo-500/50"
                        >
                            {loading ? (
                                <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                            ) : (
                                <>
                                    <Activity className="w-4 h-4" />
                                    Apply Systemic Shock
                                </>
                            )}
                        </button>
                    </div>

                    <div className="glass-card p-6 bg-white/[0.01] border-dashed border border-white/5">
                        <h4 className="text-[10px] font-bold text-slate-500 uppercase tracking-[0.2em] mb-4">Simulated Entity</h4>
                        <div className="flex items-center gap-4">
                            <div className="w-10 h-10 rounded-xl bg-indigo-500/10 flex items-center justify-center border border-indigo-500/20 text-indigo-400 text-sm font-black shadow-inner">P</div>
                            <div>
                                <p className="text-xs font-black text-slate-200 tracking-tight">Customer_ID: 12345</p>
                                <p className="text-[10px] text-slate-500 font-bold uppercase mt-0.5">Prime Multi-Product Holder</p>
                            </div>
                        </div>
                    </div>
                </motion.div>

                {/* Results */}
                <div className="lg:col-span-8 space-y-6">
                    <motion.div variants={itemVariants} className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div className="glass-card p-8 flex flex-col items-center justify-center text-center space-y-4 bg-white/[0.02] border border-white/5">
                            <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest">Baseline PD</h3>
                            <div className="text-6xl font-black text-white tracking-tighter tabular-nums">
                                <SpringCounter value={basePD * 100} suffix="%" />
                            </div>
                            <p className="text-[10px] font-black text-emerald-500 uppercase tracking-widest px-3 py-1 bg-emerald-500/5 border border-emerald-500/20 rounded-full">LOW RISK BASE</p>
                        </div>

                        <div className={cn(
                            "glass-card p-8 flex flex-col items-center justify-center text-center space-y-4 border-2 transition-all duration-500 bg-white/[0.02]",
                            simPrediction ? 'border-rose-500/20 shadow-2xl shadow-rose-950/20' : 'border-white/5'
                        )}>
                            <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest">Stressed PD</h3>
                            <div className={cn(
                                "text-6xl font-black tracking-tighter transition-all tabular-nums",
                                simPrediction ? 'text-rose-500' : 'text-slate-700'
                            )}>
                                <SpringCounter value={simPD * 100} suffix="%" />
                            </div>
                            <div className={cn(
                                "flex items-center gap-1.5 text-[10px] font-black uppercase tracking-widest",
                                delta > 0 ? 'text-rose-400' : 'text-slate-600'
                            )}>
                                {delta > 0 && <TrendingUp className="w-4 h-4" />}
                                {delta > 0 ? `+${(delta * 100).toFixed(1)}% Variance` : 'Pending Simulation'}
                            </div>
                        </div>
                    </motion.div>

                    <motion.div variants={itemVariants} className="glass-card p-6 bg-white/[0.02] border border-white/5">
                        <div className="flex justify-between items-center mb-10">
                            <h3 className="text-xs font-bold text-slate-300 uppercase tracking-widest flex items-center gap-3">
                                <div className="p-1.5 bg-indigo-500/10 rounded-lg">
                                    <BarChart3 className="w-4 h-4 text-indigo-400" />
                                </div>
                                Comparison Visualizer
                            </h3>
                            <div className="flex gap-6">
                                <div className="flex items-center gap-2">
                                    <div className="w-2.5 h-2.5 rounded-full bg-emerald-500" />
                                    <span className="text-[10px] font-black text-slate-500 uppercase tracking-widest">Current</span>
                                </div>
                                <div className="flex items-center gap-2">
                                    <div className="w-2.5 h-2.5 rounded-full bg-rose-500" />
                                    <span className="text-[10px] font-black text-slate-500 uppercase tracking-widest">Stress</span>
                                </div>
                            </div>
                        </div>

                        <div className="h-[250px]">
                            <ResponsiveContainer width="100%" height="100%">
                                <BarChart data={chartData} layout="vertical" barSize={45}>
                                    <XAxis type="number" hide />
                                    <YAxis dataKey="name" type="category" stroke="#475569" fontSize={10} axisLine={false} tickLine={false} width={80} />
                                    <Tooltip
                                        cursor={{ fill: '#ffffff02' }}
                                        contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #ffffff10', borderRadius: '12px' }}
                                        itemStyle={{ color: '#f8fafc', fontSize: '12px', fontWeight: 'black' }}
                                    />
                                    <Bar dataKey="value" radius={[0, 8, 8, 0]} animationDuration={1500}>
                                        {chartData.map((entry, index) => (
                                            <Cell key={`cell-${index}`} fill={entry.color} />
                                        ))}
                                    </Bar>
                                </BarChart>
                            </ResponsiveContainer>
                        </div>
                    </motion.div>

                    <motion.div variants={itemVariants} className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div className="glass-card p-6 space-y-6 bg-white/[0.02] border border-white/5">
                            <h3 className="text-xs font-bold text-slate-300 uppercase tracking-widest flex items-center gap-3">
                                <div className="p-1.5 bg-rose-500/10 rounded-lg">
                                    <DollarSign className="w-4 h-4 text-rose-400" />
                                </div>
                                Capital Adequacy Impact
                            </h3>
                            <div className="space-y-6">
                                <div className="flex justify-between items-center">
                                    <span className="text-xs font-bold text-slate-500 uppercase tracking-widest">Addl. Provisions Req.</span>
                                    <span className="text-lg font-black text-white tabular-nums">
                                        {simPrediction ? `$${(delta * 100000).toLocaleString()}` : '$0'}
                                    </span>
                                </div>
                                <div className="flex justify-between items-center">
                                    <span className="text-xs font-bold text-slate-500 uppercase tracking-widest">EL Severity</span>
                                    <span className={cn(
                                        "px-4 py-1.5 rounded-full text-[10px] font-black uppercase tracking-widest border transition-all",
                                        delta > 0.05 ? 'bg-rose-500/5 text-rose-500 border-rose-500/20' : 'bg-white/5 text-slate-600 border-white/5'
                                    )}>
                                        {delta > 0.05 ? 'CRITICAL' : 'OPTIMAL'}
                                    </span>
                                </div>
                            </div>
                        </div>

                        <div className="glass-card p-6 bg-white/[0.02] border border-white/5 flex flex-col justify-center items-center text-center group">
                            <ShieldAlert className="w-10 h-10 text-rose-500/30 group-hover:text-rose-500 transition-colors mb-4" />
                            <h4 className="text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Breach Probability</h4>
                            <div className="text-5xl font-black text-white mt-1 tabular-nums">
                                <SpringCounter value={delta * 50} decimals={0} suffix="%" />
                            </div>
                            <p className="text-[10px] text-slate-600 font-bold uppercase mt-2 italic tracking-tight">Under systemic shock scenario</p>
                        </div>
                    </motion.div>
                </div>
            </div>
        </motion.div>
    );
};

export default StressPage;
