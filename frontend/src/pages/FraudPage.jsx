import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
    ShieldAlert,
    ShieldX,
    Search,
    Fingerprint,
    Zap,
    Clock,
    Globe,
    MoreVertical,
    AlertTriangle,
    CheckCircle2,
    XCircle,
    Activity,
    ChevronRight,
    SearchX
} from 'lucide-react';
import {
    ResponsiveContainer,
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    AreaChart,
    Area,
    PieChart,
    Pie,
    Cell
} from 'recharts';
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

const FraudPage = () => {
    const [activeTab, setActiveTab] = useState('realtime');
    const [searchQuery, setSearchQuery] = useState('');

    const anomalyData = [
        { time: '09:00', score: 12, baseline: 10 },
        { time: '10:00', score: 15, baseline: 11 },
        { time: '11:00', score: 85, baseline: 12 }, // SPIKE
        { time: '12:00', score: 45, baseline: 10 },
        { time: '13:00', score: 22, baseline: 11 },
        { time: '14:00', score: 18, baseline: 12 },
    ];

    const categories = [
        { name: 'Identity Theft', value: 35, color: '#6366f1' },
        { name: 'Wire Fraud', value: 45, color: '#ef4444' },
        { name: 'Account Takeover', value: 20, color: '#f59e0b' },
    ];

    const recentEvents = [
        { id: 'SAR-294', type: 'Velocity Spike', user: 'CU_82931', score: 92, status: 'FLAGGED', time: '2m ago' },
        { id: 'SAR-293', type: 'Geo-Anomaly', user: 'CU_11029', score: 78, status: 'UNDER REVIEW', time: '14m ago' },
        { id: 'SAR-292', type: 'Struct. Pattern', user: 'CU_98212', score: 45, status: 'CLEARED', time: '1h ago' },
        { id: 'SAR-291', type: 'High Value Tx', user: 'CU_44102', score: 88, status: 'SAR FILED', time: '3h ago' },
    ];

    const containerVariants = {
        hidden: { opacity: 0 },
        visible: {
            opacity: 1,
            transition: {
                staggerChildren: 0.1
            }
        }
    };

    const itemVariants = {
        hidden: { y: 20, opacity: 0 },
        visible: {
            y: 0,
            opacity: 1,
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
            <motion.div variants={itemVariants} className="flex flex-col md:flex-row md:items-end justify-between gap-4">
                <div>
                    <h2 className="text-3xl font-bold text-white tracking-tight">Fraud Surveillance Terminal</h2>
                    <p className="text-slate-400 text-sm mt-1">Real-time isolation of suspicious transaction patterns and behavioral drifts.</p>
                </div>
                <div className="flex bg-slate-900 p-1 rounded-xl border border-white/5 shadow-inner">
                    {['realtime', 'analytics'].map((tab) => (
                        <button
                            key={tab}
                            onClick={() => setActiveTab(tab)}
                            className={cn(
                                "px-6 py-2 rounded-lg text-[10px] font-black uppercase tracking-[0.2em] transition-all duration-300",
                                activeTab === tab
                                    ? "bg-indigo-600 text-white shadow-lg shadow-indigo-600/20"
                                    : "text-slate-500 hover:text-slate-300"
                            )}
                        >
                            {tab === 'realtime' ? 'Real-time Feed' : 'Macro Analytics'}
                        </button>
                    ))}
                </div>
            </motion.div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                {/* KPI Cards */}
                {[
                    { title: 'Active SAR Warnings', value: '12', sub: '+4 since last hour', icon: ShieldAlert, color: 'rose' },
                    { title: 'Global Anomaly Index', value: '14.2', sub: 'Normal Operating Range', icon: Fingerprint, color: 'indigo' },
                    { title: 'Avg Pulse Velocity', value: '484', suffix: 'tx/min', sub: 'Baseline: 472 tx/min', icon: Zap, color: 'amber' }
                ].map((kpi, idx) => (
                    <motion.div
                        key={idx}
                        variants={itemVariants}
                        className={cn(
                            "glass-card p-6 border border-white/5 bg-white/[0.02] relative overflow-hidden group",
                            kpi.color === 'rose' ? 'border-l-4 border-l-rose-500/50' : kpi.color === 'indigo' ? 'border-l-4 border-l-indigo-500/50' : 'border-l-4 border-l-amber-500/50'
                        )}
                    >
                        <div className="absolute top-0 right-0 p-4 opacity-5 group-hover:opacity-10 transition-opacity">
                            <kpi.icon className={cn("w-16 h-16", kpi.color === 'rose' ? 'text-rose-500' : kpi.color === 'indigo' ? 'text-indigo-500' : 'text-amber-500')} />
                        </div>
                        <p className="text-[10px] font-black text-slate-500 uppercase tracking-widest">{kpi.title}</p>
                        <div className="flex items-baseline gap-2 mt-2">
                            <h3 className="text-4xl font-black text-white tracking-tighter">
                                <SpringCounter value={kpi.value} />
                            </h3>
                            {kpi.suffix && <span className="text-xs text-slate-500 font-bold uppercase">{kpi.suffix}</span>}
                        </div>
                        <p className={cn(
                            "text-[10px] font-bold mt-1",
                            kpi.color === 'rose' ? 'text-rose-400' : kpi.color === 'indigo' ? 'text-emerald-400' : 'text-slate-500'
                        )}>
                            {kpi.sub}
                        </p>
                    </motion.div>
                ))}
            </div>

            <AnimatePresence mode="wait">
                {activeTab === 'realtime' ? (
                    <motion.div
                        key="realtime"
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: -10 }}
                        className="grid grid-cols-1 lg:grid-cols-12 gap-6"
                    >
                        {/* Activity Feed */}
                        <div className="lg:col-span-12 glass-card overflow-hidden bg-white/[0.02] border border-white/5">
                            <div className="p-6 border-b border-white/5 flex flex-col md:flex-row justify-between items-center gap-4">
                                <h3 className="text-xs font-bold text-slate-300 uppercase tracking-widest flex items-center gap-2">
                                    <Clock className="w-4 h-4 text-slate-500" />
                                    Active Surveillance Feed
                                </h3>
                                <div className="relative w-full md:w-64">
                                    <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-slate-500" />
                                    <input
                                        type="text"
                                        placeholder="Filter by Trace ID..."
                                        value={searchQuery}
                                        onChange={(e) => setSearchQuery(e.target.value)}
                                        className="bg-slate-900/50 border border-white/10 rounded-xl py-2 pl-9 pr-4 text-[10px] text-slate-300 focus:outline-none focus:border-indigo-500/50 transition-all w-full font-medium"
                                    />
                                </div>
                            </div>
                            <div className="overflow-x-auto">
                                <table className="w-full text-left">
                                    <thead>
                                        <tr className="bg-slate-950/20">
                                            {['Protocol Ref', 'Threat Type', 'Entity', 'Score', 'Disposition', 'Action'].map((head) => (
                                                <th key={head} className="px-6 py-4 text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">{head}</th>
                                            ))}
                                        </tr>
                                    </thead>
                                    <tbody className="divide-y divide-white/[0.03]">
                                        {recentEvents.filter(e => e.id.toLowerCase().includes(searchQuery.toLowerCase())).map((event, i) => (
                                            <motion.tr
                                                key={i}
                                                initial={{ opacity: 0 }}
                                                animate={{ opacity: 1 }}
                                                transition={{ delay: i * 0.05 }}
                                                className="hover:bg-white/[0.01] transition-colors group cursor-pointer"
                                            >
                                                <td className="px-6 py-4">
                                                    <span className="text-xs font-mono font-bold text-indigo-400 bg-indigo-500/5 px-2 py-1 rounded-md">{event.id}</span>
                                                    <p className="text-[10px] text-slate-500 mt-2 font-medium">{event.time}</p>
                                                </td>
                                                <td className="px-6 py-4 text-xs font-bold text-slate-200">{event.type}</td>
                                                <td className="px-6 py-4">
                                                    <div className="flex items-center gap-2">
                                                        <div className="w-6 h-6 rounded-md bg-white/5 flex items-center justify-center text-[10px] font-black text-slate-400 border border-white/5">C</div>
                                                        <span className="text-xs font-semibold text-slate-400">{event.user}</span>
                                                    </div>
                                                </td>
                                                <td className="px-6 py-4">
                                                    <span className={cn(
                                                        "text-xs font-black tabular-nums",
                                                        event.score > 80 ? 'text-rose-500' : event.score > 60 ? 'text-amber-500' : 'text-emerald-500'
                                                    )}>
                                                        {event.score}
                                                    </span>
                                                </td>
                                                <td className="px-6 py-4">
                                                    <span className={cn(
                                                        "px-2.5 py-1 rounded-full text-[10px] font-black tracking-widest border",
                                                        event.status === 'FLAGGED' ? 'bg-rose-500/5 text-rose-500 border-rose-500/20' :
                                                            event.status === 'SAR FILED' ? 'bg-indigo-500/5 text-indigo-500 border-indigo-500/20' :
                                                                event.status === 'UNDER REVIEW' ? 'bg-amber-500/5 text-amber-500 border-amber-500/20' :
                                                                    'bg-emerald-500/5 text-emerald-400 border-emerald-500/20'
                                                    )}>
                                                        {event.status}
                                                    </span>
                                                </td>
                                                <td className="px-6 py-4">
                                                    <button className="p-2 hover:bg-white/5 rounded-xl transition-all">
                                                        <MoreVertical className="w-4 h-4 text-slate-600 group-hover:text-slate-300" />
                                                    </button>
                                                </td>
                                            </motion.tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </motion.div>
                ) : (
                    <motion.div
                        key="analytics"
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: -10 }}
                        className="grid grid-cols-1 lg:grid-cols-12 gap-6"
                    >
                        {/* Main Chart */}
                        <div className="lg:col-span-8 glass-card p-6 bg-white/[0.02] border border-white/5">
                            <div className="flex justify-between items-center mb-10">
                                <h3 className="text-xs font-bold text-slate-300 uppercase tracking-widest flex items-center gap-3">
                                    <div className="p-1.5 bg-indigo-500/10 rounded-lg">
                                        <Activity className="w-4 h-4 text-indigo-400" />
                                    </div>
                                    Network Anomaly Pulse
                                </h3>
                                <div className="flex gap-6">
                                    <div className="flex items-center gap-2">
                                        <div className="w-2 h-2 rounded-full bg-indigo-500" />
                                        <span className="text-[10px] font-black text-slate-500 uppercase tracking-widest">Detection</span>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <div className="w-2 h-2 rounded-full bg-rose-500 animate-pulse shadow-[0_0_8px_rgba(244,63,94,0.5)]" />
                                        <span className="text-[10px] font-black text-rose-500 uppercase tracking-widest">Spike</span>
                                    </div>
                                </div>
                            </div>

                            <div className="h-[350px]">
                                <ResponsiveContainer width="100%" height="100%">
                                    <AreaChart data={anomalyData}>
                                        <defs>
                                            <linearGradient id="colorScore" x1="0" y1="0" x2="0" y2="1">
                                                <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3} />
                                                <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
                                            </linearGradient>
                                        </defs>
                                        <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#ffffff05" />
                                        <XAxis dataKey="time" stroke="#475569" fontSize={10} axisLine={false} tickLine={false} />
                                        <YAxis stroke="#475569" fontSize={10} axisLine={false} tickLine={false} />
                                        <Tooltip
                                            contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #ffffff10', borderRadius: '12px', boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.3)' }}
                                            itemStyle={{ color: '#f8fafc', fontSize: '12px', fontWeight: 'bold' }}
                                        />
                                        <Area type="monotone" dataKey="score" stroke="#6366f1" fillOpacity={1} fill="url(#colorScore)" strokeWidth={3} animationDuration={2000} />
                                        <Line type="monotone" dataKey="baseline" stroke="#334155" strokeDasharray="5 5" dot={false} />
                                    </AreaChart>
                                </ResponsiveContainer>
                            </div>
                        </div>

                        {/* Categories / Sidebar */}
                        <div className="lg:col-span-4 glass-card p-6 bg-white/[0.02] border border-white/5 flex flex-col">
                            <h3 className="text-xs font-bold text-slate-300 uppercase tracking-widest mb-10 border-b border-white/5 pb-5">Threat Vectors</h3>
                            <div className="h-[250px] flex items-center justify-center relative">
                                <ResponsiveContainer width="100%" height="100%">
                                    <PieChart>
                                        <Pie
                                            data={categories}
                                            cx="50%"
                                            cy="50%"
                                            innerRadius={70}
                                            outerRadius={95}
                                            paddingAngle={8}
                                            dataKey="value"
                                            stroke="none"
                                        >
                                            {categories.map((entry, index) => (
                                                <Cell key={`cell-${index}`} fill={entry.color} />
                                            ))}
                                        </Pie>
                                        <Tooltip
                                            contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #ffffff10', borderRadius: '12px' }}
                                        />
                                    </PieChart>
                                </ResponsiveContainer>
                                <div className="absolute flex flex-col items-center">
                                    <span className="text-2xl font-black text-white">100%</span>
                                    <span className="text-[8px] font-black text-slate-500 uppercase tracking-widest">Ensemble</span>
                                </div>
                            </div>
                            <div className="space-y-4 mt-8 flex-1">
                                {categories.map((cat, i) => (
                                    <div key={i} className="flex justify-between items-center group">
                                        <div className="flex items-center gap-3">
                                            <div className="w-2.5 h-2.5 rounded-full shadow-[0_0_8px_rgba(255,255,255,0.1)]" style={{ backgroundColor: cat.color }} />
                                            <span className="text-[10px] font-black text-slate-400 uppercase tracking-widest group-hover:text-slate-200 transition-colors">{cat.name}</span>
                                        </div>
                                        <span className="text-xs font-black text-white tabular-nums">{cat.value}%</span>
                                    </div>
                                ))}
                            </div>
                            <button className="w-full mt-8 bg-white/5 hover:bg-white/10 text-white py-4 rounded-xl font-black text-[10px] uppercase tracking-[0.2em] border border-white/5 transition-all flex items-center justify-center gap-2">
                                <Activity className="w-3.5 h-3.5 text-indigo-400" />
                                Export Vector Analysis
                            </button>
                        </div>
                    </motion.div>
                )}
            </AnimatePresence>
        </motion.div>
    );
};

export default FraudPage;
