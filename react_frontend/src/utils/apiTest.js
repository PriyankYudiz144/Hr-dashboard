// Utility to test API connectivity
export const testAPIConnection = async () => {
  const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
  
  console.log('Testing API connection to:', API_BASE_URL);
  
  try {
    const response = await fetch(`${API_BASE_URL}/health`);
    const data = await response.json();
    console.log('API Health Check:', data);
    return { success: true, data };
  } catch (error) {
    console.error('API Connection Test Failed:', error);
    return { success: false, error: error.message };
  }
};

// Test on module load
if (typeof window !== 'undefined') {
  console.log('API Base URL:', import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000');
}

