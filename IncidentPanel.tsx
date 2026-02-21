import React, { useEffect, useState } from 'react';
import { AlertCircle, CheckCircle, Clock, AlertTriangle } from 'lucide-react';
import { incidents } from '../utils/api';

interface Incident {
  incident_id: string;
  status: string;
  created_at: string;
  monitoring_data: any;
  analysis?: any;
  proposed_deployments: any[];
}

export const IncidentPanel: React.FC = () => {
  const [activeIncidents, setActiveIncidents] = useState<Incident[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadIncidents = async () => {
      try {
        const response = await incidents.getActive();
        setActiveIncidents(response.data.incidents || []);
      } catch (error) {
        console.error('Failed to load incidents:', error);
      } finally {
        setLoading(false);
      }
    };

    loadIncidents();
    const interval = setInterval(loadIncidents, 10000); // Poll every 10s

    return () => clearInterval(interval);
  }, []);

  const getSeverityColor = (status: string) => {
    switch (status) {
      case 'open': return 'text-red-600 bg-red-50';
      case 'investigating': return 'text-orange-600 bg-orange-50';
      case 'remediation_proposed': return 'text-yellow-600 bg-yellow-50';
      case 'executing': return 'text-blue-600 bg-blue-50';
      case 'resolved': return 'text-green-600 bg-green-50';
      default: return 'text-gray-600 bg-gray-50';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'open':
        return <AlertCircle className="w-5 h-5" />;
      case 'remediation_proposed':
        return <AlertTriangle className="w-5 h-5" />;
      case 'executing':
        return <Clock className="w-5 h-5" />;
      case 'resolved':
        return <CheckCircle className="w-5 h-5" />;
      default:
        return <Clock className="w-5 h-5" />;
    }
  };

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <p className="text-gray-500">Loading incidents...</p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-bold mb-4">Active Incidents</h2>
      
      {activeIncidents.length === 0 ? (
        <div className="text-center py-8">
          <CheckCircle className="w-12 h-12 text-green-500 mx-auto mb-2" />
          <p className="text-gray-600">No active incidents - System healthy!</p>
        </div>
      ) : (
        <div className="space-y-3">
          {activeIncidents.map((incident) => (
            <div
              key={incident.incident_id}
              className={`p-4 rounded-lg border-l-4 ${getSeverityColor(incident.status)}`}
            >
              <div className="flex items-start justify-between">
                <div className="flex items-start gap-3">
                  {getStatusIcon(incident.status)}
                  <div>
                    <p className="font-semibold">{incident.incident_id}</p>
                    <p className="text-sm opacity-75">
                      Created: {new Date(incident.created_at).toLocaleString()}
                    </p>
                    <p className="text-sm mt-1">
                      Status: <span className="font-medium">{incident.status.replace(/_/g, ' ')}</span>
                    </p>
                  </div>
                </div>
                {incident.status === 'remediation_proposed' && (
                  <button
                    onClick={() => incidents.approve(incident.incident_id)}
                    className="px-3 py-1 bg-green-500 text-white rounded text-sm hover:bg-green-600"
                  >
                    Approve
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
