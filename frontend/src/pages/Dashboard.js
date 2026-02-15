import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Sidebar } from '../components/Sidebar';
import { rfpAPI } from '../services/api';
import { FileText, TrendingUp, CheckCircle, Clock } from 'lucide-react';
import { toast } from 'sonner';

export const Dashboard = () => {
  const [rfps, setRfps] = useState([]);
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState({
    total: 0,
    analyzed: 0,
    completed: 0,
    pending: 0,
  });
  const navigate = useNavigate();

  useEffect(() => {
    fetchRfps();
  }, []);

  const fetchRfps = async () => {
    try {
      const response = await rfpAPI.list();
      const rfpData = response.data;
      setRfps(rfpData.slice(0, 5));
      
      setStats({
        total: rfpData.length,
        analyzed: rfpData.filter(r => r.status === 'analyzed' || r.status === 'completed').length,
        completed: rfpData.filter(r => r.status === 'completed').length,
        pending: rfpData.filter(r => r.status === 'uploaded' || r.status === 'analyzing').length,
      });
    } catch (error) {
      toast.error('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  const statCards = [
    { label: 'Total RFPs', value: stats.total, icon: FileText, color: 'blue' },
    { label: 'Analyzed', value: stats.analyzed, icon: TrendingUp, color: 'green' },
    { label: 'Completed', value: stats.completed, icon: CheckCircle, color: 'purple' },
    { label: 'Pending', value: stats.pending, icon: Clock, color: 'yellow' },
  ];

  const getStatusBadge = (status) => {
    const badges = {
      uploaded: 'bg-gray-100 text-gray-700',
      analyzing: 'bg-blue-100 text-blue-700',
      analyzed: 'bg-green-100 text-green-700',
      generating_proposal: 'bg-purple-100 text-purple-700',
      completed: 'bg-emerald-100 text-emerald-700',
      failed: 'bg-red-100 text-red-700',
    };
    return badges[status] || badges.uploaded;
  };

  return (
    <div className="flex h-screen bg-gray-50">
      <Sidebar />
      <div className="flex-1 overflow-auto">
        <div className="p-8" data-testid="dashboard-container">
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">Dashboard</h1>
            <p className="text-gray-600">Overview of your RFP analysis and proposals</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            {statCards.map((stat, index) => {
              const Icon = stat.icon;
              return (
                <div
                  key={index}
                  data-testid={`stat-card-${stat.label.toLowerCase().replace(' ', '-')}`}
                  className="bg-white rounded-xl border border-gray-200 p-6"
                >
                  <div className="flex items-center justify-between mb-4">
                    <div className={`p-3 rounded-lg bg-${stat.color}-50`}>
                      <Icon className={`h-6 w-6 text-${stat.color}-600`} />
                    </div>
                  </div>
                  <p className="text-3xl font-bold text-gray-900 mb-1">{stat.value}</p>
                  <p className="text-sm text-gray-600">{stat.label}</p>
                </div>
              );
            })}
          </div>

          <div className="bg-white rounded-xl border border-gray-200">
            <div className="p-6 border-b border-gray-200 flex items-center justify-between">
              <h2 className="text-xl font-semibold text-gray-900">Recent RFPs</h2>
              <button
                onClick={() => navigate('/rfps')}
                data-testid="view-all-rfps-button"
                className="text-sm text-blue-600 hover:text-blue-700 font-medium"
              >
                View All
              </button>
            </div>

            {loading ? (
              <div className="p-12 text-center">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div>
              </div>
            ) : rfps.length === 0 ? (
              <div className="p-12 text-center">
                <FileText className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-600 mb-4">No RFPs uploaded yet</p>
                <button
                  onClick={() => navigate('/upload')}
                  data-testid="upload-first-rfp-button"
                  className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                >
                  Upload Your First RFP
                </button>
              </div>
            ) : (
              <div className="divide-y divide-gray-200">
                {rfps.map((rfp) => (
                  <div
                    key={rfp.id}
                    data-testid={`rfp-item-${rfp.id}`}
                    onClick={() => navigate(`/rfp/${rfp.id}`)}
                    className="p-6 hover:bg-gray-50 cursor-pointer transition-colors"
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex-1">
                        <h3 className="text-lg font-semibold text-gray-900 mb-1">
                          {rfp.title}
                        </h3>
                        <p className="text-sm text-gray-600 mb-2">{rfp.organization}</p>
                        <div className="flex items-center space-x-4 text-xs text-gray-500">
                          <span>
                            Created: {new Date(rfp.created_at).toLocaleDateString()}
                          </span>
                          {rfp.deadline && <span>Deadline: {rfp.deadline}</span>}
                        </div>
                      </div>
                      <span
                        className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusBadge(
                          rfp.status
                        )}`}
                      >
                        {rfp.status}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};