import React, { useEffect, useState } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { openMetricsWebSocket } from '../utils/api';

interface MetricPoint {
  timestamp: string;
  error_rate: number;
  cpu_usage: number;
  memory_usage: number;
  response_time: number;
}

export const RealtimeMetrics: React.FC = () => {
  const [metrics, setMetrics] = useState<MetricPoint[]>([]);

  useEffect(() => {
    const ws = openMetricsWebSocket((data) => {
      if (data.type === 'metrics_update') {
        const newPoint: MetricPoint = {
          timestamp: new Date(data.timestamp).toLocaleTimeString(),
          error_rate: data.metrics.error_rate,
          cpu_usage: data.metrics.cpu_usage,
          memory_usage: data.metrics.memory_usage,
          response_time: data.metrics.response_time / 100, // Scale for chart
        };

        setMetrics((prev) => [...prev.slice(-29), newPoint]); // Keep last 30 points
      }
    });

    return () => ws.close();
  }, []);

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-bold mb-4">Real-time Metrics</h2>
      
      {metrics.length === 0 ? (
        <p className="text-gray-500">Waiting for metrics data...</p>
      ) : (
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={metrics}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis 
              dataKey="timestamp" 
              style={{ fontSize: '12px' }}
              tick={{ angle: -45, textAnchor: 'end', height: 60 }}
            />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line 
              type="monotone" 
              dataKey="error_rate" 
              stroke="#ef4444" 
              dot={false}
              name="Error Rate (%)"
            />
            <Line 
              type="monotone" 
              dataKey="cpu_usage" 
              stroke="#f97316" 
              dot={false}
              name="CPU Usage (%)"
            />
            <Line 
              type="monotone" 
              dataKey="memory_usage" 
              stroke="#3b82f6" 
              dot={false}
              name="Memory Usage (%)"
            />
          </LineChart>
        </ResponsiveContainer>
      )}
    </div>
  );
};
