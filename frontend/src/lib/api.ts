import axios from 'axios';
import type { AnalysisResponse, AnalyticsData, ModelHealth, SystemStatus } from '../types';

const api = axios.create({
  baseURL: '/api',
  timeout: 120000,
});

export const analyzeImage = async (file: File): Promise<AnalysisResponse> => {
  const formData = new FormData();
  formData.append('file', file);
  const { data } = await api.post('/analyze', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return data;
};

export const getViolations = async (params: {
  page?: number;
  page_size?: number;
  violation_type?: string;
  date_from?: string;
  date_to?: string;
  min_confidence?: number;
  vehicle_type?: string;
}) => {
  const { data } = await api.get('/violations', { params });
  return data;
};

export const getAnalytics = async (): Promise<AnalyticsData> => {
  const { data } = await api.get('/analytics');
  return data;
};

export const getModelHealth = async (): Promise<ModelHealth> => {
  const { data } = await api.get('/models');
  return data;
};

export const getSystemStatus = async (): Promise<SystemStatus> => {
  const { data } = await api.get('/status');
  return data;
};

export const getEvidenceImage = (filename: string) =>
  `/evidence/images/${filename}`;

export default api;
