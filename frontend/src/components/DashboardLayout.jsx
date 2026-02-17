import Sidebar from './Sidebar';
import { Search, Bell, User } from 'lucide-react';

const DashboardLayout = ({ children }) => {
    return (
        <div className="flex h-screen bg-slate-900 text-slate-50 overflow-hidden">
            <Sidebar />

            <main className="flex-1 ml-64 flex flex-col min-w-0">
                {/* Top Header */}
                <header className="h-16 border-b border-slate-800 bg-slate-900/50 backdrop-blur-md px-8 flex items-center justify-between z-40 sticky top-0">
                    <div className="relative w-96">
                        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
                        <input
                            type="text"
                            placeholder="Search customers or compliance IDs..."
                            className="w-full bg-slate-800/50 border border-slate-700/50 rounded-lg pl-10 pr-4 py-1.5 text-sm placeholder:text-slate-600 focus:outline-none focus:border-indigo-500/50 transition-colors"
                        />
                    </div>

                    <div className="flex items-center gap-4">
                        <button className="p-2 text-slate-400 hover:text-white transition-colors relative">
                            <Bell className="w-5 h-5" />
                            <div className="absolute top-2 right-2 w-2 h-2 bg-rose-500 rounded-full border-2 border-slate-900" />
                        </button>
                        <div className="h-8 w-px bg-slate-800 mx-2" />
                        <div className="flex items-center gap-3 pl-2">
                            <div className="text-right">
                                <p className="text-sm font-bold text-slate-200 leading-none">Internal_Auth_Node</p>
                                <p className="text-[10px] text-slate-500 font-mono mt-1">SESS_ACTIVE_001</p>
                            </div>
                            <div className="w-9 h-9 bg-slate-800 border border-slate-700 rounded-full flex items-center justify-center">
                                <User className="w-5 h-5 text-slate-400" />
                            </div>
                        </div>
                    </div>
                </header>

                {/* Page Content */}
                <div className="flex-1 overflow-y-auto p-8 relative">
                    <div className="max-w-7xl mx-auto space-y-8 animate-fadeIn">
                        {children}
                    </div>
                </div>
            </main>
        </div>
    );
};

export default DashboardLayout;
