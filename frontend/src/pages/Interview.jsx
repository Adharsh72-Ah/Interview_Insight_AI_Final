import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { toast } from 'react-toastify';
import { useAuth } from '../hooks/useAuth';
import interviewService from '../services/interview';
import Webcam from '../components/Webcam';
import Microphone from '../components/Microphone';
import Timer from '../components/Timer';
import LoadingSpinner from '../components/LoadingSpinner';

const Interview = () => {
  const { interviewId } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();

  const [interview, setInterview] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [currentQuestion, setCurrentQuestion] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isRecording, setIsRecording] = useState(false);
  const [webcamActive, setWebcamActive] = useState(false);
  const [responseText, setResponseText] = useState('');
  const [timeLeft, setTimeLeft] = useState(120);
  const [startTime, setStartTime] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const recordedAudioRef = useRef(null);
  const hasInitialized = useRef(false); // Prevent double initialization

  // Initialize interview
  useEffect(() => {
    // Skip if already initialized (React StrictMode runs effects twice)
    if (hasInitialized.current) return;
    
    const initInterview = async () => {
      hasInitialized.current = true;
      
      try {
        // Get interview details
        const interviewData = await interviewService.getInterview(interviewId);
        setInterview(interviewData);

        // Mark interview as started if pending (ignore if already started)
        if (interviewData.status === 'pending') {
          try {
            await interviewService.startInterviewSession(interviewId);
          } catch (error) {
            // Ignore "already started" error (happens in React StrictMode)
            const errorMessage = error?.response?.data?.detail || error?.detail || '';
            if (!errorMessage.toLowerCase().includes('already started')) {
              throw error;
            }
            // Silently ignore duplicate start request
          }
        }

        // Load all questions
        const questionsData = await interviewService.getInterviewQuestions(interviewId);
        setQuestions(questionsData.questions || []);
        
        // Set first question
        if (questionsData.questions && questionsData.questions.length > 0) {
          setCurrentQuestion(questionsData.questions[0]);
          setTimeLeft(questionsData.questions[0].time_limit || 120);
        }
      } catch (error) {
        console.error('Error initializing interview:', error);
        toast.error('Error loading interview. Redirecting to dashboard...');
        navigate('/dashboard');
      } finally {
        setIsLoading(false);
      }
    };

    initInterview();
  }, [interviewId, navigate]);

  const handleStartRecording = () => {
    setIsRecording(true);
    setWebcamActive(true);
    setStartTime(Date.now());
    setResponseText('');
    recordedAudioRef.current = null;
  };

  const handleStopRecording = (audioBlob, duration) => {
    setIsRecording(false);
    recordedAudioRef.current = { blob: audioBlob, duration };
    
    // Create audio URL for playback
    if (audioBlob) {
      const audioUrl = URL.createObjectURL(audioBlob);
      recordedAudioRef.current.url = audioUrl;
    }
    
    // Prompt user to type response (since audio transcription requires Whisper API)
    const response = prompt('Audio recorded! Please type your response here (or we can transcribe the audio if Whisper API is configured):');
    if (response) {
      setResponseText(response);
    }
  };

  const handleSubmitResponse = async () => {
    if (!responseText.trim()) {
      toast.warning('Please provide a response before submitting');
      return;
    }

    setIsSubmitting(true);

    try {
      const duration = startTime ? (Date.now() - startTime) / 1000 : timeLeft;
      
      // Submit response
      await interviewService.submitResponse(
        interviewId,
        currentQuestion.id,
        responseText,
        duration,
        null // expression metrics
      );

      toast.success('Response submitted successfully!');

      // Move to next question
      const nextIndex = currentQuestionIndex + 1;
      if (nextIndex < questions.length) {
        setCurrentQuestionIndex(nextIndex);
        setCurrentQuestion(questions[nextIndex]);
        setTimeLeft(questions[nextIndex].time_limit || 120);
        setResponseText('');
        setWebcamActive(false);
        setIsRecording(false);
        setStartTime(null);
      } else {
        // All questions completed
        await completeInterview();
      }
    } catch (error) {
      console.error('Error submitting response:', error);
      toast.error('Error submitting response: ' + (error.detail || 'Please try again'));
    } finally {
      setIsSubmitting(false);
    }
  };

  const completeInterview = async () => {
    try {
      await interviewService.completeInterview(interviewId);
      toast.success('🎉 Interview completed! Redirecting to your report...', {
        autoClose: 2000
      });
      setTimeout(() => {
        navigate(`/report/${interviewId}`);
      }, 2000);
    } catch (error) {
      console.error('Error completing interview:', error);
      toast.error('Error completing interview. Please try again.');
    }
  };

  const handleAbandonInterview = () => {
    if (window.confirm('Are you sure you want to abandon this interview? Progress will not be saved.')) {
      navigate('/dashboard');
    }
  };

  if (isLoading) {
    return <LoadingSpinner message="Loading interview..." />;
  }

  if (!currentQuestion) {
    return <LoadingSpinner message="Preparing question..." />;
  }

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">{interview?.template_name} Interview</h1>
            <p className="text-gray-600">Question {currentQuestionIndex + 1} of {questions.length}</p>
          </div>
          <button
            onClick={handleAbandonInterview}
            className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition"
          >
            Abandon Interview
          </button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Timer */}
            <Timer
              totalSeconds={timeLeft}
              onTimeUp={() => {
                if (responseText.trim()) {
                  handleSubmitResponse();
                } else {
                  toast.warning('⏰ Time is up! Please submit your response.');
                }
              }}
              isActive={isRecording}
              showWarning
            />

            {/* Question */}
            <div className="bg-white p-8 rounded-lg shadow">
              <p className="text-gray-600 text-sm mb-4">QUESTION</p>
              <h2 className="text-2xl font-bold text-gray-900 mb-4">{currentQuestion.question_text}</h2>
              {currentQuestion.is_follow_up && (
                <p className="text-blue-600 text-sm italic">This is a follow-up question based on your previous response.</p>
              )}
            </div>

            {/* Webcam */}
            <div>
              <p className="text-gray-600 text-sm mb-2">Your Video</p>
              <Webcam
                isActive={webcamActive}
                className="w-full aspect-video"
                onFrame={(frameData) => {
                  // TODO: Send to expression analysis
                }}
              />
            </div>

            {/* Response Input */}
            <div>
              <p className="text-gray-600 text-sm mb-2">Your Response</p>
              {!isRecording ? (
                <div className="bg-white p-6 rounded-lg shadow">
                  <textarea
                    value={responseText}
                    onChange={(e) => setResponseText(e.target.value)}
                    placeholder="Type your answer here or click 'Start Recording' to speak..."
                    className="w-full h-32 p-4 border border-gray-300 rounded-lg resize-none focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                  
                  {/* Audio playback if available */}
                  {recordedAudioRef.current?.url && (
                    <div className="mt-3 p-3 bg-blue-50 border border-blue-200 rounded-lg">
                      <p className="text-sm text-blue-800 mb-2">🎵 Recorded Audio:</p>
                      <audio controls className="w-full" src={recordedAudioRef.current.url}>
                        Your browser does not support audio playback.
                      </audio>
                    </div>
                  )}
                  
                  <div className="mt-4 flex gap-2">
                    <button
                      onClick={handleStartRecording}
                      className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
                    >
                      🎤 {recordedAudioRef.current ? 'Re-record' : 'Start Recording'}
                    </button>
                    <button
                      onClick={handleSubmitResponse}
                      disabled={isSubmitting || !responseText.trim()}
                      className="flex-1 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition"
                    >
                      {isSubmitting ? 'Submitting...' : 'Submit Response'}
                    </button>
                  </div>
                </div>
              ) : (
                <div className="bg-white p-6 rounded-lg shadow">
                  <Microphone
                    isActive={isRecording}
                    onStop={handleStopRecording}
                    maxDuration={timeLeft}
                  />
                </div>
              )}
            </div>
          </div>

          {/* Sidebar - Metrics */}
          <div className="space-y-6">
            {/* Progress */}
            <div className="bg-white p-6 rounded-lg shadow">
              <p className="text-gray-600 text-sm mb-4">PROGRESS</p>
              <div className="w-full h-2 bg-gray-200 rounded-full overflow-hidden">
                <div
                  className="h-full bg-blue-600 transition-all"
                  style={{ width: `${((currentQuestionIndex + 1) / questions.length) * 100}%` }}
                />
              </div>
              <p className="text-gray-600 text-xs mt-2">{currentQuestionIndex + 1}/{questions.length} completed</p>
            </div>

            {/* Tips */}
            {/* Tips */}
            <div className="bg-blue-50 border border-blue-200 p-6 rounded-lg">
              <p className="font-semibold text-blue-900 mb-3">💡 Tips</p>
              <ul className="space-y-2 text-sm text-blue-800">
                <li>✓ Speak clearly and confidently</li>
                <li>✓ Maintain eye contact with camera</li>
                <li>✓ Give specific examples</li>
                <li>✓ Take a moment to think before speaking</li>
              </ul>
            </div>

            {/* Analysis - Removed for simplicity */}            {/* Analysis - Removed for simplicity */}
          </div>
        </div>
      </main>
    </div>
  );
};

export default Interview;
