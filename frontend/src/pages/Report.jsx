import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import interviewService from '../services/interview';
import LoadingSpinner from '../components/LoadingSpinner';

const Report = () => {
  const { interviewId } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();

  const [report, setReport] = useState(null);
  const [detailedFeedback, setDetailedFeedback] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isExporting, setIsExporting] = useState(false);

  useEffect(() => {
    const fetchReport = async () => {
      try {
        const [reportData, feedbackData] = await Promise.all([
          interviewService.getInterviewReport(interviewId),
          interviewService.getDetailedFeedback(interviewId)
        ]);

        setReport(reportData);
        setDetailedFeedback(feedbackData);
      } catch (error) {
        console.error('Error fetching report:', error);
      } finally {
        setIsLoading(false);
      }
    };

    fetchReport();
  }, [interviewId]);

  const handleExportPDF = async () => {
    setIsExporting(true);
    try {
      const blob = await interviewService.exportPDF(interviewId);
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `interview-report-${interviewId}.pdf`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Error exporting PDF:', error);
    } finally {
      setIsExporting(false);
    }
  };

  if (isLoading) {
    return <LoadingSpinner message="Loading report..." />;
  }

  if (!report) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <p className="text-gray-600">Report not found</p>
          <button
            onClick={() => navigate('/dashboard')}
            className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  const { metrics } = report;
  const overallGrade = metrics?.overall_score >= 80 ? 'A' : metrics?.overall_score >= 70 ? 'B' : metrics?.overall_score >= 60 ? 'C' : 'D';

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-6xl mx-auto px-4 py-6 flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Interview Report</h1>
            <p className="text-gray-600">{report.template} • {new Date(report.created_at).toLocaleDateString()}</p>
          </div>
          <div className="flex gap-2">
            <button
              onClick={handleExportPDF}
              disabled={isExporting}
              className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 transition"
            >
              {isExporting ? 'Exporting...' : '📥 Export PDF'}
            </button>
            <button
              onClick={() => navigate('/dashboard')}
              className="px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition"
            >
              Back to Dashboard
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-4 py-8">
        {/* Overall Score */}
        <div className="bg-white p-8 rounded-lg shadow mb-8">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-lg mb-2">Overall Score</p>
              <p className="text-5xl font-bold text-blue-600 mb-2">{metrics?.overall_score?.toFixed(1) || 0}/100</p>
              <p className="text-gray-600">Grade: <span className="font-bold text-lg">{overallGrade}</span></p>
            </div>
            <div className="relative w-40 h-40">
              <svg className="transform -rotate-90 w-40 h-40">
                <circle
                  cx="80"
                  cy="80"
                  r="70"
                  stroke="#e5e7eb"
                  strokeWidth="10"
                  fill="none"
                />
                <circle
                  cx="80"
                  cy="80"
                  r="70"
                  stroke="#3b82f6"
                  strokeWidth="10"
                  fill="none"
                  strokeDasharray={`${440 * (metrics?.overall_score / 100)} 440`}
                  strokeLinecap="round"
                />
              </svg>
              <div className="absolute inset-0 flex items-center justify-center">
                <span className="text-2xl font-bold">{overallGrade}</span>
              </div>
            </div>
          </div>
        </div>

        {/* Performance Metrics */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-white p-6 rounded-lg shadow">
            <p className="text-gray-600 text-sm mb-2">Confidence</p>
            <p className="text-3xl font-bold text-green-600">{metrics?.confidence_score?.toFixed(1) || 0}</p>
            <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-green-600 h-2 rounded-full"
                style={{ width: `${Math.min(metrics?.confidence_score || 0, 100)}%` }}
              />
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow">
            <p className="text-gray-600 text-sm mb-2">Fluency</p>
            <p className="text-3xl font-bold text-purple-600">{metrics?.fluency_score?.toFixed(1) || 0}</p>
            <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-purple-600 h-2 rounded-full"
                style={{ width: `${Math.min(metrics?.fluency_score || 0, 100)}%` }}
              />
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow">
            <p className="text-gray-600 text-sm mb-2">Relevance</p>
            <p className="text-3xl font-bold text-orange-600">{metrics?.relevance_score?.toFixed(1) || 0}</p>
            <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-orange-600 h-2 rounded-full"
                style={{ width: `${Math.min(metrics?.relevance_score || 0, 100)}%` }}
              />
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow">
            <p className="text-gray-600 text-sm mb-2">Expression</p>
            <p className="text-3xl font-bold text-pink-600">{metrics?.expression_score?.toFixed(1) || 0}</p>
            <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-pink-600 h-2 rounded-full"
                style={{ width: `${Math.min(metrics?.expression_score || 0, 100)}%` }}
              />
            </div>
          </div>
        </div>

        {/* Feedback */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2">
            <div className="bg-white p-8 rounded-lg shadow mb-8">
              <h2 className="text-2xl font-bold text-gray-900 mb-4">💬 Overall Assessment</h2>
              <p className="text-gray-700 leading-relaxed">{report.feedback?.overall_assessment}</p>
            </div>

            {/* Strengths */}
            <div className="bg-green-50 border border-green-200 p-8 rounded-lg shadow mb-8">
              <h3 className="text-xl font-bold text-green-900 mb-4">✅ Strengths</h3>
              <ul className="space-y-2">
                {report.feedback?.strengths?.map((strength, idx) => (
                  <li key={idx} className="text-green-800">• {strength}</li>
                ))}
              </ul>
            </div>

            {/* Areas for Improvement */}
            <div className="bg-amber-50 border border-amber-200 p-8 rounded-lg shadow">
              <h3 className="text-xl font-bold text-amber-900 mb-4">📈 Areas for Improvement</h3>
              <ul className="space-y-2">
                {report.feedback?.areas_for_improvement?.map((area, idx) => (
                  <li key={idx} className="text-amber-800">• {area}</li>
                ))}
              </ul>
            </div>
          </div>

          {/* Recommendations Sidebar */}
          <div>
            <div className="bg-blue-50 border border-blue-200 p-6 rounded-lg shadow sticky top-4">
              <h3 className="text-lg font-bold text-blue-900 mb-4">🎯 Recommendations</h3>
              <ul className="space-y-3">
                {report.feedback?.recommendations?.map((rec, idx) => (
                  <li key={idx} className="text-sm text-blue-800 flex gap-2">
                    <span className="font-bold">→</span>
                    <span>{rec}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>

        {/* Detailed Question Feedback */}
        {detailedFeedback?.question_feedback && (
          <div className="mt-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">📋 Question-by-Question Feedback</h2>
            <div className="space-y-6">
              {detailedFeedback.question_feedback.map((q, idx) => (
                <div key={idx} className="bg-white p-6 rounded-lg shadow">
                  <p className="text-gray-600 text-sm mb-2">Question {idx + 1}</p>
                  <p className="font-semibold text-gray-900 mb-4">{q.response_text}</p>
                  <div className="grid grid-cols-3 gap-4 mb-4">
                    <div>
                      <p className="text-gray-600 text-xs">Confidence</p>
                      <p className="text-lg font-bold text-green-600">{(q.confidence || 0).toFixed(1)}</p>
                    </div>
                    <div>
                      <p className="text-gray-600 text-xs">Fluency</p>
                      <p className="text-lg font-bold text-purple-600">{(q.fluency || 0).toFixed(1)}</p>
                    </div>
                    <div>
                      <p className="text-gray-600 text-xs">Relevance</p>
                      <p className="text-lg font-bold text-orange-600">{(q.relevance || 0).toFixed(1)}</p>
                    </div>
                  </div>
                  {q.feedback && <p className="text-gray-700 text-sm italic">{q.feedback}</p>}
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  );
};

export default Report;
