import React, { useState } from 'react';
import { motion } from 'framer-motion';
import {
    TrendingDown,
    ShieldCheck,
    BrainCircuit,
    HeartHandshake,
    ArrowRight,
    TrendingUp,
    AlertTriangle
} from 'lucide-react';
import { useNavigate } from 'react-router-dom';

const LandingPage = () => {
    const navigate = useNavigate();
    const [calcScore, setCalcScore] = useState(45);

    const containerVariants = {
        hidden: { opacity: 0 },
        visible: {
            opacity: 1,
            transition: {
                staggerChildren: 0.3,
                delayChildren: 0.2
            }
        }
    };

    const itemVariants = {
        hidden: { y: 20, opacity: 0 },
        visible: {
            y: 0,
            opacity: 1,
            transition: { duration: 0.8, ease: "easeOut" }
        }
    };

    const pillarCards = [
        {
            title: "Predictive Analytics",
            description: "Harness massive datasets to identify early signals of financial distress months before they crystallize.",
            icon: <TrendingDown className="w-12 h-12 text-blue-400" />,
        },
        {
            title: "Explainable AI (SHAP)",
            description: "No black boxes. Every risk score is accompanied by clear, actionable reason codes for full regulatory compliance.",
            icon: <BrainCircuit className="w-12 h-12 text-blue-400" />,
        },
        {
            title: "Empathetic Intervention",
            description: "Beyond numbers, we facilitate human-centric strategies to help customers navigate financial challenges.",
            icon: <HeartHandshake className="w-12 h-12 text-blue-400" />,
        }
    ];

    return (
        <div className="min-h-screen bg-fintech-deep text-white font-sans selection:bg-blue-500/30">

            {/* Navigation */}
            <nav className="fixed top-0 w-full z-50 bg-fintech-deep/80 backdrop-blur-md border-b border-white/5 py-4 px-6 md:px-12 flex justify-between items-center">
                <div className="flex items-center gap-2 font-bold text-xl tracking-tight">
                    <ShieldCheck className="text-blue-500" />
                    <span>Fintrust <span className="text-blue-500">AI</span></span>
                </div>
                <button
                    onClick={() => navigate('/dashboard')}
                    className="bg-white/5 hover:bg-white/10 transition-colors border border-white/10 rounded-full py-2 px-6 text-sm font-medium"
                >
                    Enter Dashboard
                </button>
            </nav>

            {/* Hero Section */}
            <section className="pt-32 pb-20 px-6 md:px-12 max-w-7xl mx-auto flex flex-col md:flex-row items-center gap-16">
                <motion.div
                    className="flex-1 space-y-8"
                    initial="hidden"
                    whileInView="visible"
                    viewport={{ once: true }}
                    variants={containerVariants}
                >
                    <motion.h1
                        className="text-5xl md:text-7xl font-bold leading-tight"
                        variants={itemVariants}
                    >
                        Predicting Financial <br />
                        <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-blue-600">
                            Distress
                        </span> Before it Happens.
                    </motion.h1>
                    <motion.p
                        className="text-fintech-muted text-xl max-w-xl leading-relaxed"
                        variants={itemVariants}
                    >
                        A calm, professional-grade platform that turns complex risk signals into clear, actionable intelligence. Designed for the future of stable banking.
                    </motion.p>
                    <motion.div className="flex gap-4" variants={itemVariants}>
                        <button
                            onClick={() => navigate('/dashboard')}
                            className="bg-blue-600 hover:bg-blue-500 transition-all shadow-lg shadow-blue-500/20 py-4 px-8 rounded-full font-semibold flex items-center gap-2 hover:translate-x-1"
                        >
                            Get Started <ArrowRight className="w-5 h-5" />
                        </button>
                        <button className="bg-white/5 hover:bg-white/10 transition-colors py-4 px-8 rounded-full font-semibold border border-white/10">
                            View Case Study
                        </button>
                    </motion.div>
                </motion.div>

                <motion.div
                    className="flex-1 w-full max-w-md bg-fintech-surface p-8 rounded-3xl border border-white/5 shadow-2xl relative overflow-hidden group"
                    initial={{ opacity: 0, scale: 0.9 }}
                    whileInView={{ opacity: 1, scale: 1 }}
                    transition={{ duration: 1, ease: "easeOut" }}
                    viewport={{ once: true }}
                >
                    {/* Risk Calculator Preview */}
                    <div className="absolute -right-20 -top-20 w-64 h-64 bg-blue-600/10 blur-[100px] rounded-full" />

                    <div className="relative z-10 space-y-6">
                        <div className="flex justify-between items-center">
                            <h3 className="text-lg font-semibold">Live Risk Calculator</h3>
                            <div className="px-3 py-1 bg-blue-500/10 rounded-full text-blue-400 text-xs font-mono">SCENARIO: REPL_A</div>
                        </div>

                        <div className="space-y-4">
                            <div className="h-2 bg-white/5 rounded-full overflow-hidden">
                                <motion.div
                                    className="h-full bg-gradient-to-r from-blue-500 to-red-500"
                                    animate={{ width: `${calcScore}%` }}
                                    transition={{ type: "spring", stiffness: 50 }}
                                />
                            </div>
                            <div className="flex justify-between text-sm">
                                <span className="text-fintech-muted">Risk Probabilty</span>
                                <span className="font-mono text-xl">{calcScore}%</span>
                            </div>
                            <input
                                type="range"
                                min="0" max="100"
                                value={calcScore}
                                onChange={(e) => setCalcScore(parseInt(e.target.value))}
                                className="w-full accent-blue-500 bg-white/5 h-1 rounded-full cursor-pointer"
                            />
                        </div>

                        <div className="p-4 bg-white/5 rounded-xl border border-white/5 space-y-3">
                            <div className="flex items-center gap-2 text-sm">
                                <AlertTriangle className="w-4 h-4 text-orange-400" />
                                <span className="text-orange-400 font-medium">Early Warning Detected</span>
                            </div>
                            <p className="text-xs text-fintech-muted">
                                3 salary delays detected in the last quarter. UPI lender frequency is above baseline by 24%.
                            </p>
                        </div>
                    </div>
                </motion.div>
            </section>

            {/* 3-Pillar Section */}
            <section className="py-24 bg-white/[0.02]">
                <div className="max-w-7xl mx-auto px-6 md:px-12">
                    <div className="grid md:grid-cols-3 gap-8 text-center md:text-left">
                        {pillarCards.map((card, idx) => (
                            <motion.div
                                key={idx}
                                className="p-8 rounded-3xl bg-fintech-surface border border-white/5 hover:border-white/10 transition-all hover:-translate-y-2"
                                initial={{ opacity: 0, y: 30 }}
                                whileInView={{ opacity: 1, y: 0 }}
                                transition={{ delay: idx * 0.2 }}
                                viewport={{ once: true }}
                            >
                                <div className="mb-6 inline-block">{card.icon}</div>
                                <h4 className="text-xl font-bold mb-4">{card.title}</h4>
                                <p className="text-fintech-muted leading-relaxed">
                                    {card.description}
                                </p>
                            </motion.div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Mentors Recognition Section */}
            <section className="py-24 px-6 md:px-12 max-w-7xl mx-auto border-t border-white/5">
                <motion.div
                    className="text-center space-y-12"
                    initial={{ opacity: 0 }}
                    whileInView={{ opacity: 1 }}
                    viewport={{ once: true }}
                >
                    <span className="text-blue-500 font-bold uppercase tracking-widest text-sm">Our Pedigree</span>
                    <h2 className="text-3xl md:text-5xl font-bold">Strategic Guidance</h2>
                    <div className="flex flex-wrap justify-center gap-12 pt-8">
                        {['Vinod Mahajan', 'Dhirendra Pratap Singh', 'Rajendra P. Mahajan'].map((name, idx) => (
                            <div key={idx} className="group cursor-default">
                                <div className="text-2xl font-semibold text-fintech-muted group-hover:text-white transition-colors">
                                    {name}
                                </div>
                                <div className="h-px w-0 group-hover:w-full bg-blue-500 transition-all duration-500 mx-auto mt-2" />
                            </div>
                        ))}
                    </div>
                </motion.div>
            </section>

            {/* Footer */}
            <footer className="py-12 border-t border-white/5 text-center text-fintech-muted text-sm">
                <p>&copy; 2026 Fintrust AI. All rights reserved. Calm UI System v4.0.2</p>
            </footer>
        </div>
    );
};

export default LandingPage;
