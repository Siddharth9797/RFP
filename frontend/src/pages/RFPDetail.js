import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Sidebar } from '../components/Sidebar';
import { rfpAPI, proposalAPI } from '../services/api';
import {
  FileText,
  Calendar,
  Building2,
  TrendingUp,
  CheckCircle,
  AlertCircle,
  Download,
  Loader2,
} from 'lucide-react';
import { toast } from 'sonner';

export const RFPDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [rfp, setRfp] = useState(null);
  const [proposals, setProposals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [generatingProposal, setGeneratingProposal] = useState(false);

  useEffect(() => {
    fetchRFP();
    const interval = setInterval(() => {
      if (rfp?.status === 'analyzing' || rfp?.status === 'generating_proposal') {
        fetchRFP();
      }
    }, 3000);
    return () => clearInterval(interval);
  }, [id, rfp?.status]);

  useEffect(() => {
    if (rfp && (rfp.status === 'analyzed' || rfp.status === 'completed')) {
      fetchProposals();
    }
  }, [rfp?.status]);

  const fetchRFP = async () => {
    try {
      const response = await rfpAPI.get(id);
      setRfp(response.data);
    } catch (error) {
      toast.error('Failed to load RFP');
    } finally {
      setLoading(false);
    }
  };

  const fetchProposals = async () => {
    try {
      const response = await proposalAPI.getForRfp(id);
      setProposals(response.data);
    } catch (error) {
      console.error('Failed to load proposals');
    }
  };

  const handleAnalyze = async () => {
    setAnalyzing(true);
    try {
      await rfpAPI.analyze(id);
      toast.success('Analysis started! This may take a few minutes.');
      setTimeout(fetchRFP, 2000);
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to start analysis');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleGenerateProposal = async () => {
    setGeneratingProposal(true);
    try {
      await proposalAPI.generate(id);
      toast.success('Proposal generation started! This may take a few minutes.');
      setTimeout(fetchRFP, 2000);
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to start proposal generation');
    } finally {
      setGeneratingProposal(false);
    }
  };

  const handleDownloadProposal = async (proposalId) => {
    try {
      const response = await proposalAPI.download(proposalId);
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `proposal_${proposalId}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      toast.success('Proposal downloaded successfully');
    } catch (error) {
      toast.error('Failed to download proposal');
    }
  };

  const getStatusBadge = (status) => {
    const badges = {
      uploaded: { bg: 'bg-gray-100', text: 'text-gray-700', label: 'Uploaded' },
      analyzing: { bg: 'bg-blue-100', text: 'text-blue-700', label: 'Analyzing...' },
      analyzed: { bg: 'bg-green-100', text: 'text-green-700', label: 'Analyzed' },
      generating_proposal: { bg: 'bg-purple-100', text: 'text-purple-700', label: 'Generating Proposal...' },
      completed: { bg: 'bg-emerald-100', text: 'text-emerald-700', label: 'Completed' },
      failed: { bg: 'bg-red-100', text: 'text-red-700', label: 'Failed' },
    };
    return badges[status] || badges.uploaded;
  };

  const getCategoryBadge = (category) => {
    const badges = {
      technical: 'bg-blue-50 text-blue-700 border-blue-200',
      financial: 'bg-green-50 text-green-700 border-green-200',
      compliance: 'bg-purple-50 text-purple-700 border-purple-200',
      other: 'bg-gray-50 text-gray-700 border-gray-200',
    };
    return badges[category] || badges.other;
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

  if (!rfp) {
    return (
      <div className="flex h-screen bg-gray-50">
        <Sidebar />
        <div className="flex-1 flex items-center justify-center">
          <div className="text-center">
            <AlertCircle className="h-12 w-12 text-red-500 mx-auto mb-4" />
            <p className="text-gray-600">RFP not found</p>
          </div>
        </div>
      </div>
    );
  }

  const status = getStatusBadge(rfp.status);
  const analysis = rfp.analysis_result;

  return (
    <div className="flex h-screen bg-gray-50">
      <Sidebar />
      <div className="flex-1 overflow-auto">
        <div className="p-8" data-testid="rfp-detail-page">
          <div className="mb-6">
            <button
              onClick={() => navigate('/rfps')}
              className="text-sm text-gray-600 hover:text-gray-900 mb-4"
            >
              ← Back to RFPs
            </button>
            <div className="flex items-start justify-between">
              <div>
                <h1 className="text-3xl font-bold text-gray-900 mb-2">{rfp.title}</h1>
                <div className="flex items-center space-x-4 text-sm text-gray-600">
                  <div className="flex items-center space-x-2">
                    <Building2 className="h-4 w-4" />
                    <span>{rfp.organization}</span>
                  </div>
                  {rfp.deadline && (
                    <div className="flex items-center space-x-2">
                      <Calendar className="h-4 w-4" />
                      <span>Deadline: {rfp.deadline}</span>
                    </div>
                  )}
                </div>
              </div>
              <span className={`px-4 py-2 rounded-full text-sm font-medium ${status.bg} ${status.text}`}>
                {status.label}
              </span>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 space-y-6">
              {rfp.status === 'uploaded' && (
                <div className="bg-white rounded-xl border border-gray-200 p-6">
                  <h2 className="text-xl font-semibold text-gray-900 mb-4">Ready for Analysis</h2>
                  <p className="text-gray-600 mb-6">
                    This RFP has been uploaded and is ready for AI-powered analysis. Click the button
                    below to start extracting requirements and generating insights.
                  </p>
                  <button
                    onClick={handleAnalyze}
                    data-testid="analyze-rfp-button"
                    disabled={analyzing}
                    className="w-full bg-blue-600 text-white py-3 rounded-lg font-medium hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                  >
                    {analyzing ? (
                      <>
                        <Loader2 className="h-5 w-5 animate-spin" />
                        <span>Starting Analysis...</span>
                      </>
                    ) : (
                      <>
                        <TrendingUp className="h-5 w-5" />
                        <span>Analyze RFP</span>
                      </>
                    )}
                  </button>
                </div>
              )}

              {rfp.status === 'analyzing' && (
                <div className="bg-blue-50 border border-blue-200 rounded-xl p-6">
                  <div className="flex items-center space-x-3 mb-4">
                    <Loader2 className="h-6 w-6 text-blue-600 animate-spin" />
                    <h2 className="text-xl font-semibold text-blue-900">Analysis in Progress</h2>
                  </div>
                  <p className="text-blue-800">
                    Our AI agents are analyzing your RFP document. This typically takes 2-3 minutes.
                  </p>
                </div>
              )}

              {analysis && (
                <div className="bg-white rounded-xl border border-gray-200 p-6">
                  <div className="flex items-center justify-between mb-6">
                    <h2 className="text-xl font-semibold text-gray-900">Analysis Results</h2>
                    <div className="flex items-center space-x-2">
                      <TrendingUp className="h-5 w-5 text-green-600" />
                      <span className="text-2xl font-bold text-green-600">
                        {analysis.compliance_score}%
                      </span>
                      <span className="text-sm text-gray-600">Compliance</span>
                    </div>
                  </div>

                  <div className="mb-6">
                    <h3 className="text-lg font-semibold text-gray-900 mb-3">Extracted Metadata</h3>
                    <div className="bg-gray-50 rounded-lg p-4 space-y-2">
                      <div>
                        <span className="text-sm font-medium text-gray-700">Scope: </span>
                        <span className="text-sm text-gray-600">{analysis.metadata.scope}</span>
                      </div>
                    </div>
                  </div>

                  <div>
                    <h3 className="text-lg font-semibold text-gray-900 mb-3">
                      Requirements ({analysis.requirements.length})
                    </h3>
                    <div className="space-y-3 max-h-96 overflow-y-auto">
                      {analysis.requirements.map((req, index) => (
                        <div
                          key={index}
                          data-testid={`requirement-${index}`}
                          className="border border-gray-200 rounded-lg p-4"
                        >
                          <div className="flex items-start justify-between mb-2">
                            <p className="text-sm text-gray-900 flex-1">{req.requirement_text}</p>
                            <span
                              className={`ml-3 px-2 py-1 rounded text-xs font-medium border ${getCategoryBadge(
                                req.category
                              )}`}
                            >
                              {req.category}
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )}

              {rfp.status === 'analyzed' && (
                <div className="bg-white rounded-xl border border-gray-200 p-6">
                  <h2 className="text-xl font-semibold text-gray-900 mb-4">Generate Proposal</h2>
                  <p className="text-gray-600 mb-6">
                    Analysis complete! Now generate a comprehensive proposal based on the extracted
                    requirements and our technical capabilities.
                  </p>
                  <button
                    onClick={handleGenerateProposal}
                    data-testid="generate-proposal-button"
                    disabled={generatingProposal}
                    className="w-full bg-green-600 text-white py-3 rounded-lg font-medium hover:bg-green-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                  >
                    {generatingProposal ? (
                      <>
                        <Loader2 className="h-5 w-5 animate-spin" />
                        <span>Generating Proposal...</span>
                      </>
                    ) : (
                      <>
                        <FileText className="h-5 w-5" />
                        <span>Generate Proposal</span>
                      </>
                    )}
                  </button>
                </div>
              )}

              {rfp.status === 'generating_proposal' && (
                <div className="bg-purple-50 border border-purple-200 rounded-xl p-6">
                  <div className="flex items-center space-x-3 mb-4">
                    <Loader2 className="h-6 w-6 text-purple-600 animate-spin" />
                    <h2 className="text-xl font-semibold text-purple-900">
                      Generating Proposal
                    </h2>
                  </div>
                  <p className="text-purple-800">
                    Our AI agents are creating your proposal. This typically takes 2-3 minutes.
                  </p>
                </div>
              )}

              {proposals.length > 0 && (
                <div className="bg-white rounded-xl border border-gray-200 p-6">
                  <h2 className="text-xl font-semibold text-gray-900 mb-4">Generated Proposals</h2>
                  <div className="space-y-4">
                    {proposals.map((proposal) => (
                      <div
                        key={proposal.id}
                        data-testid={`proposal-${proposal.id}`}
                        className="border border-gray-200 rounded-lg p-4 hover:bg-gray-50 transition-colors"
                      >
                        <div className="flex items-center justify-between">
                          <div className="flex-1">
                            <div className="flex items-center space-x-2 mb-2">
                              <CheckCircle className="h-5 w-5 text-green-600" />
                              <h3 className="font-semibold text-gray-900">Proposal Ready</h3>
                            </div>
                            <p className="text-sm text-gray-600">
                              Generated: {new Date(proposal.created_at).toLocaleString()}
                            </p>
                          </div>
                          <div className="flex space-x-2">
                            <button
                              onClick={() => navigate(`/proposal/${proposal.id}`)}
                              data-testid={`view-proposal-${proposal.id}`}
                              className="px-4 py-2 border border-gray-300 rounded-lg text-sm font-medium text-gray-700 hover:bg-gray-50 transition-colors"
                            >
                              View
                            </button>
                            <button
                              onClick={() => handleDownloadProposal(proposal.id)}
                              data-testid={`download-proposal-${proposal.id}`}
                              className="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm font-medium hover:bg-blue-700 transition-colors flex items-center space-x-2"
                            >
                              <Download className="h-4 w-4" />
                              <span>Download PDF</span>
                            </button>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            <div className="space-y-6">
              <div className="bg-white rounded-xl border border-gray-200 p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Document Info</h3>
                <div className="space-y-3 text-sm">
                  <div>
                    <p className="text-gray-500 mb-1">Created</p>
                    <p className="text-gray-900 font-medium">
                      {new Date(rfp.created_at).toLocaleString()}
                    </p>
                  </div>
                  <div>
                    <p className="text-gray-500 mb-1">Status</p>
                    <p className="text-gray-900 font-medium">{rfp.status}</p>
                  </div>
                  {rfp.filename && (
                    <div>
                      <p className="text-gray-500 mb-1">Original File</p>
                      <p className="text-gray-900 font-medium truncate">{rfp.filename}</p>
                    </div>
                  )}
                </div>
              </div>

              {analysis && analysis.technical_capabilities && analysis.technical_capabilities.length > 0 && (
                <div className="bg-white rounded-xl border border-gray-200 p-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">
                    Matched Capabilities
                  </h3>
                  <div className="space-y-3">
                    {analysis.technical_capabilities.slice(0, 5).map((cap, index) => (
                      <div key={index} className="pb-3 border-b border-gray-200 last:border-0">
                        <p className="text-sm font-medium text-gray-900">{cap.capability}</p>
                        <p className="text-xs text-gray-500 mt-1">Confidence: {cap.match_confidence}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};