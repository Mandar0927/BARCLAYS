import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
    Activity,
    Layers,
    TrendingUp,
    TrendingDown,
    ShieldAlert,
    Users,
    Search,
    Download,
    Filter,
    ArrowUpRight,
    MoreHorizontal
} from 'lucide-react';
import {
    ResponsiveContainer,
    AreaChart,
    Area,
    PieChart,
    Pie,
    Cell,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
} from 'recharts';
import { useRiskDashboard } from '../hooks/useRiskDashboard';
import { cn } from '../utils/cn';

const COLORS = ['#10b981', '#f59e0b', '#f43f5e', '#3b82f6'];

const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
        return (
            <div className="bg-slate-900/90 backdrop-blur-md border border-white/10 p-3 rounded-xl shadow-2xl">
                <p className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-1">{label}</p>
                <p className="text-sm font-bold text-white">
                    {payload[0].name}: <span className="text-blue-400">{payload[0].value}</span>
                </p>
            </div>
        );
    }
    return null;
};

const KPICard = ({ label, value, trend, isUp, suffix = "", icon: Icon }) => (
    <motion.div
        whileHover={{ y: -5 }}
        className="glass-card p-6 relative overflow-hidden group border-white/5"
    >
        <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
            <Icon className="w-12 h-12 text-blue-500" />
        </div>
        <p className="text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">{label}</p>
        <div className="mt-4 flex items-baseline gap-2">
            <h3 className="text-3xl font-bold text-white tracking-tight leading-none">
                {typeof value === 'number' ? value.toLocaleString() : value}{suffix}
            </h3>
            <span className={cn(
                "text-[10px] font-bold px-1.5 py-0.5 rounded flex items-center gap-1",
                isUp ? "bg-rose-500/10 text-rose-400" : "bg-emerald-500/10 text-emerald-400"
            )}>
                {isUp ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
                {trend}
            </span>
        </div>
        <div className="mt-4 h-1 w-full bg-slate-800 rounded-full overflow-hidden">
            <motion.div
                initial={{ width: 0 }}
                animate={{ width: "70%" }}
                className={cn("h-full", isUp ? "bg-rose-500" : "bg-emerald-500")}
            />
        </div>
    </motion.div>
);

const RiskDashboard = () => {
    const { kpis, portfolio, health, loading, error } = useRiskDashboard();
    const [searchTerm, setSearchTerm] = useState("");

    const pieData = [
        { name: 'Low Risk', value: 65 },
        { name: 'Medium Risk', value: 25 },
        { name: 'High Risk', value: 10 },
    ];

    const trendData = [
        { name: 'Sep', risk: 12 },
        { name: 'Oct', risk: 15 },
        { name: 'Nov', risk: 18 },
        { name: 'Dec', risk: 14 },
        { name: 'Jan', risk: 16 },
        { name: 'Feb', risk: 13 },
    ];

    if (loading) return (
        <div className="flex items-center justify-center min-h-[60vh]">
            <div className="flex flex-col items-center gap-4">
                <Activity className="w-12 h-12 text-blue-500 animate-spin" />
                <p className="text-slate-500 text-xs font-black uppercase tracking-widest">Initializing Risk Engine...</p>
            </div>
        </div>
    );

    return (
        <div className="space-y-8 pb-12 animate-fadeIn">
            {/* Header */}
            <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
                <div>
                    <div className="flex items-center gap-3 mb-2">
                        <div className="px-2 py-0.5 rounded bg-blue-500/10 border border-blue-500/20">
                            <span className="text-[10px] font-black text-blue-400 uppercase tracking-widest">Enterprise Edition</span>
                        </div>
                        <div className="flex items-center gap-1">
                            <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
                            <span className="text-[10px] font-black text-emerald-500 uppercase tracking-widest">Real-time Data Active</span>
                        </div>
                    </div>
                    <h2 className="text-4xl font-bold text-white tracking-tight">Risk Intelligence Dashboard</h2>
                    <p className="text-slate-400 text-sm mt-1">Portfolio-wide delinquency forecasting and anomaly detection.</p>
                </div>
                <div className="flex items-center gap-3">
                    <button className="flex items-center gap-2 px-4 py-2 bg-slate-900 border border-white/5 text-slate-300 rounded-xl hover:bg-slate-800 transition-all font-bold text-xs uppercase tracking-widest">
                        <Download className="w-4 h-4" /> Export Report
                    </button>
                    <button className="btn-premium flex items-center gap-2">
                        <Activity className="w-4 h-4" /> Global Intelligence
                    </button>
                </div>
            </div>

            {/* KPI Section */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {kpis.map((kpi, i) => (
                    <KPICard key={i} {...kpi} icon={i === 0 ? Users : i === 1 ? ShieldAlert : Activity} />
                ))}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
                {/* Section B - Risk Distribution */}
                <div className="lg:col-span-4 glass-card p-8 group">
                    <div className="flex justify-between items-center mb-8">
                        <h3 className="text-xs font-black text-slate-300 uppercase tracking-[0.2em] flex items-center gap-3">
                            <Layers className="w-4 h-4 text-blue-400" />
                            Risk Distribution
                        </h3>
                        <MoreHorizontal className="w-4 h-4 text-slate-500 cursor-pointer" />
                    </div>
                    <div className="h-[250px] relative">
                        <ResponsiveContainer width="100%" height="100%">
                            <PieChart>
                                <Pie
                                    data={pieData}
                                    cx="50%"
                                    cy="50%"
                                    innerRadius={60}
                                    outerRadius={80}
                                    paddingAngle={8}
                                    dataKey="value"
                                    animationDuration={1500}
                                >
                                    {pieData.map((entry, index) => (
                                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} cornerRadius={4} />
                                    ))}
                                </Pie>
                                <Tooltip content={<CustomTooltip />} />
                            </PieChart>
                        </ResponsiveContainer>
                        <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
                            <span className="text-3xl font-bold text-white">92.4%</span>
                            <span className="text-[10px] font-black text-slate-500 uppercase tracking-widest">Stability</span>
                        </div>
                    </div>
                    <div className="mt-8 space-y-3">
                        {pieData.map((d, i) => (
                            <div key={i} className="flex justify-between items-center p-3 rounded-xl bg-slate-900/50 border border-white/5">
                                <div className="flex items-center gap-3">
                                    <div className="w-2 h-2 rounded-full" style={{ backgroundColor: COLORS[i] }} />
                                    <span className="text-[10px] font-black text-slate-400 uppercase tracking-widest">{d.name}</span>
                                </div>
                                <span className="text-sm font-bold text-white">{d.value}%</span>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Section C - Trend Chart */}
                <div className="lg:col-span-8 glass-card p-8">
                    <div className="flex justify-between items-center mb-8">
                        <h3 className="text-xs font-black text-slate-300 uppercase tracking-[0.2em] flex items-center gap-3">
                            <TrendingUp className="w-4 h-4 text-teal-400" />
                            Portfolio Risk Trajectory
                        </h3>
                        <div className="flex gap-2">
                            {['7D', '30D', '90D'].map(f => (
                                <button key={f} className={cn(
                                    "px-3 py-1 rounded-lg text-[10px] font-black transition-all",
                                    f === '30D' ? "bg-blue-600 text-white shadow-lg shadow-blue-500/20" : "bg-slate-900 text-slate-500 hover:text-slate-300"
                                )}>{f}</button>
                            ))}
                        </div>
                    </div>
                    <div className="h-[350px]">
                        <ResponsiveContainer width="100%" height="100%">
                            <AreaChart data={trendData}>
                                <defs>
                                    <linearGradient id="colorRisk" x1="0" y1="0" x2="0" y2="1">
                                        <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                                        <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                                    </linearGradient>
                                </defs>
                                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#ffffff0a" />
                                <XAxis
                                    dataKey="name"
                                    axisLine={false}
                                    tickLine={false}
                                    tick={{ fill: '#64748b', fontSize: 10, fontWeight: 'bold' }}
                                    dy={10}
                                />
                                <YAxis
                                    axisLine={false}
                                    tickLine={false}
                                    tick={{ fill: '#64748b', fontSize: 10, fontWeight: 'bold' }}
                                    tickFormatter={(v) => `${v}%`}
                                />
                                <Tooltip content={<CustomTooltip />} />
                                <Area
                                    type="monotone"
                                    dataKey="risk"
                                    stroke="#3b82f6"
                                    strokeWidth={3}
                                    fillOpacity={1}
                                    fill="url(#colorRisk)"
                                    animationDuration={2000}
                                />
                            </AreaChart>
                        </ResponsiveContainer>
                    </div>
                </div>
            </div>

            {/* Section D - High Risk Customers Table */}
            <div className="glass-card overflow-hidden">
                <div className="p-8 border-b border-white/5 flex flex-col md:flex-row md:items-center justify-between gap-4">
                    <h3 className="text-xs font-black text-slate-300 uppercase tracking-[0.2em] flex items-center gap-3">
                        <Activity className="w-4 h-4 text-rose-400" />
                        High Risk Intervention Queue
                    </h3>
                    <div className="relative">
                        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
                        <input
                            type="text"
                            placeholder="SEARCH CUSTOMERS..."
                            className="bg-slate-900 border border-white/5 rounded-xl pl-10 pr-4 py-2 text-xs font-bold text-white placeholder:text-slate-600 focus:outline-none focus:border-blue-500/50 transition-all w-full md:w-64"
                            value={searchTerm}
                            onChange={(e) => setSearchTerm(e.target.value)}
                        />
                    </div>
                </div>
                <div className="overflow-x-auto">
                    <table className="w-full text-left">
                        <thead>
                            <tr className="bg-slate-900/50 border-b border-white/5">
                                <th className="px-8 py-4 text-[10px] font-black text-slate-500 uppercase tracking-widest">Customer</th>
                                <th className="px-8 py-4 text-[10px] font-black text-slate-500 uppercase tracking-widest">Risk Score</th>
                                <th className="px-8 py-4 text-[10px] font-black text-slate-500 uppercase tracking-widest">Trend</th>
                                <th className="px-8 py-4 text-[10px] font-black text-slate-500 uppercase tracking-widest">Primary Driver</th>
                                <th className="px-8 py-4 text-[10px] font-black text-slate-500 uppercase tracking-widest text-right">Action</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-white/5">
                            {[1, 2, 3, 4, 5].map((item) => (
                                <tr key={item} className="hover:bg-white/[0.02] transition-colors group">
                                    <td className="px-8 py-6">
                                        <div className="flex items-center gap-3">
                                            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-blue-500/20 to-teal-500/20 flex items-center justify-center text-blue-400 font-bold border border-white/5">
                                                JD
                                            </div>
                                            <div>
                                                <p className="text-sm font-bold text-white">John Doe</p>
                                                <p className="text-[10px] text-slate-500 font-bold uppercase tracking-tighter">ID: CU-942{item}</p>
                                            </div>
                                        </div>
                                    </td>
                                    <td className="px-8 py-6">
                                        <div className="risk-badge-high px-3 py-1 bg-rose-500/10 border border-rose-500/20 text-rose-400 rounded-lg inline-flex items-center gap-2">
                                            <div className="w-1.5 h-1.5 rounded-full bg-rose-500 animate-pulse" />
                                            <span className="text-xs font-bold">8{item}.4% PD</span>
                                        </div>
                                    </td>
                                    <td className="px-8 py-6">
                                        <div className="flex items-center gap-1 text-rose-400">
                                            <TrendingUp className="w-3 h-3" />
                                            <span className="text-[10px] font-bold">+12%</span>
                                        </div>
                                    </td>
                                    <td className="px-8 py-6">
                                        <span className="text-[10px] font-black text-slate-400 uppercase tracking-[0.1em]">Credit Utilization</span>
                                    </td>
                                    <td className="px-8 py-6 text-right">
                                        <button className="p-2 hover:bg-white/5 rounded-lg transition-colors">
                                            <ArrowUpRight className="w-4 h-4 text-blue-400" />
                                        </button>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
                <div className="p-6 bg-slate-900/50 border-t border-white/5 flex items-center justify-between">
                    <p className="text-[10px] font-black text-slate-500 uppercase tracking-widest">Showing 5 of 1,240 cases</p>
                    <div className="flex gap-2">
                        <button className="px-3 py-1 bg-slate-800 text-slate-400 rounded-lg text-[10px] font-bold border border-white/5 opacity-50 cursor-not-allowed">PREV</button>
                        <button className="px-3 py-1 bg-slate-800 text-slate-300 rounded-lg text-[10px] font-bold border border-white/5 hover:bg-slate-700 transition-all">NEXT</button>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default RiskDashboard;
