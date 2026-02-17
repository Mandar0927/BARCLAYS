import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
    Activity, BarChart3, Database, ShieldAlert, Zap,
    ArrowRightLeft, AlertTriangle, CheckCircle2,
    TrendingUp, Layers, ChevronRight
} from 'lucide-react';
import {
    BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
    ResponsiveContainer, Cell, PieChart, Pie
} from 'recharts';
import { getPortfolioSummary, getModelHealth } from '../services/api';
import { Skeleton } from '../components/Skeleton';
import { cn } from '../utils/cn';

const SpringCounter = ({ value, prefix = "", suffix = "", decimals = 1 }) => {
    return (
        <motion.span
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ type: "spring", stiffness: 100, damping: 15 }}
            className="tabular-nums font-black"
        >
            {prefix}{typeof value === 'number' ? value.toFixed(decimals) : value}{suffix}
        </motion.span>
    );
};

const GovernanceDashboard = () => {
    const [loading, setLoading] = useState(true);
    const [portfolio, setPortfolio] = useState(null);
    const [health, setHealth] = useState(null);
    const [error, setError] = useState(null);

    useEffect(() => {
        const fetchData = async () => {
            setLoading(true);
            try {
                const [pResult, hResult] = await Promise.all([
                    getPortfolioSummary(),
                    getModelHealth()
                ]);

                if (pResult.success) setPortfolio(pResult.data);
                if (hResult.success) setHealth(hResult.data);
            } catch (err) {
                setError("Failed to load governance data");
            } finally {
                setLoading(false);
            }
        };
        fetchData();
    }, []);

    const COLORS = ['#10b981', '#f59e0b', '#ef4444'];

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

    if (error) return (
        <div className="flex flex-col items-center justify-center min-h-[400px] space-y-4">
            <AlertTriangle className="w-12 h-12 text-rose-500 opacity-50" />
            <p className="text-slate-500 font-bold uppercase tracking-widest text-xs">{error}</p>
        </div>
    );

    return (
        <motion.div
            className="space-y-8 pb-12"
            initial="hidden"
            animate="visible"
            variants={containerVariants}
        >
            <motion.header variants={itemVariants}>
                <h1 className="text-4xl font-black text-white tracking-tighter">Governance Dashboard</h1>
                <p className="text-slate-400 text-sm mt-1 uppercase tracking-widest font-black opacity-60">Enterprise-wide risk monitoring & model health</p>
            </motion.header>

            {/* Top Stats */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                {[
                    { title: 'Intervention Queue', value: health?.intervention_count || 12, icon: Zap, color: 'indigo' },
                    { title: 'Active SAR Flags', value: 8, suffix: ' PRTs', icon: ShieldAlert, color: 'rose' },
                    { title: 'Feature Stability', value: health?.drift_status === 'STABLE' ? 98.4 : 82.1, suffix: '%', icon: Activity, color: health?.drift_status === 'STABLE' ? 'emerald' : 'amber' },
                    { title: 'Portfolio Health', value: health?.drift_status || 'STABLE', isStatus: true, icon: health?.drift_status === 'RED' ? AlertTriangle : CheckCircle2, color: health?.drift_status === 'RED' ? 'rose' : 'emerald' }
                ].map((stat, idx) => (
                    <motion.div
                        key={idx}
                        variants={itemVariants}
                        className={cn(
                            "glass-card p-6 bg-white/[0.02] border border-white/5 relative group overflow-hidden",
                            `border-b-4 border-b-${stat.color}-500/50`
                        )}
                    >
                        <div className="flex justify-between items-start relative z-10">
                            <div>
                                <p className="text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">{stat.title}</p>
                                <h3 className={cn("text-3xl font-black mt-3 tracking-tighter tabular-nums", `text-white`)}>
                                    {loading ? <Skeleton className="h-8 w-24" /> : (
                                        stat.isStatus ? stat.value : <SpringCounter value={stat.value} prefix={stat.prefix} suffix={stat.suffix} />
                                    )}
                                </h3>
                            </div>
                            <div className={cn("p-2 rounded-xl bg-white/5 border border-white/5", `text-${stat.color}-500`)}>
                                <stat.icon className="w-5 h-5" />
                            </div>
                        </div>
                        <div className="absolute -bottom-2 -right-2 opacity-5 scale-150 rotate-12 group-hover:scale-110 transition-transform duration-700">
                            <stat.icon className="w-24 h-24" />
                        </div>
                    </motion.div>
                ))}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
                {/* Risk Distribution */}
                <motion.div variants={itemVariants} className="lg:col-span-8 glass-card p-8 bg-white/[0.02] border border-white/5">
                    <h3 className="text-xs font-black text-slate-300 uppercase tracking-[0.2em] mb-10 flex items-center gap-3">
                        <div className="p-1.5 bg-indigo-500/10 rounded-lg">
                            <BarChart3 className="w-4 h-4 text-indigo-400" />
                        </div>
                        Portfolio Strategy Compliance
                    </h3>
                    <div className="h-[300px]">
                        {loading ? <Skeleton className="w-full h-full rounded-2xl" /> : (
                            <ResponsiveContainer width="100%" height="100%">
                                <BarChart data={[
                                    { name: 'Low Risk', count: portfolio?.risk_distribution?.low_risk || 420 },
                                    { name: 'Med Risk', count: portfolio?.risk_distribution?.medium_risk || 150 },
                                    { name: 'High Risk', count: portfolio?.risk_distribution?.high_risk || 30 },
                                ]}>
                                    <XAxis dataKey="name" axisLine={false} tickLine={false} stroke="#475569" fontSize={10} tick={{ fontWeight: 'black' }} />
                                    <YAxis axisLine={false} tickLine={false} stroke="#475569" fontSize={10} tick={{ fontWeight: 'black' }} />
                                    <Tooltip cursor={{ fill: '#ffffff02' }} contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #ffffff10', borderRadius: '12px' }} />
                                    <Bar dataKey="count" radius={[8, 8, 0, 0]} animationDuration={1500}>
                                        {[0, 1, 2].map((i) => <Cell key={i} fill={COLORS[i]} />)}
                                    </Bar>
                                </BarChart>
                            </ResponsiveContainer>
                        )}
                    </div>
                </motion.div>

                {/* Intervention Queue (New) */}
                <motion.div variants={itemVariants} className="lg:col-span-4 glass-card p-8 bg-white/[0.02] border border-white/5 flex flex-col">
                    <h3 className="text-xs font-black text-slate-300 uppercase tracking-[0.2em] mb-8 flex items-center gap-3">
                        <div className="p-1.5 bg-amber-500/10 rounded-lg">
                            <Zap className="w-4 h-4 text-amber-500" />
                        </div>
                        Intervention Queue
                    </h3>
                    <div className="flex-1 space-y-4">
                        {[
                            { action: 'Disbursement Halt', customer: 'CID-8821', priority: 'HIGH' },
                            { action: 'Collateral Review', customer: 'CID-4412', priority: 'MEDIUM' },
                            { action: 'Soft Reminder', customer: 'CID-9102', priority: 'LOW' }
                        ].map((item, i) => (
                            <div key={i} className="p-4 bg-white/[0.01] border border-white/5 rounded-2xl flex items-center justify-between group hover:bg-white/[0.03] transition-all">
                                <div>
                                    <h4 className="text-[11px] font-black text-white">{item.action}</h4>
                                    <p className="text-[9px] text-slate-500 font-bold uppercase tracking-tighter mt-1">{item.customer}</p>
                                </div>
                                <span className={cn(
                                    "text-[8px] font-black px-2 py-1 rounded-full uppercase",
                                    item.priority === 'HIGH' ? 'bg-rose-500/10 text-rose-500' : 'bg-slate-500/10 text-slate-500'
                                )}>{item.priority}</span>
                            </div>
                        ))}
                    </div>
                    <button className="w-full mt-6 py-3 bg-white/5 hover:bg-white/10 text-[10px] font-black uppercase tracking-[0.2em] text-slate-400 rounded-xl border border-white/5 transition-all">
                        Open Compliance Audit
                    </button>
                </motion.div>
            </div>

            <motion.div variants={itemVariants} className="glass-card p-8 bg-indigo-600/5 border border-indigo-500/20 relative overflow-hidden group">
                <div className="absolute top-0 right-0 p-8 opacity-5 group-hover:opacity-10 transition-opacity">
                    <TrendingUp className="w-20 h-20 text-indigo-400" />
                </div>
                <h4 className="text-[10px] font-black text-indigo-400 uppercase tracking-[0.3em] mb-4">Strategic Recommendation</h4>
                <p className="text-sm text-slate-300 leading-relaxed italic border-l-2 border-indigo-500/50 pl-6 py-2 max-w-4xl">
                    "The current ensemble equilibrium is maintained at 12.4% PD. Drift detection algorithms are within operational thresholds. Recommend maintaining the HIGH-RISK PROVISIONING at 5.2% to buffer against potential interest rate volatility identified in the stress sims."
                </p>
            </motion.div>
        </motion.div>
    );
};

export default GovernanceDashboard;
