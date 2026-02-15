import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Sidebar } from '../components/Sidebar';
import { rfpAPI } from '../services/api';
import { FileText, Search } from 'lucide-react';
import { toast } from 'sonner';

export const RFPList = () => {
  const [rfps, setRfps] = useState([]);
  const [filteredRfps, setFilteredRfps] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    fetchRfps();
  }, []);

  useEffect(() => {
    if (searchTerm) {
      const filtered = rfps.filter(
        (rfp) =>
          rfp.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
          rfp.organization.toLowerCase().includes(searchTerm.toLowerCase())
      );
      setFilteredRfps(filtered);
    } else {
      setFilteredRfps(rfps);
    }
  }, [searchTerm, rfps]);

  const fetchRfps = async () => {
    try {
      const response = await rfpAPI.list();
      setRfps(response.data);
      setFilteredRfps(response.data);
    } catch (error) {
      toast.error('Failed to load RFPs');
    } finally {
      setLoading(false);
    }
  };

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
        <div className="p-8" data-testid="rfp-list-page">
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">My RFPs</h1>
            <p className="text-gray-600">View and manage all your RFP documents</p>
          </div>

          <div className="mb-6">
            <div className="relative max-w-md">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
              <input
                type="text"
                data-testid="search-rfps-input"
                placeholder="Search RFPs..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
          </div>

          <div className="bg-white rounded-xl border border-gray-200">
            {loading ? (
              <div className="p-12 text-center">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div>
              </div>
            ) : filteredRfps.length === 0 ? (
              <div className="p-12 text-center">
                <FileText className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-600 mb-4">
                  {searchTerm ? 'No RFPs found matching your search' : 'No RFPs uploaded yet'}
                </p>
                {!searchTerm && (
                  <button
                    onClick={() => navigate('/upload')}
                    data-testid="upload-first-rfp-button"
                    className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                  >
                    Upload Your First RFP
                  </button>
                )}
              </div>
            ) : (
              <div className="divide-y divide-gray-200">
                {filteredRfps.map((rfp) => (
                  <div
                    key={rfp.id}
                    data-testid={`rfp-list-item-${rfp.id}`}
                    onClick={() => navigate(`/rfp/${rfp.id}`)}
                    className="p-6 hover:bg-gray-50 cursor-pointer transition-colors"
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex-1">
                        <div className="flex items-start justify-between mb-2">
                          <h3 className="text-lg font-semibold text-gray-900">{rfp.title}</h3>
                          <span
                            className={`ml-4 px-3 py-1 rounded-full text-xs font-medium whitespace-nowrap ${getStatusBadge(
                              rfp.status
                            )}`}
                          >
                            {rfp.status}
                          </span>
                        </div>
                        <p className="text-sm text-gray-600 mb-2">{rfp.organization}</p>
                        <div className="flex items-center space-x-4 text-xs text-gray-500">
                          <span>Created: {new Date(rfp.created_at).toLocaleDateString()}</span>
                          {rfp.deadline && <span>Deadline: {rfp.deadline}</span>}
                        </div>
                      </div>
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