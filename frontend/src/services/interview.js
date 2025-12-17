import apiClient from './api';

const interviewService = {
  // Get templates
  getTemplates: async () => {
    try {
      const response = await apiClient.get('/questions/templates');
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Get questions for a template
  getQuestions: async (templateId) => {
    try {
      const response = await apiClient.get('/questions', {
        params: { template_id: templateId }
      });
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Start interview
  startInterview: async (templateName) => {
    try {
      const response = await apiClient.post('/interviews/start', {
        template_name: templateName
      });
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Get user interviews
  getUserInterviews: async (status = null, limit = 20, offset = 0) => {
    try {
      const params = { limit, offset };
      if (status) params.status = status;
      
      const response = await apiClient.get('/interviews', { params });
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Get interview details
  getInterview: async (interviewId) => {
    try {
      const response = await apiClient.get(`/interviews/${interviewId}`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Mark interview started
  startInterviewSession: async (interviewId) => {
    try {
      const response = await apiClient.post(`/interviews/${interviewId}/start`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Get interview questions
  getInterviewQuestions: async (interviewId) => {
    try {
      const response = await apiClient.get(`/interviews/${interviewId}/questions`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Get next question
  getNextQuestion: async (interviewId, lastResponse = null) => {
    try {
      const response = await apiClient.post(
        `/interviews/${interviewId}/next-question`,
        { last_response: lastResponse }
      );
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Submit response
  submitResponse: async (interviewId, questionId, responseText, duration, expressionMetrics = null) => {
    try {
      const response = await apiClient.post(
        `/responses/${interviewId}/${questionId}`,
        {
          response_text: responseText,
          duration_seconds: duration,
          expression_metrics: expressionMetrics
        }
      );
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Analyze audio response
  analyzeAudio: async (interviewId, questionId, audioFile) => {
    try {
      const formData = new FormData();
      formData.append('audio_file', audioFile);
      
      const response = await apiClient.post(
        `/responses/${interviewId}/analyze-audio?question_id=${questionId}`,
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        }
      );
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Analyze expression
  analyzeExpression: async (interviewId, frameData, timestamp) => {
    try {
      const response = await apiClient.post(
        `/responses/${interviewId}/analyze-expression`,
        { frame: frameData, timestamp }
      );
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Complete interview
  completeInterview: async (interviewId) => {
    try {
      const response = await apiClient.post(`/interviews/${interviewId}/complete`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Get interview report
  getInterviewReport: async (interviewId) => {
    try {
      const response = await apiClient.get(`/feedback/interview/${interviewId}/report`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Get detailed feedback
  getDetailedFeedback: async (interviewId) => {
    try {
      const response = await apiClient.get(
        `/feedback/interview/${interviewId}/detailed-feedback`
      );
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Export PDF
  exportPDF: async (interviewId) => {
    try {
      const response = await apiClient.post(
        `/feedback/interview/${interviewId}/export-pdf`,
        {},
        { responseType: 'blob' }
      );
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Get user analytics
  getUserAnalytics: async () => {
    try {
      const response = await apiClient.get('/feedback/user/analytics');
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  },

  // Get user progress
  getUserProgress: async (days = 30) => {
    try {
      const response = await apiClient.get('/feedback/user/progress', {
        params: { days }
      });
      return response.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  }
};

export default interviewService;
