/**
 * api.js
 * 
 * Axios instance and API functions for the Fraud Detection backend.
 */

import axios from "axios";

const API_BASE_URL = "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// ==========================================
// System Endpoints
// ==========================================

export const getHealth = () => api.get("/health");

// ==========================================
// Prediction Endpoint
// ==========================================

export const predictTransaction = (data) => api.post("/predict", data);

// ==========================================
// Transaction Endpoints
// ==========================================

export const getTransactions = (page = 1, pageSize = 20) =>
  api.get(`/transactions?page=${page}&page_size=${pageSize}`);

export const getTransactionById = (id) => api.get(`/transactions/${id}`);

// ==========================================
// Stats Endpoint
// ==========================================

export const getStats = () => api.get("/stats");

// ==========================================
// Model info + Live simulator
// ==========================================

export const getModelInfo = () => api.get("/model/info");

export const startSimulator = (ratePerSecond = 2, fraudRatio = 0.1) =>
  api.post("/simulator/start", {
    rate_per_second: ratePerSecond,
    fraud_ratio: fraudRatio,
  });

export const stopSimulator = () => api.post("/simulator/stop");

export const getSimulatorStatus = () => api.get("/simulator/status");

export default api;
