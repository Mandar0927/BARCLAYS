import { NavLink } from 'react-router-dom';
import {
    LayoutDashboard,
    UserSearch,
    Zap,
    ShieldAlert,
    FileCheck,
    FileText,
    ShieldCheck,
    BarChart3
} from 'lucide-react';

const Sidebar = () => {
    const navItems = [
        { name: 'Dashboard', path: '/', icon: LayoutDashboard },
        { name: 'Risk Assessment', path: '/predict', icon: UserSearch },
        { name: 'Stress Simulation', path: '/stress', icon: Zap },
        { name: 'Fraud Monitoring', path: '/fraud', icon: ShieldAlert },
        { name: 'Compliance & SAR', path: '/compliance', icon: FileCheck },
        { name: 'Reports', path: '/reports', icon: FileText },
        { name: 'Risk Intelligence', path: '/risk-intelligence', icon: BarChart3 },
    ];

    return (
        <aside className="fixed left-0 top-0 h-screen w-64 bg-slate-900 border-r border-slate-800 z-50 flex flex-col">
            <div className="p-6 border-b border-slate-800 flex items-center gap-3">
                <div className="w-10 h-10 bg-indigo-600 rounded-xl flex items-center justify-center shadow-lg shadow-indigo-500/20">
                    <ShieldCheck className="text-white w-6 h-6" />
                </div>
                <div>
                    <h1 className="text-sm font-bold text-white tracking-tight uppercase">RiskIntel™</h1>
                    <p className="text-[10px] text-slate-500 font-mono font-bold leading-none mt-0.5">BANK-READY PLATFORM</p>
                </div>
            </div>

            <nav className="flex-1 p-4 space-y-2 overflow-y-auto">
                {navItems.map((item) => (
                    <NavLink
                        key={item.path}
                        to={item.path}
                        className={({ isActive }) => `
              flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 group
              ${isActive
                                ? 'bg-indigo-600/10 text-indigo-400 border border-indigo-500/20 shadow-lg shadow-indigo-500/5'
                                : 'text-slate-400 hover:bg-slate-800 hover:text-white border border-transparent'}
            `}
                    >
                        <item.icon className={`w-5 h-5 transition-transform duration-200 group-hover:scale-110`} />
                        <span className="text-sm font-medium">{item.name}</span>
                        {/* Active Indicator */}
                        {({ isActive }) => isActive && (
                            <div className="ml-auto w-1 h-1 rounded-full bg-indigo-400 shadow-[0_0_8px_rgba(129,140,248,0.8)]" />
                        )}
                    </NavLink>
                ))}
            </nav>

            <div className="p-6 border-t border-slate-800">
                <div className="p-4 bg-slate-800/50 rounded-2xl border border-slate-700/50">
                    <p className="text-[10px] text-slate-500 font-bold uppercase tracking-widest mb-2">Authored By</p>
                    <div className="flex items-center gap-2">
                        <div className="w-8 h-8 rounded-full bg-slate-700 flex items-center justify-center text-xs font-bold text-slate-300">BA</div>
                        <div className="text-xs">
                            <p className="text-slate-200 font-bold">Bank Admin</p>
                            <p className="text-slate-500 font-medium">Compliance Node</p>
                        </div>
                    </div>
                </div>
            </div>
        </aside>
    );
};

export default Sidebar;
