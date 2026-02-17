import React from 'react';

const FeatureStoreTable = () => {
    const columns = [
        'customer_id', 'salary_delay_days', 'savings_drawdown_rate',
        'credit_utilization_slope', 'emi_to_income_ratio', 'cashflow_volatility_index',
        'minimum_payment_ratio', 'spending_entropy', 'income_variance',
        'days_since_last_salary', 'behavioral_risk_score', 'target_label'
    ];

    const data = [
        {
            customer_id: 'C-882194',
            salary_delay_days: 0,
            savings_drawdown_rate: 0.12,
            credit_utilization_slope: -0.05,
            emi_to_income_ratio: 0.28,
            cashflow_volatility_index: 0.15,
            minimum_payment_ratio: 0.98,
            spending_entropy: 0.45,
            income_variance: 540.20,
            days_since_last_salary: 12,
            behavioral_risk_score: 0.21,
            target_label: 0
        },
        {
            customer_id: 'C-771023',
            salary_delay_days: 4,
            savings_drawdown_rate: 0.68,
            credit_utilization_slope: 0.11,
            emi_to_income_ratio: 0.42,
            cashflow_volatility_index: 0.72,
            minimum_payment_ratio: 0.35,
            spending_entropy: 0.89,
            income_variance: 1280.45,
            days_since_last_salary: 28,
            behavioral_risk_score: 0.76,
            target_label: 1
        },
        {
            customer_id: 'C-993210',
            salary_delay_days: 1,
            savings_drawdown_rate: 0.25,
            credit_utilization_slope: 0.02,
            emi_to_income_ratio: 0.31,
            cashflow_volatility_index: 0.28,
            minimum_payment_ratio: 0.92,
            spending_entropy: 0.52,
            income_variance: 610.15,
            days_since_last_salary: 15,
            behavioral_risk_score: 0.34,
            target_label: 0
        },
        {
            customer_id: 'C-120934',
            salary_delay_days: 0,
            savings_drawdown_rate: 0.08,
            credit_utilization_slope: -0.02,
            emi_to_income_ratio: 0.15,
            cashflow_volatility_index: 0.09,
            minimum_payment_ratio: 1.00,
            spending_entropy: 0.38,
            income_variance: 210.50,
            days_since_last_salary: 5,
            behavioral_risk_score: 0.12,
            target_label: 0
        },
        {
            customer_id: 'C-445891',
            salary_delay_days: 12,
            savings_drawdown_rate: 0.81,
            credit_utilization_slope: 0.24,
            emi_to_income_ratio: 0.55,
            cashflow_volatility_index: 0.88,
            minimum_payment_ratio: 0.12,
            spending_entropy: 0.94,
            income_variance: 2450.00,
            days_since_last_salary: 42,
            behavioral_risk_score: 0.91,
            target_label: 1
        }
    ];

    return (
        <div className="flex flex-col items-center justify-center p-8 bg-[#0B1120] min-h-[400px]">
            <div className="w-full max-w-6xl">
                <label className="block text-[10px] text-slate-500 font-mono font-bold uppercase tracking-[0.2em] mb-3 ml-1">
                    Engineered Feature Store Snapshot
                </label>

                <div className="rounded-xl border border-[#7C3AED]/30 overflow-hidden bg-[#0F172A] shadow-2xl">
                    <div className="overflow-x-auto">
                        <table className="w-full text-left border-collapse">
                            <thead>
                                <tr className="bg-[#1E3A8A]">
                                    {columns.map((col) => (
                                        <th key={col} className="px-4 py-3 text-[11px] font-bold text-white uppercase tracking-wider border-r border-slate-700/50 last:border-0">
                                            {col.replace(/_/g, ' ')}
                                        </th>
                                    ))}
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-800/50">
                                {data.map((row, idx) => (
                                    <tr key={idx} className="hover:bg-slate-800/30 transition-colors">
                                        {columns.map((col) => (
                                            <td key={col} className="px-4 py-3 text-[12px] font-medium text-slate-300 border-r border-slate-800/50 last:border-0 font-mono">
                                                {typeof row[col] === 'number' && !Number.isInteger(row[col]) ? row[col].toFixed(2) : row[col]}
                                            </td>
                                        ))}
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default FeatureStoreTable;
