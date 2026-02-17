import React from 'react';
import FeatureStoreTable from '../components/FeatureStoreTable';

const FeatureStorePage = () => {
    return (
        <div className="space-y-6">
            <div>
                <h1 className="text-2xl font-bold text-white tracking-tight">Feature Store</h1>
                <p className="text-slate-400 text-sm mt-1">Backend preview of engineered features for machine learning models.</p>
            </div>

            <div className="bg-[#0B1120] rounded-2xl border border-slate-800 p-8">
                <FeatureStoreTable />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="bg-slate-900/50 p-6 rounded-2xl border border-slate-800">
                    <h3 className="text-white font-bold mb-2">Model Connectivity</h3>
                    <p className="text-slate-400 text-xs leading-relaxed">
                        These features are directly ingested by the <span className="text-indigo-400">Delinquency XGBoost</span> and <span className="text-emerald-400">Fraud IsolationForest</span> engines. Data is normalized and scaled in real-time during the inference pipeline.
                    </p>
                </div>
                <div className="bg-slate-900/50 p-6 rounded-2xl border border-slate-800">
                    <h3 className="text-white font-bold mb-2">Snapshot Metadata</h3>
                    <div className="flex flex-wrap gap-4 text-[11px] font-mono">
                        <div className="flex flex-col">
                            <span className="text-slate-500 uppercase">Version</span>
                            <span className="text-slate-300">v2.4.0_prod</span>
                        </div>
                        <div className="flex flex-col">
                            <span className="text-slate-500 uppercase">Latency</span>
                            <span className="text-slate-300">12ms</span>
                        </div>
                        <div className="flex flex-col">
                            <span className="text-slate-500 uppercase">Last Sync</span>
                            <span className="text-slate-300">Just Now</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default FeatureStorePage;
