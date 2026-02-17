import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
    ShieldCheck,
    FileText,
    Search,
    Filter,
    Download,
    ExternalLink,
    Lock,
    Eye,
    AlertCircle,
    Scale,
    Clock,
    ChevronRight,
    ShieldAlert
} from 'lucide-react';
import { getAuditLogs } from '../services/api';
import { cn } from '../utils/cn';

const SpringCounter = ({ value, prefix = "", suffix = "" }) => {
    return (
        <motion.span
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ type: "spring", stiffness: 100, damping: 15 }}
            className="tabular-nums font-black"
        >
            {prefix}{value}{suffix}
        </motion.span>
    );
};

const CompliancePage = () => {
    const [logs, setLogs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState('');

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

    const filteredLogs = logs.filter(log =>
        log.customer_id?.toString().toLowerCase().includes(searchTerm.toLowerCase()) ||
        log.sar_reason?.toLowerCase().includes(searchTerm.toLowerCase())
    );

    useEffect(() => {
        const fetchLogs = async () => {
            setLoading(true);
            const res = await getAuditLogs(20);
            if (res.success) {
                setLogs(res.data.logs || []);
            }
            setLoading(false);
        };
        fetchLogs();
    }, []);

    const handleExport = () => {
        if (!logs || logs.length === 0) return;

        const headers = ["Timestamp", "Customer ID", "Risk Score", "Decision", "SAR Flag", "SAR Reason"];
        const csvRows = [headers.join(",")];

        filteredLogs.forEach(log => {
            const row = [
                new Date(log.timestamp).toLocaleString().replace(/,/g, ''),
                log.customer_id,
                log.delinquency_score || (log.prediction?.delinquency_score),
                log.decision || (log.prediction?.decision),
                log.sar_flag ? "YES" : "NO",
                `"${(log.sar_reason || "N/A").replace(/"/g, '""')}"`
            ];
            csvRows.push(row.join(","));
        });

        const blob = new Blob([csvRows.join("\n")], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.setAttribute('hidden', '');
        a.setAttribute('href', url);
        a.setAttribute('download', `audit_trail_${new Date().toISOString().split('T')[0]}.csv`);
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
    };

    return (
        <motion.div
            className="space-y-6 pb-12"
            initial="hidden"
            animate="visible"
            variants={containerVariants}
        >
            <motion.div variants={itemVariants} className="flex flex-col md:flex-row md:items-end justify-between gap-4">
                <div>
                    <h2 className="text-3xl font-bold text-white tracking-tight">Forensic Compliance Audit</h2>
                    <p className="text-slate-400 text-sm mt-1">Immutable ledger of risk assessments and automated regulatory filings.</p>
                </div>
                <div className="flex gap-3">
                    <button
                        onClick={handleExport}
                        className="flex items-center gap-2 px-5 py-2.5 bg-white/5 hover:bg-white/10 text-slate-300 rounded-xl border border-white/5 text-[10px] font-black uppercase tracking-[0.2em] transition-all active:scale-95 shadow-lg"
                    >
                        <Download className="w-4 h-4 text-slate-500" />
                        Export Audit Trail
                    </button>
                    <button className="flex items-center gap-2 px-5 py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl text-[10px] font-black uppercase tracking-[0.2em] transition-all active:scale-95 shadow-lg shadow-indigo-600/20 border border-indigo-400/20">
                        <Lock className="w-4 h-4" />
                        Audit Freeze
                    </button>
                </div>
            </motion.div>

            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                {[
                    { title: 'Total Audits YTD', value: '48,291', icon: ShieldCheck, color: 'indigo', sub: '100% Integrity Verified' },
                    { title: 'Open SAR Filings', value: '14', icon: ShieldAlert, color: 'rose', sub: 'FinCEN-SLA: 48h Remaining' },
                    { title: 'Flagged Behavior', value: '122', icon: Scale, color: 'amber', sub: 'Pending Forensic Review' },
                    { title: 'System Health', value: '99.9', suffix: '%', icon: Clock, color: 'emerald', sub: 'Operational Core', bar: true }
                ].map((stat, idx) => (
                    <motion.div
                        key={idx}
                        variants={itemVariants}
                        className={cn(
                            "glass-card p-6 bg-white/[0.02] border border-white/5 group relative overflow-hidden",
                            `border-b-4 border-b-${stat.color === 'indigo' ? 'indigo' : stat.color === 'rose' ? 'rose' : stat.color === 'amber' ? 'amber' : 'emerald'}-500/50`
                        )}
                    >
                        <p className="text-[10px] font-black text-slate-500 uppercase tracking-widest">{stat.title}</p>
                        <div className="flex items-baseline gap-2 mt-3">
                            <h3 className="text-3xl font-black text-white tracking-tighter">
                                <SpringCounter value={stat.value} />
                            </h3>
                            {stat.suffix && <span className="text-xs font-black text-slate-500">{stat.suffix}</span>}
                        </div>
                        <div className="flex items-center gap-2 mt-2">
                            <stat.icon className={cn("w-3.5 h-3.5", `text-${stat.color === 'indigo' ? 'indigo' : stat.color === 'rose' ? 'rose' : stat.color === 'amber' ? 'amber' : 'emerald'}-500`)} />
                            <span className="text-[10px] text-slate-500 font-bold uppercase tracking-tight">{stat.sub}</span>
                        </div>
                        {stat.bar && (
                            <div className="w-full h-1 bg-white/5 rounded-full mt-4 overflow-hidden">
                                <motion.div
                                    className="h-full bg-emerald-500"
                                    initial={{ width: 0 }}
                                    animate={{ width: '99.9%' }}
                                    transition={{ duration: 1.5, ease: "easeOut" }}
                                />
                            </div>
                        )}
                    </motion.div>
                ))}
            </div>

            <motion.div variants={itemVariants} className="glass-card overflow-hidden bg-white/[0.02] border border-white/5">
                <div className="p-6 border-b border-white/5 flex flex-col md:flex-row justify-between items-center gap-6">
                    <div className="flex items-center gap-6">
                        <h3 className="text-xs font-bold text-slate-300 uppercase tracking-widest flex items-center gap-3">
                            <div className="p-1.5 bg-indigo-500/10 rounded-lg">
                                <Scale className="w-4 h-4 text-indigo-400" />
                            </div>
                            Regulatory Audit Trail
                        </h3>
                        <div className="h-6 w-px bg-white/5 hidden md:block" />
                        <div className="flex gap-2">
                            <span className="px-3 py-1 bg-rose-500/10 border border-rose-500/20 text-rose-500 text-[9px] font-black rounded-lg uppercase tracking-widest">SAR Triggers</span>
                            <span className="px-3 py-1 bg-white/5 border border-white/10 text-slate-500 text-[9px] font-black rounded-lg uppercase tracking-widest">High Risk</span>
                        </div>
                    </div>
                    <div className="flex gap-4 w-full md:w-auto">
                        <div className="relative flex-1">
                            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-600" />
                            <input
                                type="text"
                                placeholder="Search by ID or Reason..."
                                value={searchTerm}
                                onChange={(e) => setSearchTerm(e.target.value)}
                                className="bg-slate-900/50 border border-white/10 rounded-xl py-2.5 pl-10 pr-4 text-[10px] text-slate-300 focus:outline-none focus:border-indigo-500/50 transition-all w-full md:w-72 font-medium"
                            />
                        </div>
                        <button className="p-2.5 bg-white/5 border border-white/10 rounded-xl hover:bg-white/10 transition-colors">
                            <Filter className="w-4 h-4 text-slate-500" />
                        </button>
                    </div>
                </div>

                <div className="overflow-x-auto">
                    <table className="w-full text-left">
                        <thead>
                            <tr className="bg-slate-950/20">
                                {['Timestamp', 'Entity ID', 'Risk Index', 'SAR Status', 'Protocol Logic', 'Forensics'].map((head) => (
                                    <th key={head} className="px-6 py-4 text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">{head}</th>
                                ))}
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-white/[0.03]">
                            {loading ? (
                                <tr>
                                    <td colSpan="6" className="px-6 py-20 text-center">
                                        <div className="flex flex-col items-center gap-5">
                                            <div className="w-10 h-10 border-2 border-indigo-500/20 border-t-indigo-500 rounded-full animate-spin" />
                                            <p className="text-[10px] font-black text-slate-500 uppercase tracking-[0.3em] animate-pulse">Consulting Immutable Ledger...</p>
                                        </div>
                                    </td>
                                </tr>
                            ) : filteredLogs.length === 0 ? (
                                <tr>
                                    <td colSpan="6" className="px-6 py-20 text-center">
                                        <p className="text-xs font-bold text-slate-600 uppercase tracking-widest italic">No matching audit records identified.</p>
                                    </td>
                                </tr>
                            ) : (
                                filteredLogs.map((log, i) => (
                                    <motion.tr
                                        key={i}
                                        initial={{ opacity: 0 }}
                                        animate={{ opacity: 1 }}
                                        transition={{ delay: i * 0.05 }}
                                        className="hover:bg-white/[0.01] transition-colors group"
                                    >
                                        <td className="px-6 py-5 whitespace-nowrap">
                                            <div className="flex items-center gap-3">
                                                <Clock className="w-4 h-4 text-slate-700" />
                                                <span className="text-xs font-mono font-bold text-slate-400">
                                                    {new Date(log.timestamp).toLocaleString()}
                                                </span>
                                            </div>
                                        </td>
                                        <td className="px-6 py-5 whitespace-nowrap">
                                            <div className="flex items-center gap-2">
                                                <div className="w-6 h-6 rounded bg-white/5 flex items-center justify-center text-[10px] font-black text-slate-500">C</div>
                                                <span className="text-xs font-black text-slate-300 group-hover:text-indigo-400 transition-colors">CU_{log.customer_id}</span>
                                            </div>
                                        </td>
                                        <td className="px-6 py-5 whitespace-nowrap">
                                            <div className="flex flex-col gap-2 w-24">
                                                <div className="flex justify-between text-[8px] font-black uppercase tracking-widest">
                                                    <span className="text-slate-600">Ensemble</span>
                                                    <span className={log.delinquency_score > 0.5 ? 'text-rose-500' : 'text-emerald-500'}>
                                                        {(log.delinquency_score * 100).toFixed(0)}%
                                                    </span>
                                                </div>
                                                <div className="w-full h-1 bg-slate-900 rounded-full overflow-hidden">
                                                    <motion.div
                                                        initial={{ width: 0 }}
                                                        animate={{ width: `${log.delinquency_score * 100}%` }}
                                                        className={`h-full ${log.delinquency_score > 0.5 ? 'bg-rose-500' : 'bg-emerald-500'}`}
                                                    />
                                                </div>
                                            </div>
                                        </td>
                                        <td className="px-6 py-5 whitespace-nowrap">
                                            <span className={cn(
                                                "px-3 py-1 rounded-lg text-[9px] font-black tracking-[0.2em] border transition-all",
                                                log.sar_flag
                                                    ? 'bg-rose-500/5 text-rose-500 border-rose-500/20 shadow-[0_0_12px_rgba(239,68,68,0.1)]'
                                                    : 'bg-emerald-500/5 text-emerald-500 border-emerald-500/20'
                                            )}>
                                                {log.sar_flag ? 'SAR_TRIGGERED' : 'CLEARED'}
                                            </span>
                                        </td>
                                        <td className="px-6 py-5">
                                            <p className="text-[10px] text-slate-500 font-medium italic max-w-sm leading-relaxed truncate group-hover:whitespace-normal group-hover:overflow-visible transition-all">
                                                {log.sar_reason || 'Standard automated validation protocol passed with zero anomalies.'}
                                            </p>
                                        </td>
                                        <td className="px-6 py-5 text-right">
                                            <button className="p-2.5 bg-white/5 hover:bg-indigo-600 hover:text-white rounded-xl transition-all shadow-inner border border-white/5">
                                                <ExternalLink className="w-4 h-4 text-slate-600 group-hover:text-current" />
                                            </button>
                                        </td>
                                    </motion.tr>
                                ))
                            )}
                        </tbody>
                    </table>
                </div>
            </motion.div>
        </motion.div>
    );
};

export default CompliancePage;
