import React from 'react';
import { DashboardView } from '../components/DashboardView';

export const Dashboard: React.FC = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      {/* Header */}
      <div className="bg-white border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <h1 className="text-3xl font-bold text-slate-900">CloudGuard AI</h1>
          <p className="text-slate-600 mt-1">Intelligent Multi-Agent DevOps Orchestrator</p>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 py-8">
        <DashboardView />
      </div>
    </div>
  );
};
