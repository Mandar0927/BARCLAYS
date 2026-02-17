
import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Sliders, RefreshCw, Zap } from 'lucide-react';
import { simulateScenario } from '../services/api';

const SimulationPanel = ({ baseFeatures, onSimulationUpdate }) => {
    const [adjustments, setAdjustments] = useState({
        salary_delay_adj: 0, // days
        utilization_adj: 0.0, // ratio addition
        savings_drop_adj: 0.0, // percent drop (0.0 to 1.0)
        income_shock_adj: 0.0 // percent shock (-0.5 to 0.5)
    });

    const [loading, setLoading] = useState(false);

    // Debounce simulation
    useEffect(() => {
        const timer = setTimeout(() => {
            handleSimulate();
        }, 500); // 500ms debounce
        return () => clearTimeout(timer);
    }, [adjustments]);

    const handleChange = (key, value) => {
        setAdjustments(prev => ({
            ...prev,
            [key]: parseFloat(value)
        }));
    };

    const handleSimulate = async () => {
        setLoading(true);
        try {
            const payload = {
                features: baseFeatures || {}, // Use base or empty
                adjustments: adjustments
            };

            const res = await simulateScenario(payload);
            if (res.success) {
                onSimulationUpdate(res.data);
            }
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    return (
        <motion.div
            className="glass-card p-6 border border-white/10 relative overflow-hidden"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
        >
            <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-3">
                    <div className="p-2 bg-indigo-500/20 rounded-lg">
                        <Sliders className="w-5 h-5 text-indigo-400" />
                    </div>
                    <div>
                        <h3 className="text-sm font-bold text-white uppercase tracking-wider">Interactive Risk Simulator</h3>
                        <p className="text-xs text-slate-400">Adjust macroeconomic factors to test resilience</p>
                    </div>
                </div>
                {loading && (
                    <motion.div
                        initial={{ opacity: 0, scale: 0.8 }}
                        animate={{ opacity: 1, scale: 1 }}
                        className="flex items-center gap-2 px-3 py-1 bg-blue-500/10 rounded-full border border-blue-500/20"
                    >
                        <RefreshCw className="w-3 h-3 text-blue-400 animate-spin" />
                        <span className="text-[10px] font-bold text-blue-400 uppercase">Simulating...</span>
                    </motion.div>
                )}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                {/* 1. Salary Delay Slider */}
                <div className="space-y-3">
                    <div className="flex justify-between text-xs font-medium">
                        <span className="text-slate-300">Salary Delay (+Days)</span>
                        <span className="text-indigo-400 font-mono">+{adjustments.salary_delay_adj} days</span>
                    </div>
                    <input
                        type="range" min="0" max="30" step="1"
                        value={adjustments.salary_delay_adj}
                        onChange={(e) => handleChange('salary_delay_adj', e.target.value)}
                        className="w-full accent-indigo-500 h-1.5 bg-slate-700/50 rounded-full cursor-pointer"
                    />
                </div>

                {/* 2. Utilization Slider */}
                <div className="space-y-3">
                    <div className="flex justify-between text-xs font-medium">
                        <span className="text-slate-300">Credit Utilization (+%)</span>
                        <span className="text-indigo-400 font-mono">{Math.round(adjustments.utilization_adj * 100)}%</span>
                    </div>
                    <input
                        type="range" min="0" max="0.5" step="0.05"
                        value={adjustments.utilization_adj}
                        onChange={(e) => handleChange('utilization_adj', e.target.value)}
                        className="w-full accent-indigo-500 h-1.5 bg-slate-700/50 rounded-full cursor-pointer"
                    />
                </div>

                {/* 3. Savings Drop Slider */}
                <div className="space-y-3">
                    <div className="flex justify-between text-xs font-medium">
                        <span className="text-slate-300">Savings Drawdown</span>
                        <span className="text-rose-400 font-mono">{Math.round(adjustments.savings_drop_adj * 100)}%</span>
                    </div>
                    <input
                        type="range" min="0" max="1.0" step="0.1"
                        value={adjustments.savings_drop_adj}
                        onChange={(e) => handleChange('savings_drop_adj', e.target.value)}
                        className="w-full accent-rose-500 h-1.5 bg-slate-700/50 rounded-full cursor-pointer"
                    />
                </div>

                {/* 4. Income Shock Slider */}
                <div className="space-y-3">
                    <div className="flex justify-between text-xs font-medium">
                        <span className="text-slate-300">Income Shock</span>
                        <span className="text-amber-400 font-mono">{Math.round(adjustments.income_shock_adj * 100)}%</span>
                    </div>
                    <input
                        type="range" min="-0.5" max="0.5" step="0.05"
                        value={adjustments.income_shock_adj}
                        onChange={(e) => handleChange('income_shock_adj', e.target.value)}
                        className="w-full accent-amber-500 h-1.5 bg-slate-700/50 rounded-full cursor-pointer"
                    />
                </div>
            </div>

            {/* AI Insight Badge */}
            <div className="mt-6 pt-4 border-t border-white/5 flex items-center justify-between">
                <div className="flex items-center gap-2">
                    <Zap className="w-3 h-3 text-emerald-400" />
                    <span className="text-[10px] text-emerald-400 font-bold uppercase tracking-wider">Ensemble Model Active</span>
                </div>
                <div className="text-[10px] text-slate-500 uppercase tracking-widest">
                    v{Math.random().toFixed(1)}.{Math.floor(Math.random() * 9)} (Live)
                </div>
            </div>
        </motion.div>
    );
};

export default SimulationPanel;
