import axios from 'axios';

const API_BASE_URL ='http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 1200000, // 20 minutes timeout
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    console.log(`Making ${config.method?.toUpperCase()} request to ${config.url}`);
    return config;
  },
  (error) => {
    console.error('Request error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    console.log(`Response from ${response.config.url}:`, response.status);
    return response;
  },
  (error) => {
    console.error('Response error:', error);
    if (error.response) {
      // Server responded with error status
      console.error('Error response:', error.response.data);
    } else if (error.request) {
      // Request was made but no response received
      console.error('No response received:', error.request);
    } else {
      // Something else happened
      console.error('Error:', error.message);
    }
    return Promise.reject(error);
  }
);

export const roomMatcherService = {
  /**
   * Find roommate matches based on user input
   * @param {string} userInput - User's roommate preferences
   * @param {string} mode - Processing mode ('simple' or 'degraded')
   * @returns {Promise<Object>} API response with matches
   */
  async findRoommates(userInput, mode = 'simple') {
    try {
      const response = await api.post('/match', {
        user_input: userInput,
        mode: mode
      });
      
      // FastAPI returns { success: true, result: {...}, timestamp: "...", mode: "..." }
      return response.data;
    } catch (error) {
      console.error('Error finding roommates:', error);
      // FastAPI returns { detail: "error message" } for errors
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        error.response?.data?.error || 
        'Failed to find roommate matches'
      );
    }
  },

  /**
   * Check API health status
   * @returns {Promise<Object>} Health status
   */
  async checkHealth() {
    try {
      const response = await api.get('/health');
      return response.data;
    } catch (error) {
      console.error('Health check failed:', error);
      throw new Error('API is not available');
    }
  },

  /**
   * Get API information
   * @returns {Promise<Object>} API information
   */
  async getApiInfo() {
    try {
      const response = await api.get('/');
      return response.data;
    } catch (error) {
      console.error('API info check failed:', error);
      throw new Error('Failed to get API information');
    }
  }
};

export default roomMatcherService;
