import axios from 'axios';

const API_BASE_URL = '/api';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const openIncidentWebSocket = (onMessage: (data: any) => void) => {
  const ws = new WebSocket('ws://localhost:8000/ws/incidents');
  
  ws.onopen = () => {
    console.log('Connected to incidents WebSocket');
    ws.send(JSON.stringify({ type: 'ping' }));
  };
  
  ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    onMessage(data);
  };
  
  ws.onerror = (error) => {
    console.error('WebSocket error:', error);
  };
  
  return ws;
};

export const openMetricsWebSocket = (onMessage: (data: any) => void) => {
  const ws = new WebSocket('ws://localhost:8000/ws/metrics');
  
  ws.onopen = () => {
    console.log('Connected to metrics WebSocket');
  };
  
  ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    onMessage(data);
  };
  
  ws.onerror = (error) => {
    console.error('WebSocket error:', error);
  };
  
  return ws;
};

// API Methods
export const incidents = {
  getActive: () => apiClient.get('/incidents'),
  getDetails: (id: string) => apiClient.get(`/incidents/${id}`),
  approve: (id: string, reason?: string) => 
    apiClient.post(`/incidents/${id}/approve`, { approve: true, reason }),
  reject: (id: string, reason?: string) => 
    apiClient.post(`/incidents/${id}/approve`, { approve: false, reason }),
};

export const system = {
  getStatus: () => apiClient.get('/system/status'),
  getHealth: () => apiClient.get('/health'),
};

export const agents = {
  getStatus: () => apiClient.get('/agents/status'),
};

export const deployments = {
  getHistory: () => apiClient.get('/deployments'),
};
