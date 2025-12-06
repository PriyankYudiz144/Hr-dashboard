import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

// Log API base URL on load
console.log('API Service initialized with base URL:', API_BASE_URL);

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      try {
        const tokenData = JSON.parse(token);
        config.headers.Authorization = `Bearer ${tokenData.access_token || tokenData}`;
      } catch (e) {
        config.headers.Authorization = `Bearer ${token}`;
      }
    }
    // Log request for debugging
    console.log('API Request:', {
      method: config.method?.toUpperCase(),
      url: config.url,
      baseURL: config.baseURL,
      fullURL: `${config.baseURL}${config.url}`,
      data: config.data
    });
    return config;
  },
  (error) => {
    console.error('Request Error:', error);
    return Promise.reject(error);
  }
);

// Handle response errors
api.interceptors.response.use(
  (response) => {
    console.log('API Response:', {
      status: response.status,
      url: response.config.url,
      data: response.data
    });
    return response;
  },
  (error) => {
    // Enhanced error logging
    const errorDetails = {
      message: error.message,
      status: error.response?.status,
      statusText: error.response?.statusText,
      url: error.config?.url,
      baseURL: error.config?.baseURL,
      fullURL: error.config ? `${error.config.baseURL}${error.config.url}` : 'unknown',
      data: error.response?.data,
      networkError: !error.response,
      code: error.code
    };
    
    console.error('API Error Details:', errorDetails);
    
    // Network error (backend not reachable)
    if (!error.response) {
      console.error('❌ Backend server is not reachable!');
      console.error('Please ensure the backend server is running on:', API_BASE_URL);
      console.error('Error code:', error.code);
      console.error('Error message:', error.message);
      
      // Show user-friendly error
      if (error.code === 'ECONNREFUSED' || error.code === 'ERR_NETWORK') {
        alert('Cannot connect to the server. Please ensure the backend is running on ' + API_BASE_URL);
      }
    }
    
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth APIs
export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials),
  register: (userData) => api.post('/auth/register', userData),
  getCurrentUser: () => api.get('/auth/me'),
  logout: () => api.post('/auth/logout'),
  requestForgotPassword: (data) => api.post('/auth/request-forgot-password', data),
  verifyEmail: (data) => api.post('/auth/verify-email', data),
  resetPassword: (data) => api.post('/auth/reset-password', data),
  resendOtp: (data) => api.post('/auth/resend-otp', data),
};

// User APIs
export const userAPI = {
  getCurrentUserProfile: () => api.get('/users/me'),
  getUsers: (params) => api.get('/users/get_users', { params }),
  getUserById: (userId) => api.get(`/users/${userId}`),
  updateRoleAssigned: (data) => api.put('/users/update_role_assigned', data),
};

// Meeting APIs
export const meetingAPI = {
  getMeetings: (params) => api.get('/meetings/get_meetings', { params }),
  getMeetingById: (meetingId) => api.get(`/meetings/get_meeting/${meetingId}`),
  createMeeting: (data) => api.post('/meetings/create_meeting', data),
  updateMeeting: (meetingId, data) => api.put(`/meetings/update_meeting/${meetingId}`, data),
  deleteMeeting: (meetingId) => api.delete(`/meetings/delete_meeting/${meetingId}`),
  getEmployeeMeetings: (employeeId, params) => api.get(`/meetings/employee/${employeeId}`, { params }),
  addConfidentialNote: (meetingId, data) => api.post(`/meetings/add_confidential_note/${meetingId}`, data),
  getMeetingCategories: () => api.get('/meetings/categories'),
  createMeetingCategory: (data) => api.post('/meetings/categories', data),
};

// Feedback APIs
export const feedbackAPI = {
  getFeedback: (params) => api.get('/feedback/', { params }),
  getFeedbackById: (feedbackId) => api.get(`/feedback/${feedbackId}`),
  createFeedback: (data) => api.post('/feedback/', data),
  deleteFeedback: (feedbackId) => api.delete(`/feedback/${feedbackId}`),
};

// Admin APIs
export const adminAPI = {
  getReports: () => api.get('/admin/reports'),
  generateReport: (reportId, format = 'json') => api.get(`/admin/reports/${reportId}`, { params: { format } }),
  getReportingStructure: () => api.get('/admin/reporting-structure'),
  getDashboardStats: () => api.get('/admin/dashboard-stats'),
  getConfig: () => api.get('/admin/config'),
  getConfigByKey: (key) => api.get(`/admin/config/${key}`),
  updateConfig: (key, data) => api.put(`/admin/config/${key}`, data),
};

export default api;

