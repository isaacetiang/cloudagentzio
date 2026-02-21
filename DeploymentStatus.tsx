import React, { useEffect, useState } from 'react';
import { deployments } from '../utils/api';
import { CheckCircle, AlertCircle, Loader } from 'lucide-react';

interface Deployment {
  action_id: string;
  action_type: string;
  target_service: string;
  status: string;
  created_at: string;
  completed_at?: string;
}

export const DeploymentStatus: React.FC = () => {
  const [deploymentHistory, setDeploymentHistory] = useState<Deployment[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadDeployments = async () => {
      try {
        const response = await deployments.getHistory();
        setDeploymentHistory(response.data.deployments || []);
      } catch (error) {
        console.error('Failed to load deployments:', error);
      } finally {
        setLoading(false);
      }
    };

    loadDeployments();
    const interval = setInterval(loadDeployments, 20000); // Poll every 20s

    return () => clearInterval(interval);
  }, []);

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'succeeded':
        return <CheckCircle className="w-4 h-4 text-green-600" />;
      case 'failed':
        return <AlertCircle className="w-4 h-4 text-red-600" />;
      case 'in_progress':
        return <Loader className="w-4 h-4 text-blue-600 animate-spin" />;
      default:
        return <div className="w-4 h-4 rounded-full bg-gray-400" />;
    }
  };

  const getStatusBg = (status: string) => {
    switch (status) {
      case 'succeeded': return 'bg-green-50';
      case 'failed': return 'bg-red-50';
      case 'in_progress': return 'bg-blue-50';
      default: return 'bg-gray-50';
    }
  };

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <p className="text-gray-500">Loading deployments...</p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-bold mb-4">Recent Deployments</h2>
      
      {deploymentHistory.length === 0 ? (
        <p className="text-gray-500">No deployments yet</p>
      ) : (
        <div className="space-y-2 max-h-64 overflow-y-auto">
          {deploymentHistory.slice().reverse().map((deployment) => (
            <div
              key={deployment.action_id}
              className={`p-3 rounded flex items-center justify-between ${getStatusBg(deployment.status)}`}
            >
              <div className="flex items-center gap-3">
                {getStatusIcon(deployment.status)}
                <div>
                  <p className="text-sm font-medium">{deployment.action_type}</p>
                  <p className="text-xs text-gray-600">{deployment.target_service}</p>
                </div>
              </div>
              <span className="text-xs text-gray-500">
                {new Date(deployment.created_at).toLocaleTimeString()}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
