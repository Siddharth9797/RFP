import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Sidebar } from '../components/Sidebar';
import { proposalAPI } from '../services/api';
import { Download, FileText, AlertCircle } from 'lucide-react';
import { toast } from 'sonner';

export const ProposalViewer = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [proposal, setProposal] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchProposal();
  }, [id]);

  const fetchProposal = async () => {
    try {
      const response = await proposalAPI.get(id);
      setProposal(response.data);
    } catch (error) {
      toast.error('Failed to load proposal');
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = async () => {
    try {
      const response = await proposalAPI.download(id);
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `proposal_${id}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      toast.success('Proposal downloaded successfully');
    } catch (error) {
      toast.error('Failed to download proposal');
    }
  };

  if (loading) {
    return (
      <div className="flex h-screen bg-gray-50">
        <Sidebar />
        <div className="flex-1 flex items-center justify-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        </div>
      </div>
    );
  }

  if (!proposal) {
    return (
      <div className="flex h-screen bg-gray-50">
        <Sidebar />
        <div className="flex-1 flex items-center justify-center">
          <div className="text-center">
            <AlertCircle className="h-12 w-12 text-red-500 mx-auto mb-4" />
            <p className="text-gray-600">Proposal not found</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-screen bg-gray-50">
      <Sidebar />
      <div className="flex-1 overflow-auto">
        <div className="max-w-5xl mx-auto p-8" data-testid="proposal-viewer-page">
          <div className="mb-6">
            <button
              onClick={() => navigate(`/rfp/${proposal.rfp_id}`)}
              className="text-sm text-gray-600 hover:text-gray-900 mb-4"
            >
              ← Back to RFP
            </button>
            <div className="flex items-start justify-between">
              <div className="flex items-center space-x-3">
                <FileText className="h-8 w-8 text-blue-600" />
                <div>
                  <h1 className="text-3xl font-bold text-gray-900">Proposal</h1>
                  <p className="text-sm text-gray-600">
                    Generated: {new Date(proposal.created_at).toLocaleString()}
                  </p>
                </div>
              </div>
              <button
                onClick={handleDownload}
                data-testid="download-proposal-button"
                className="px-6 py-3 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition-colors flex items-center space-x-2"
              >
                <Download className="h-5 w-5" />
                <span>Download PDF</span>
              </button>
            </div>
          </div>

          <div className="bg-white rounded-xl border border-gray-200">
            <div className="p-8 space-y-8">
              <section data-testid="executive-summary-section">
                <h2 className="text-2xl font-bold text-gray-900 mb-4 pb-2 border-b-2 border-blue-600">
                  Executive Summary
                </h2>
                <div className="prose prose-sm max-w-none text-gray-700 whitespace-pre-wrap">
                  {proposal.executive_summary}
                </div>
              </section>

              <section data-testid="technical-section">
                <h2 className="text-2xl font-bold text-gray-900 mb-4 pb-2 border-b-2 border-blue-600">
                  Technical Approach
                </h2>
                <div className="prose prose-sm max-w-none text-gray-700 whitespace-pre-wrap">
                  {proposal.technical_section}
                </div>
              </section>

              <section data-testid="pricing-section">
                <h2 className="text-2xl font-bold text-gray-900 mb-4 pb-2 border-b-2 border-blue-600">
                  Pricing
                </h2>
                <div className="prose prose-sm max-w-none text-gray-700 whitespace-pre-wrap">
                  {proposal.pricing}
                </div>
              </section>

              {proposal.compliance_matrix && (
                <section data-testid="compliance-section">
                  <h2 className="text-2xl font-bold text-gray-900 mb-4 pb-2 border-b-2 border-blue-600">
                    Compliance Matrix
                  </h2>
                  <div className="prose prose-sm max-w-none text-gray-700 whitespace-pre-wrap">
                    {proposal.compliance_matrix}
                  </div>
                </section>
              )}

              {proposal.timeline && (
                <section data-testid="timeline-section">
                  <h2 className="text-2xl font-bold text-gray-900 mb-4 pb-2 border-b-2 border-blue-600">
                    Project Timeline
                  </h2>
                  <div className="prose prose-sm max-w-none text-gray-700 whitespace-pre-wrap">
                    {proposal.timeline}
                  </div>
                </section>
              )}
            </div>
          </div>

          <div className="mt-6 bg-blue-50 border border-blue-200 rounded-lg p-4">
            <p className="text-sm text-blue-800">
              <strong>Note:</strong> This proposal was automatically generated by our AI multi-agent
              system. Please review all sections carefully before submission.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};