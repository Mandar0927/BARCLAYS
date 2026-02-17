import { useState, useEffect, useCallback } from 'react';
import { getPortfolioSummary, getModelHealth } from '../services/api';

/**
 * Custom hook to manage Risk Dashboard state and data fetching.
 * Handles loading, error states, and structured data for components.
 */
export const useRiskDashboard = () => {
    const [data, setData] = useState({
        portfolio: null,
        health: null,
        kpis: [],
        loading: true,
        error: null,
    });

    const refreshData = useCallback(async () => {
        setData(prev => ({ ...prev, loading: true, error: null }));
        try {
            const [pResult, hResult] = await Promise.all([
                getPortfolioSummary(),
                getModelHealth()
            ]);

            if (pResult.success && hResult.success) {
                const portfolio = pResult.data;
                const health = hResult.data;

                // Structure KPIs for the UI
                const kpis = [
                    {
                        label: 'Total Customers',
                        value: portfolio.total_customers || 10240,
                        trend: '+2.4%',
                        isUp: true,
                    },
                    {
                        label: 'High Risk Count',
                        value: portfolio.risk_distribution?.high_risk || 0,
                        trend: '+5',
                        isUp: true,
                    },
                    {
                        label: 'Avg Risk Score',
                        value: (portfolio.avg_pd * 100) || 12.4,
                        suffix: '%',
                        trend: '+0.2%',
                        isUp: true,
                    },
                    {
                        label: 'Expected Loss',
                        value: 4.8,
                        suffix: '%',
                        trend: '-0.1%',
                        isUp: false,
                    }
                ];

                setData({
                    portfolio,
                    health,
                    kpis,
                    loading: false,
                    error: null,
                });
            } else {
                throw new Error(pResult.error || hResult.error || 'Failed to fetch dashboard data');
            }
        } catch (err) {
            setData(prev => ({
                ...prev,
                loading: false,
                error: err.message,
            }));
        }
    }, []);

    useEffect(() => {
        refreshData();
    }, [refreshData]);

    return { ...data, refreshData };
};
