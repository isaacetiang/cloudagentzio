import React, { useEffect, useState } from 'react';
import { agents } from '../utils/api';
import { CheckCircle, AlertCircle, Loader } from 'lucide-react';

interface AgentStatus {
  agent_id: string;
  status: string;
  timestamp: string;
  [key: string]: any;
}

export const AgentStatus: React.FC = () => {
  const [agentStatuses, setAgentStatuses] = useState<Record<string, AgentStatus>>({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadAgentStatus = async () => {
      try {
        const response = await agents.getStatus();
        const agentsData = response.data.agents || {};
        setAgentStatuses(agentsData);
      } catch (error) {
        console.error('Failed to load agent status:', error);
      } finally {
        setLoading(false);
      }
    };

    loadAgentStatus();
    const interval = setInterval(loadAgentStatus, 15000); // Poll every 15s

    return () => clearInterval(interval);
  }, []);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'healthy': return 'text-green-600';
      case 'degraded': return 'text-yellow-600';
      case 'unhealthy': return 'text-red-600';
      default: return 'text-gray-600';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'healthy':
        return <CheckCircle className="w-5 h-5 text-green-600" />;
      case 'degraded':
        return <AlertCircle className="w-5 h-5 text-yellow-600" />;
      case 'unhealthy':
        return <AlertCircle className="w-5 h-5 text-red-600" />;
      default:
        return <Loader className="w-5 h-5 text-gray-600 animate-spin" />;
    }
  };

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <p className="text-gray-500">Loading agent status...</p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-bold mb-4">Agent Status</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {Object.entries(agentStatuses).map(([key, agent]) => (
          <div key={key} className="p-4 border rounded-lg">
            <div className="flex items-center justify-between mb-2">
              <h3 className="font-semibold capitalize">
                {key.replace(/_/g, ' ')}
              </h3>
              {getStatusIcon(agent.status)}
            </div>
            <p className={`text-sm font-medium ${getStatusColor(agent.status)}`}>
              {agent.status}
            </p>
            {agent.active_deployments !== undefined && (
              <p className="text-xs text-gray-500 mt-2">
                Active Deployments: {agent.active_deployments}
              </p>
            )}
            {agent.analyses_performed !== undefined && (
              <p className="text-xs text-gray-500">
                Analyses: {agent.analyses_performed}
              </p>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};
