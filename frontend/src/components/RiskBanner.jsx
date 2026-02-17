import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { AlertTriangle, HelpCircle } from 'lucide-react';

const RiskBanner = ({ score, reasons }) => {
    if (score <= 0.7) return null;

    return (
        <AnimatePresence>
            <motion.div
                initial={{ y: -100, opacity: 0 }}
                animate={{
                    y: 0,
                    opacity: 1,
                    transition: {
                        type: "spring",
                        damping: 12,
                        stiffness: 100,
                        mass: 1
                    }
                }}
                exit={{ y: -100, opacity: 0 }}
                className="bg-rose-500/10 border border-rose-500/20 rounded-2xl p-6 mb-6 overflow-hidden relative"
            >
                {/* Subtle pulse background */}
                <motion.div
                    className="absolute inset-0 bg-rose-500/5"
                    animate={{
                        opacity: [0.3, 0.6, 0.3],
                    }}
                    transition={{
                        duration: 4,
                        repeat: Infinity,
                        ease: "easeInOut"
                    }}
                />

                <div className="flex items-start gap-4 relative z-10">
                    <div className="p-3 bg-rose-500/20 rounded-xl">
                        <AlertTriangle className="w-6 h-6 text-rose-500" />
                    </div>
                    <div className="flex-1">
                        <h3 className="text-lg font-bold text-white mb-1">Financial stress detected</h3>
                        <p className="text-slate-400 text-sm mb-4">
                            Our systems indicate indicators of potential financial pressure based on:
                            <span className="text-rose-400 font-medium ml-1">{reasons.join(', ')}</span>.
                        </p>
                        <div className="flex gap-3">
                            <motion.button
                                whileHover={{ scale: 1.02 }}
                                whileTap={{ scale: 0.98 }}
                                className="px-4 py-2 bg-rose-600 hover:bg-rose-700 text-white rounded-lg text-xs font-black uppercase tracking-widest transition-all"
                            >
                                Apply for 1-month Payment Holiday
                            </motion.button>
                            <motion.button
                                whileHover={{ scale: 1.02, backgroundColor: "rgba(51, 65, 85, 1)" }}
                                whileTap={{ scale: 0.98 }}
                                className="px-4 py-2 bg-slate-800 text-slate-300 rounded-lg text-xs font-black uppercase tracking-widest transition-all flex items-center gap-2"
                            >
                                <HelpCircle className="w-3.5 h-3.5" />
                                Speak to Advisor
                            </motion.button>
                        </div>
                    </div>
                </div>
            </motion.div>
        </AnimatePresence>
    );
};

export default RiskBanner;
