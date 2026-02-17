import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
    BarChart3,
    FileDown,
    FileText,
    Layout,
    PieChart as PieChartIcon,
    TrendingUp,
    Calendar,
    CheckCircle2,
    Clock,
    Briefcase,
    Layers,
    Search,
    ChevronRight,
    Download
} from 'lucide-react';
import {
    ResponsiveContainer,
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
    LineChart,
    Line,
    Cell,
    PieChart,
    Pie,
    AreaChart,
    Area
} from 'recharts';
import { cn } from '../utils/cn';

const ReportsPage = () => {
    const [loading, setLoading] = useState(false);
    const [selectedReport, setSelectedReport] = useState('portfolio');

    const portfolioHealth = [
        { name: 'Jan', low: 400, med: 240, high: 50 },
        { name: 'Feb', low: 450, med: 210, high: 45 },
        { name: 'Mar', low: 520, med: 180, high: 38 },
        { name: 'Apr', low: 480, med: 190, high: 42 },
        { name: 'May', low: 600, med: 150, high: 30 },
    ];

    const distribution = [
        { name: 'Mortgage', value: 45, color: '#6366f1' },
        { name: 'Personal', value: 30, color: '#3b82f6' },
        { name: 'Auto', value: 15, color: '#10b981' },
        { name: 'CCE', value: 10, color: '#f59e0b' },
    ];

    const reportsList = [
        { id: 'portfolio', title: 'Portfolio Risk Summary', desc: 'Aggregate exposure and default probability breakdown.', icon: Briefcase },
        { id: 'sar', title: 'Regulatory SAR Registry', desc: 'Full audit logs for flagged suspicious activities.', icon: FileText },
        { id: 'stress', title: 'Stress Sensitivity Audit', desc: 'Impact of systemic shocks on capital adequacy.', icon: TrendingUp },
        { id: 'audit', title: 'Forensic Audit History', desc: 'Complete thread of ALL system interactions.', icon: Clock },
    ];

    const handleExport = (type) => {
        setLoading(true);
        setTimeout(() => {
            setLoading(false);
        }, 1500);
    };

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
            <motion.div variants={itemVariants} className="flex justify-between items-end">
                <div>
                    <h2 className="text-3xl font-bold text-white tracking-tight">Intelligence Reporting Terminal</h2>
                    <p className="text-slate-400 text-sm mt-1">Generate executive risk summaries and regulatory audit documentation.</p>
                </div>
                <div className="flex gap-2 p-1 bg-slate-900 rounded-xl border border-white/5 shadow-inner">
                    <button className="px-4 py-2 bg-indigo-600 text-white rounded-lg text-[10px] font-black uppercase tracking-[0.2em] shadow-lg shadow-indigo-600/20 transition-all">Export Workspace</button>
                    <button className="px-4 py-2 text-slate-500 hover:text-slate-300 rounded-lg text-[10px] font-black uppercase tracking-[0.2em] transition-all">Schedule</button>
                </div>
            </motion.div>

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
                <motion.div variants={itemVariants} className="lg:col-span-4 space-y-6">
                    <div className="glass-card overflow-hidden bg-white/[0.02] border border-white/5">
                        <div className="p-4 bg-white/5 border-b border-white/5">
                            <h3 className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Report Catalog</h3>
                        </div>
                        <div className="p-2 space-y-2">
                            {reportsList.map((repo) => (
                                <button
                                    key={repo.id}
                                    onClick={() => setSelectedReport(repo.id)}
                                    className={cn(
                                        "w-full text-left p-4 rounded-xl transition-all flex gap-4 group",
                                        selectedReport === repo.id
                                            ? "bg-indigo-600/10 border border-indigo-500/20 shadow-lg shadow-indigo-500/5"
                                            : "hover:bg-white/[0.03] border border-transparent"
                                    )}
                                >
                                    <div className={cn(
                                        "w-10 h-10 rounded-xl flex items-center justify-center border transition-all",
                                        selectedReport === repo.id
                                            ? "bg-indigo-600 border-indigo-400 text-white shadow-lg shadow-indigo-600/20 scale-110"
                                            : "bg-white/5 border-white/5 text-slate-500 group-hover:text-slate-300"
                                    )}>
                                        <repo.icon className="w-5 h-5" />
                                    </div>
                                    <div className="flex-1">
                                        <h4 className={cn(
                                            "text-xs font-black uppercase tracking-tight",
                                            selectedReport === repo.id ? 'text-indigo-400 font-black' : 'text-slate-200'
                                        )}>{repo.title}</h4>
                                        <p className="text-[10px] text-slate-500 mt-1 leading-snug font-medium italic">{repo.desc}</p>
                                    </div>
                                    <ChevronRight className={cn(
                                        "w-4 h-4 self-center transition-all",
                                        selectedReport === repo.id ? 'text-indigo-400 translate-x-1' : 'text-slate-700 opacity-0 group-hover:opacity-100'
                                    )} />
                                </button>
                            ))}
                        </div>
                    </div>

                    <div className="glass-card p-6 border-dashed border-2 border-white/5 bg-white/[0.01] flex flex-col items-center justify-center text-center space-y-5">
                        <div className="w-14 h-14 bg-indigo-500/10 rounded-full flex items-center justify-center border border-indigo-500/20 shadow-inner">
                            <Calendar className="w-6 h-6 text-indigo-400" />
                        </div>
                        <div>
                            <h4 className="text-xs font-black text-slate-300 uppercase tracking-widest">Quarterly Risk Review</h4>
                            <p className="text-[10px] text-slate-500 mt-2 font-medium">Due in 14 days. Ensure all SAR flags from Q1 are remediated within the forensic tunnel.</p>
                        </div>
                        <button className="text-[10px] font-black text-indigo-400 uppercase tracking-[0.2em] hover:text-indigo-300 transition-colors">Mark as Prepared</button>
                    </div>
                </motion.div>

                <motion.div variants={itemVariants} className="lg:col-span-8 space-y-6">
                    <div className="glass-card p-6 bg-white/[0.02] border border-white/5">
                        <div className="flex flex-col md:flex-row justify-between items-center mb-10 gap-6">
                            <div className="flex items-center gap-4">
                                <div className="p-2.5 bg-emerald-500/10 rounded-xl border border-emerald-500/20 text-emerald-500 shadow-inner">
                                    <CheckCircle2 className="w-5 h-5" />
                                </div>
                                <div>
                                    <h3 className="text-xs font-black text-slate-200 uppercase tracking-widest">Preview: {reportsList.find(r => r.id === selectedReport)?.title}</h3>
                                    <p className="text-[10px] text-slate-500 mt-1 uppercase tracking-[0.2em] font-black opacity-60">Engine v1.3.0 | Ref: {selectedReport.toUpperCase()}-STABLE</p>
                                </div>
                            </div>
                            <div className="flex gap-3">
                                <button
                                    onClick={() => handleExport('pdf')}
                                    disabled={loading}
                                    className="px-5 py-2.5 bg-white/5 hover:bg-white/10 text-slate-300 border border-white/5 rounded-xl text-[10px] font-black uppercase tracking-[0.2em] flex items-center gap-3 transition-all active:scale-95"
                                >
                                    {loading ? <div className="w-3.5 h-3.5 border-2 border-slate-500 border-t-slate-200 rounded-full animate-spin" /> : <FileDown className="w-4 h-4 text-slate-500" />}
                                    Export PDF
                                </button>
                                <button
                                    onClick={() => handleExport('csv')}
                                    disabled={loading}
                                    className="px-5 py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl text-[10px] font-black uppercase tracking-[0.2em] flex items-center gap-3 transition-all active:scale-95 shadow-lg shadow-indigo-600/20 border border-indigo-400/20"
                                >
                                    {loading ? <div className="w-3.5 h-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin" /> : <Download className="w-4 h-4" />}
                                    Raw Dataset
                                </button>
                            </div>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-10">
                            <div className="space-y-6">
                                <h4 className="text-[10px] font-black text-slate-500 uppercase tracking-widest flex items-center gap-3">
                                    <div className="w-1.5 h-1.5 rounded-full bg-indigo-500" />
                                    Portfolio Trajectory
                                </h4>
                                <div className="h-[220px]">
                                    <ResponsiveContainer width="100%" height="100%">
                                        <AreaChart data={portfolioHealth}>
                                            <defs>
                                                <linearGradient id="colorLow" x1="0" y1="0" x2="0" y2="1">
                                                    <stop offset="5%" stopColor="#10b981" stopOpacity={0.1} />
                                                    <stop offset="95%" stopColor="#10b981" stopOpacity={0} />
                                                </linearGradient>
                                            </defs>
                                            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#ffffff05" />
                                            <XAxis dataKey="name" stroke="#475569" fontSize={10} axisLine={false} tickLine={false} />
                                            <YAxis stroke="#475569" fontSize={10} axisLine={false} tickLine={false} />
                                            <Tooltip
                                                contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #ffffff10', borderRadius: '12px' }}
                                                itemStyle={{ fontSize: '12px', fontWeight: 'bold' }}
                                            />
                                            <Area type="monotone" dataKey="low" stroke="#10b981" strokeWidth={3} fillOpacity={1} fill="url(#colorLow)" />
                                            <Line type="monotone" dataKey="med" stroke="#f59e0b" strokeWidth={2} dot={false} strokeDasharray="5 5" />
                                            <Line type="monotone" dataKey="high" stroke="#ef4444" strokeWidth={2} dot={false} strokeDasharray="5 5" />
                                        </AreaChart>
                                    </ResponsiveContainer>
                                </div>
                            </div>

                            <div className="space-y-6">
                                <h4 className="text-[10px] font-black text-slate-500 uppercase tracking-widest flex items-center gap-3">
                                    <div className="w-1.5 h-1.5 rounded-full bg-amber-500" />
                                    Asset Concentration
                                </h4>
                                <div className="h-[220px] flex items-center relative">
                                    <ResponsiveContainer width="100%" height="100%">
                                        <PieChart>
                                            <Pie
                                                data={distribution}
                                                cx="50%"
                                                cy="50%"
                                                innerRadius={60}
                                                outerRadius={85}
                                                paddingAngle={8}
                                                dataKey="value"
                                                stroke="none"
                                            >
                                                {distribution.map((entry, index) => (
                                                    <Cell key={`cell-${index}`} fill={entry.color} />
                                                ))}
                                            </Pie>
                                            <Tooltip contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #ffffff10', borderRadius: '12px' }} />
                                        </PieChart>
                                    </ResponsiveContainer>
                                    <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
                                        <span className="text-xl font-black text-white">45%</span>
                                        <span className="text-[8px] font-black text-slate-500 uppercase tracking-widest">Lead Asset</span>
                                    </div>
                                    <div className="space-y-3 pl-4">
                                        {distribution.map((d, i) => (
                                            <div key={i} className="flex items-center gap-3 group">
                                                <div className="w-2 h-2 rounded-full shadow-[0_0_8px_rgba(255,255,255,0.1)]" style={{ backgroundColor: d.color }} />
                                                <span className="text-[9px] font-black text-slate-500 uppercase tracking-widest group-hover:text-slate-300 transition-colors">{d.name}</span>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            </div>
                        </div>

                        <div className="mt-12 p-8 bg-white/[0.01] rounded-[2rem] border border-white/5 relative overflow-hidden group">
                            <div className="absolute top-0 right-0 p-6 opacity-5 group-hover:opacity-10 transition-opacity">
                                <FileText className="w-16 h-16 text-indigo-400" />
                            </div>
                            <h4 className="text-[10px] font-black text-indigo-400 uppercase tracking-[0.3em] mb-4">Executive Insight</h4>
                            <p className="text-xs text-slate-400 leading-relaxed italic border-l-2 border-indigo-500/50 pl-6 py-1">
                                "Average portfolio risk has stabilized at 12.4%. Mortgage concentration remains high, but delinquency velocity in the personal loan segment has decreased by 400bps year-over-year. Stress tests indicate capital resilience under -20% income shocks."
                            </p>
                        </div>
                    </div>
                </motion.div>
            </div>
        </motion.div>
    );
};

export default ReportsPage;
