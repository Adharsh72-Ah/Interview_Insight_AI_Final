import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { toast } from 'react-toastify';
import { useAuth } from '../hooks/useAuth';
import interviewService from '../services/interview';
import LoadingSpinner from '../components/LoadingSpinner';

const Dashboard = () => {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [templates, setTemplates] = useState([]);
  const [interviews, setInterviews] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [analytics, setAnalytics] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [templatesData, interviewsData, analyticsData] = await Promise.all([
          interviewService.getTemplates(),
          interviewService.getUserInterviews(),
          interviewService.getUserAnalytics()
        ]);

        setTemplates(templatesData);
        setInterviews(interviewsData);
        setAnalytics(analyticsData);
      } catch (error) {
        console.error('Error fetching data:', error);
      } finally {
        setIsLoading(false);
      }
    };

    fetchData();
  }, []);

  const handleStartInterview = async (templateName) => {
    try {
      const interview = await interviewService.startInterview(templateName);
      toast.success(`Starting ${templateName} interview...`);
      navigate(`/interview/${interview.id}`);
    } catch (error) {
      console.error('Error starting interview:', error);
      // Show user-friendly error for sequential validation
      if (error.response?.status === 403) {
        toast.error(error.response.data.detail || 'You must complete previous interviews first', {
          autoClose: 5000
        });
      } else {
        toast.error('Error starting interview: ' + (error.response?.data?.detail || 'Please try again'));
      }
    }
  };

  const handleViewReport = (interviewId) => {
    navigate(`/report/${interviewId}`);
  };

  if (isLoading) {
    return <LoadingSpinner message="Loading dashboard..." />;
  }

  const statusColor = {
    completed: 'bg-green-100 text-green-800',
    in_progress: 'bg-blue-100 text-blue-800',
    pending: 'bg-yellow-100 text-yellow-800',
    abandoned: 'bg-red-100 text-red-800'
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-6 flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
            <p className="text-gray-600">Welcome, {user?.full_name}!</p>
          </div>
          <button
            onClick={logout}
            className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition"
          >
            Logout
          </button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Analytics */}
        {analytics && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
            <div className="bg-white p-6 rounded-lg shadow">
              <p className="text-gray-600 text-sm">Total Interviews</p>
              <p className="text-3xl font-bold text-blue-600">{analytics.total_interviews}</p>
            </div>
            <div className="bg-white p-6 rounded-lg shadow">
              <p className="text-gray-600 text-sm">Avg Confidence</p>
              <p className="text-3xl font-bold text-green-600">{analytics.average_confidence.toFixed(1)}</p>
            </div>
            <div className="bg-white p-6 rounded-lg shadow">
              <p className="text-gray-600 text-sm">Avg Fluency</p>
              <p className="text-3xl font-bold text-purple-600">{analytics.average_fluency.toFixed(1)}</p>
            </div>
            <div className="bg-white p-6 rounded-lg shadow">
              <p className="text-gray-600 text-sm">Avg Expression</p>
              <p className="text-3xl font-bold text-pink-600">{analytics.average_expression.toFixed(1)}</p>
            </div>
          </div>
        )}

        {/* Start New Interview */}
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Start New Interview</h2>
          <p className="text-gray-600 text-sm mb-4">
            💡 <strong>Note:</strong> Interviews must be completed in order: HR → Technical → Managerial
          </p>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {templates.map((template, index) => {
              // Check if user has completed previous interviews
              const templateSequence = ["HR", "Technical", "Managerial"];
              const currentIndex = templateSequence.indexOf(template.name);
              let isLocked = false;
              let lockReason = '';
              
              if (currentIndex > 0) {
                // Check if previous template is completed
                const prevTemplate = templateSequence[currentIndex - 1];
                const prevCompleted = interviews.some(
                  i => i.template_name === prevTemplate && i.status === 'completed'
                );
                
                if (!prevCompleted) {
                  isLocked = true;
                  lockReason = `Complete ${prevTemplate} interview first`;
                }
              }
              
              return (
                <div key={template.id} className={`bg-white p-6 rounded-lg shadow hover:shadow-lg transition ${isLocked ? 'opacity-60' : ''}`}>
                  <div className="flex items-center justify-between mb-2">
                    <h3 className="text-lg font-semibold text-gray-900">{template.name}</h3>
                    {isLocked && <span className="text-2xl">🔒</span>}
                  </div>
                  <p className="text-gray-600 text-sm mb-4">{template.description}</p>
                  <p className="text-gray-600 text-xs mb-4">
                    📝 {template.question_count} questions • ⏱️ {Math.floor(template.total_time / 60)} min
                  </p>
                  {isLocked && (
                    <p className="text-red-600 text-xs mb-4 font-semibold">
                      🔒 {lockReason}
                    </p>
                  )}
                  <button
                    onClick={() => handleStartInterview(template.name)}
                    disabled={isLocked}
                    className={`w-full py-2 rounded-lg font-semibold transition ${
                      isLocked 
                        ? 'bg-gray-300 text-gray-500 cursor-not-allowed' 
                        : 'bg-blue-600 text-white hover:bg-blue-700'
                    }`}
                  >
                    {isLocked ? 'Locked' : 'Start Interview'}
                  </button>
                </div>
              );
            })}
          </div>
        </div>

        {/* Previous Interviews */}
        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Interview History</h2>
          {interviews.length === 0 ? (
            <div className="bg-gray-100 p-8 rounded-lg text-center text-gray-600">
              No interviews yet. Start your first interview!
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-4">
              {interviews.map(interview => (
                <div key={interview.id} className="bg-white p-6 rounded-lg shadow">
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <div className="flex items-center gap-4 mb-2">
                        <h3 className="text-lg font-semibold text-gray-900">{interview.template_name}</h3>
                        <span className={`px-3 py-1 rounded-full text-xs font-semibold ${statusColor[interview.status]}`}>
                          {interview.status.toUpperCase()}
                        </span>
                      </div>
                      <p className="text-gray-600 text-sm">
                        {interview.created_at && new Date(interview.created_at).toLocaleDateString()} at {new Date(interview.created_at).toLocaleTimeString()}
                      </p>
                      {interview.total_score && (
                        <p className="text-gray-600 text-sm">Score: <span className="font-bold text-blue-600">{interview.total_score.toFixed(1)}/100</span></p>
                      )}
                    </div>
                    {interview.status === 'completed' && (
                      <button
                        onClick={() => handleViewReport(interview.id)}
                        className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition"
                      >
                        View Report
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
};

export default Dashboard;
