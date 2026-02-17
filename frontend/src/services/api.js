/**
 * API Service Layer
 * Handles all communication with FastAPI backend
 */


import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8888';

const api = axios.create({
    baseURL: API_BASE_URL,
    timeout: 30000,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Health check endpoint
export const getHealth = async () => {
    try {
        const response = await api.get('/health');
        return { success: true, data: response.data };
    } catch (error) {
        return { success: false, error: error.message };
    }
};

// Risk prediction endpoint
export const predictRisk = async (customerData) => {
    try {
        const response = await api.post('/predict', customerData);
        return { success: true, data: response.data };
    } catch (error) {
        console.error('API Error:', error);
        return {
            success: false,
            error: error.response?.data?.detail || error.message || 'Unknown Network Error',
        };
    }
};

// Portfolio analytics endpoint
export const getPortfolioSummary = async () => {
    try {
        const response = await api.get('/api/enterprise/portfolio_summary');
        return { success: true, data: response.data };
    } catch (error) {
        // Fallback or custom handling
        return { success: false, error: error.message };
    }
};

// Model health monitoring endpoint
export const getModelHealth = async () => {
    try {
        const response = await api.get('/api/enterprise/model_health');
        return { success: true, data: response.data };
    } catch (error) {
        return { success: false, error: error.message };
    }
};

// Customer audit history endpoint
export const getAuditHistory = async (customerId) => {
    try {
        const response = await api.get(`/api/enterprise/audit/${customerId}`);
        return { success: true, data: response.data };
    } catch (error) {
        return { success: false, error: error.message };
    }
};

// Recent audit logs (Global)
export const getAuditLogs = async (n = 10) => {
    try {
        const response = await api.get(`/api/audit/recent?n=${n}`);
        return { success: true, data: response.data };
    } catch (error) {
        return { success: false, error: error.message };
    }
};

// Interactive Simulation
export const simulateScenario = async (payload) => {
    try {
        const response = await api.post('/api/simulate', payload);
        return { success: true, data: response.data };
    } catch (error) {
        return { success: false, error: error.message };
    }
};

// Compliance Report Generation
export const downloadReport = async (payload) => {
    try {
        const response = await api.post('/api/download-report', payload);
        return { success: true, data: response.data };
    } catch (error) {
        return { success: false, error: error.message };
    }
};

// Intervention Queue Operations
export const getInterventionQueue = async (filter = 'ALL') => {
    try {
        const response = await api.get(`/api/enterprise/intervention/queue?filter=${filter}`);
        return { success: true, data: response.data };
    } catch (error) {
        return { success: false, error: error.message };
    }
};

export const updateInterventionStatus = async (interventionId, status) => {
    try {
        const response = await api.patch(`/api/enterprise/intervention/${interventionId}`, { status });
        return { success: true, data: response.data };
    } catch (error) {
        return { success: false, error: error.message };
    }
};

export default api;
