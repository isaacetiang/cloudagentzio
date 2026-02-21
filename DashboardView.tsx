import React from 'react';
import { IncidentPanel } from './IncidentPanel';
import { RealtimeMetrics } from './RealtimeMetrics';
import { AgentStatus } from './AgentStatus';
import { DeploymentStatus } from './DeploymentStatus';

export const DashboardView: React.FC = () => {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <RealtimeMetrics />
        </div>
        <div>
          <DeploymentStatus />
        </div>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <IncidentPanel />
        </div>
        <div>
          <AgentStatus />
        </div>
      </div>
    </div>
  );
};
