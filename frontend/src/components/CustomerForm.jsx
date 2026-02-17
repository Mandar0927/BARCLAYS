import { useState } from 'react';
import { motion } from 'framer-motion';
import { DollarSign, Briefcase, Activity, CreditCard, Calendar, Hash, Zap, RefreshCw } from 'lucide-react';

const CustomerForm = ({ onSubmit, loading }) => {
    // State for display fields (matching screenshot)
    const [displayData, setDisplayData] = useState({
        customerId: '12345',
        netBalance: '',
        creditUsed: '',
        monthlyIncome: '',
        creditLimit: '',
        totalExpenses: '', // mapped to nothing or just visual?
        monthlyEmi: '',
        delayDays: '',
        creditUtil: '' // Optional override
    });

    const handleChange = (e) => {
        setDisplayData({ ...displayData, [e.target.name]: e.target.value });
    };

    const fillSample = () => {
        setDisplayData({
            customerId: '12345',
            netBalance: '16000',
            creditUsed: '4000',
            monthlyIncome: '389000',
            creditLimit: '78900',
            totalExpenses: '38989',
            monthlyEmi: '5000',
            delayDays: '5',
            creditUtil: '0.9' // Screenshot has 0.9, slightly inconsistent with 4000/78900 but valid as input
        });
    };

    const handleSubmit = (e) => {
        e.preventDefault();

        // Derive backend fields
        // Backend needs: income, savings_balance, monthly_emi, credit_utilization, days_past_due, missed_payments

        let util = parseFloat(displayData.creditUtil);
        if (isNaN(util)) {
            // Try to calculate
            const used = parseFloat(displayData.creditUsed);
            const limit = parseFloat(displayData.creditLimit);
            if (!isNaN(used) && !isNaN(limit) && limit > 0) {
                util = used / limit;
            } else {
                util = 0.3; // Default
            }
        }

        const payload = {
            customer_id: String(displayData.customerId || "UNKNOWN"),
            features: {
                income: parseFloat(displayData.monthlyIncome) || 0,
                savings_balance: parseFloat(displayData.netBalance) || 0,
                monthly_emi: parseFloat(displayData.monthlyEmi) || 0,
                credit_utilization: util,
                days_past_due: parseFloat(displayData.delayDays) || 0,
                credit_limit: parseFloat(displayData.creditLimit) || 0,
                credit_used: parseFloat(displayData.creditUsed) || 0,
                expenses: parseFloat(displayData.totalExpenses) || 0,
                missed_payments: 0
            }
        };

        if (onSubmit) {
            onSubmit(payload);
        }
    };

    const inputContainerClass = "space-y-1.5";
    const labelClass = "text-[10px] font-bold text-slate-500 uppercase tracking-widest pl-1";
    const inputClass = "w-full bg-[#151b2b] border border-slate-700/50 rounded-xl px-4 py-3 text-white placeholder:text-slate-600 focus:outline-none focus:border-indigo-500/50 focus:ring-1 focus:ring-indigo-500/50 transition-all font-mono text-sm";

    return (
        <div className="bg-[#0B1120] border border-slate-800 rounded-3xl p-6 shadow-2xl h-full flex flex-col">
            <div className="flex justify-between items-center mb-6">
                <div className="flex items-center gap-2">
                    <div className="p-2 bg-indigo-500/10 rounded-lg">
                        <Briefcase className="w-4 h-4 text-indigo-400" />
                    </div>
                    <span className="text-xs font-bold text-white uppercase tracking-widest">Input Parameters</span>
                </div>
                <button onClick={fillSample} className="text-[10px] font-bold text-indigo-400 hover:text-indigo-300 flex items-center gap-1">
                    <Zap className="w-3 h-3" /> LOAD SAMPLE
                </button>
            </div>

            <form onSubmit={handleSubmit} className="flex-1 flex flex-col space-y-5">
                {/* Primary ID */}
                <div className={inputContainerClass}>
                    <label className={labelClass}>Primary Identifier *</label>
                    <div className="relative">
                        <Hash className="absolute left-3 top-3 w-4 h-4 text-slate-600" />
                        <input
                            type="text"
                            name="customerId"
                            value={displayData.customerId}
                            onChange={handleChange}
                            className={`${inputClass} pl-10`}
                            placeholder="Customer ID"
                        />
                    </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                    <div className={inputContainerClass}>
                        <label className={labelClass}>Net Balance</label>
                        <input
                            type="number"
                            name="netBalance"
                            value={displayData.netBalance}
                            onChange={handleChange}
                            className={inputClass}
                            placeholder="0"
                        />
                    </div>
                    <div className={inputContainerClass}>
                        <label className={labelClass}>Credit Used</label>
                        <input
                            type="number"
                            name="creditUsed"
                            value={displayData.creditUsed}
                            onChange={handleChange}
                            className={inputClass}
                            placeholder="0"
                        />
                    </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                    <div className={inputContainerClass}>
                        <label className={labelClass}>Monthly Income</label>
                        <input
                            type="number"
                            name="monthlyIncome"
                            value={displayData.monthlyIncome}
                            onChange={handleChange}
                            className={inputClass}
                            placeholder="0"
                        />
                    </div>
                    <div className={inputContainerClass}>
                        <label className={labelClass}>Credit Limit</label>
                        <input
                            type="number"
                            name="creditLimit"
                            value={displayData.creditLimit}
                            onChange={handleChange}
                            className={inputClass}
                            placeholder="0"
                        />
                    </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                    <div className={inputContainerClass}>
                        <label className={labelClass}>Total Expenses</label>
                        <input
                            type="number"
                            name="totalExpenses"
                            value={displayData.totalExpenses}
                            onChange={handleChange}
                            className={inputClass}
                            placeholder="0"
                        />
                    </div>
                    <div className={inputContainerClass}>
                        <label className={labelClass}>Monthly EMI</label>
                        <input
                            type="number"
                            name="monthlyEmi"
                            value={displayData.monthlyEmi}
                            onChange={handleChange}
                            className={inputClass}
                            placeholder="0"
                        />
                    </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                    <div className={inputContainerClass}>
                        <label className={labelClass}>Delay Days</label>
                        <input
                            type="number"
                            name="delayDays"
                            value={displayData.delayDays}
                            onChange={handleChange}
                            className={inputClass}
                            placeholder="0"
                        />
                    </div>
                    <div className={inputContainerClass}>
                        <label className={labelClass}>Credit Util %</label>
                        <input
                            type="number"
                            step="0.01"
                            name="creditUtil"
                            value={displayData.creditUtil}
                            onChange={handleChange}
                            className={inputClass}
                            placeholder="0.0"
                        />
                    </div>
                </div>

                <div className="pt-6 mt-auto flex gap-3">
                    <motion.button
                        whileHover={{ scale: 1.02 }}
                        whileTap={{ scale: 0.98 }}
                        type="submit"
                        disabled={loading}
                        className="flex-1 bg-[#6366f1] hover:bg-[#5558e6] text-white font-bold py-4 rounded-xl transition-all shadow-[0_0_20px_rgba(99,102,241,0.3)] disabled:opacity-50 disabled:cursor-not-allowed flex justify-center items-center gap-2 group"
                    >
                        {loading ? (
                            <Activity className="w-5 h-5 animate-spin" />
                        ) : (
                            <>
                                <Zap className="w-4 h-4 fill-white" />
                                <span className="tracking-widest uppercase text-xs">Predict</span>
                            </>
                        )}
                    </motion.button>
                    <button type="button" className="px-4 py-4 bg-slate-800 rounded-xl hover:bg-slate-700 text-slate-400 transition-colors">
                        <RefreshCw className="w-5 h-5" />
                    </button>
                </div>
            </form>
        </div>
    );
};

export default CustomerForm;
