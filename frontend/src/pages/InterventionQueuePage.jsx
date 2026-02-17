import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
    Activity,
    ShieldAlert,
    Search,
    Filter,
    ArrowUpRight,
    Users,
    Clock,
    CheckCircle2,
    AlertCircle,
    MoreVertical,
    Download
} from 'lucide-react';
import { cn } from '../utils/cn';

const InterventionQueuePage = () => {
    const [selectedItems, setSelectedItems] = useState([]);
    const [filter, setFilter] = useState('ALL');

    const queueData = [
        { id: 'IQ-901', name: 'James Wilson', risk: 88, driver: 'Utilization Peak', action: 'Direct Outreach', status: 'PENDING', agent: 'Agent-42', priority: 'CRITICAL' },
        { id: 'IQ-902', name: 'Maria Garcia', risk: 72, driver: 'Salary Delay', action: 'Credit Limit Lock', status: 'IN_REVIEW', agent: 'Agent-07', priority: 'HIGH' },
        { id: 'IQ-903', name: 'Robert Chen', risk: 45, driver: 'Spending Spurt', action: 'Soft Warning', status: 'RESOLVED', agent: 'Agent-15', priority: 'MEDIUM' },
        { id: 'IQ-904', name: 'Sarah Miller', risk: 94, driver: 'SAR Trigger', action: 'Immediate Freeze', status: 'PENDING', agent: 'Agent-42', priority: 'CRITICAL' },
        { id: 'IQ-905', name: 'David Brown', risk: 68, driver: 'History Gap', action: 'Profile Review', status: 'PENDING', agent: 'Agent-23', priority: 'HIGH' },
    ];

    const toggleSelect = (id) => {
        setSelectedItems(prev =>
            prev.includes(id) ? prev.filter(i => i !== id) : [...prev, id]
        );
    };

    const getPriorityStyle = (priority) => {
        switch (priority) {
            case 'CRITICAL': return 'bg-rose-500/10 text-rose-400 border-rose-500/20';
            case 'HIGH': return 'bg-amber-500/10 text-amber-400 border-amber-500/20';
            case 'MEDIUM': return 'bg-blue-500/10 text-blue-400 border-blue-500/20';
            default: return 'bg-slate-500/10 text-slate-400 border-slate-500/20';
        }
    };

    return (
        <div className="space-y-8 pb-12 animate-fadeIn">
            {/* Header */}
            <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
                <div>
                    <div className="flex items-center gap-2 mb-2">
                        <Activity className="w-4 h-4 text-rose-500" />
                        <span className="text-[10px] font-black text-rose-400 uppercase tracking-widest">Operational Intelligence</span>
                    </div>
                    <h2 className="text-4xl font-bold text-white tracking-tight leading-none">Intervention Queue</h2>
                    <p className="text-slate-400 text-sm mt-2">Real-time risk mitigation and regulatory compliance workstation.</p>
                </div>
                <div className="flex items-center gap-3">
                    <button className="flex items-center gap-2 px-4 py-2 bg-slate-900 border border-white/5 text-slate-300 rounded-xl hover:bg-slate-800 transition-all font-bold text-xs uppercase tracking-widest">
                        <Download className="w-4 h-4" /> Bulk Export
                    </button>
                    <button className="btn-premium flex items-center gap-2">
                        <CheckCircle2 className="w-4 h-4" /> Resolve Batch
                    </button>
                </div>
            </div>

            {/* Controls */}
            <div className="glass-card p-4 flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div className="flex items-center gap-2">
                    {['ALL', 'CRITICAL', 'HIGH', 'PENDING'].map(f => (
                        <button
                            key={f}
                            onClick={() => setFilter(f)}
                            className={cn(
                                "px-4 py-1.5 rounded-lg text-[10px] font-black uppercase tracking-widest transition-all",
                                filter === f ? "bg-blue-600 text-white shadow-lg shadow-blue-500/20" : "bg-slate-900 text-slate-500 hover:text-slate-300"
                            )}
                        >
                            {f}
                        </button>
                    ))}
                </div>
                <div className="relative">
                    <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
                    <input
                        type="text"
                        placeholder="SEARCH QUEUE..."
                        className="bg-slate-900 border border-white/5 rounded-xl pl-10 pr-4 py-2 text-xs font-bold text-white placeholder:text-slate-600 focus:outline-none focus:border-blue-500/50 transition-all w-full md:w-64"
                    />
                </div>
            </div>

            {/* Table */}
            <div className="glass-card overflow-hidden">
                <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse">
                        <thead>
                            <tr className="bg-slate-900/50 border-b border-white/5">
                                <th className="px-8 py-5">
                                    <input
                                        type="checkbox"
                                        className="w-4 h-4 rounded border-slate-700 bg-slate-900 text-blue-600 focus:ring-blue-500 focus:ring-offset-slate-900"
                                        onChange={(e) => setSelectedItems(e.target.checked ? queueData.map(i => i.id) : [])}
                                    />
                                </th>
                                <th className="px-8 py-5 text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Customer</th>
                                <th className="px-8 py-5 text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Risk Status</th>
                                <th className="px-8 py-5 text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Primary Driver</th>
                                <th className="px-8 py-5 text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Recommended Action</th>
                                <th className="px-8 py-5 text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Agent</th>
                                <th className="px-8 py-5 text-[10px] font-black text-slate-500 uppercase tracking-[0.2em] text-right">Actions</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-white/5">
                            {queueData.map((item) => (
                                <tr
                                    key={item.id}
                                    className={cn(
                                        "hover:bg-white/[0.02] transition-colors group relative",
                                        selectedItems.includes(item.id) && "bg-blue-500/[0.03]"
                                    )}
                                >
                                    <td className="px-8 py-6">
                                        <input
                                            type="checkbox"
                                            checked={selectedItems.includes(item.id)}
                                            className="w-4 h-4 rounded border-slate-700 bg-slate-900 text-blue-600 focus:ring-blue-500 focus:ring-offset-slate-900"
                                            onChange={() => toggleSelect(item.id)}
                                        />
                                    </td>
                                    <td className="px-8 py-6">
                                        <div className="flex items-center gap-3">
                                            <div className="w-10 h-10 rounded-full bg-slate-800 flex items-center justify-center font-bold text-blue-400 border border-white/5">
                                                {item.name.split(' ').map(n => n[0]).join('')}
                                            </div>
                                            <div>
                                                <p className="text-sm font-bold text-white">{item.name}</p>
                                                <p className="text-[10px] text-slate-600 font-bold tracking-widest">{item.id}</p>
                                            </div>
                                        </div>
                                    </td>
                                    <td className="px-8 py-6">
                                        <div className={cn("inline-flex items-center gap-2 px-3 py-1 rounded-full border text-[10px] font-black tracking-widest", getPriorityStyle(item.priority))}>
                                            <div className={cn("w-1.5 h-1.5 rounded-full", item.priority === 'CRITICAL' ? 'bg-rose-500 animate-pulse' : 'bg-current')} />
                                            {item.priority} : {item.risk}%
                                        </div>
                                    </td>
                                    <td className="px-8 py-6">
                                        <div className="flex items-center gap-2">
                                            <AlertCircle className="w-4 h-4 text-slate-600" />
                                            <span className="text-[10px] font-black text-slate-400 uppercase tracking-widest">{item.driver}</span>
                                        </div>
                                    </td>
                                    <td className="px-8 py-6">
                                        <span className="text-[10px] font-bold text-white uppercase tracking-widest bg-slate-900 px-3 py-1.5 rounded-lg border border-white/5">
                                            {item.action}
                                        </span>
                                    </td>
                                    <td className="px-8 py-6">
                                        <div className="flex items-center gap-2 text-slate-500">
                                            <Users className="w-4 h-4" />
                                            <span className="text-[10px] font-bold uppercase tracking-widest">{item.agent}</span>
                                        </div>
                                    </td>
                                    <td className="px-8 py-6 text-right">
                                        <div className="flex items-center justify-end gap-2">
                                            <button className="p-2 hover:bg-white/5 rounded-lg transition-all group-hover:bg-blue-500/10">
                                                <ArrowUpRight className="w-4 h-4 text-blue-500" />
                                            </button>
                                            <button className="p-2 hover:bg-white/5 rounded-lg">
                                                <MoreVertical className="w-4 h-4 text-slate-600" />
                                            </button>
                                        </div>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>

            {/* Footer / Summary */}
            <div className="flex flex-col md:flex-row items-center justify-between gap-6 px-4">
                <div className="grid grid-cols-3 gap-8">
                    <div className="flex flex-col">
                        <span className="text-[9px] font-black text-slate-600 uppercase tracking-[0.3em] mb-1">Queue Health</span>
                        <span className="text-xs font-bold text-emerald-400 uppercase tracking-widest">Optimized</span>
                    </div>
                    <div className="flex flex-col">
                        <span className="text-[9px] font-black text-slate-600 uppercase tracking-[0.3em] mb-1">Avg Resolution</span>
                        <span className="text-xs font-bold text-white uppercase tracking-widest">4.2 Hours</span>
                    </div>
                    <div className="flex flex-col">
                        <span className="text-[9px] font-black text-slate-600 uppercase tracking-[0.3em] mb-1">Backlog</span>
                        <span className="text-xs font-bold text-rose-400 uppercase tracking-widest">+12 Cases</span>
                    </div>
                </div>
                <div className="flex items-center gap-2">
                    <button className="px-4 py-2 bg-slate-900 border border-white/5 rounded-xl text-[10px] font-bold text-slate-500 opacity-50 cursor-not-allowed uppercase tracking-widest">PREVIOUS</button>
                    <button className="px-4 py-2 bg-slate-900 border border-white/5 rounded-xl text-[10px] font-bold text-blue-400 hover:bg-slate-800 transition-all uppercase tracking-widest shadow-xl">NEXT PAGE</button>
                </div>
            </div>
        </div>
    );
};

export default InterventionQueuePage;
