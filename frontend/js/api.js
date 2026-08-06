/* ==========================================================================
   Slice Station API Service
   ========================================================================== */

// Replace 'https://slicestation-backend.onrender.com' with your actual Render deployment URL after creating your service
const RENDER_BACKEND_URL = 'https://slicestation-backend.onrender.com/api';

const isLocalHost = window.location.origin.includes('localhost') || 
                    window.location.origin.includes('127.0.0.1') || 
                    window.location.origin.includes('192.168.') || 
                    window.location.origin.includes('10.') || 
                    window.location.protocol === 'file:';

const API_BASE_URL = isLocalHost
  ? 'http://127.0.0.1:5000/api'
  : (window.location.origin.includes('onrender.com') ? '/api' : RENDER_BACKEND_URL);


class ApiService {
  static async request(endpoint, options = {}) {
    const defaultHeaders = {
      'Content-Type': 'application/json',
    };

    // Add JWT Token if available
    const adminToken = localStorage.getItem('slicestation_admin_token');
    if (adminToken) {
      defaultHeaders['Authorization'] = `Bearer ${adminToken}`;
    }

    const config = {
      ...options,
      headers: {
        ...defaultHeaders,
        ...options.headers,
      },
    };

    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, config);
      
      let data;
      try {
        data = await response.json();
      } catch (jsonErr) {
        data = { error: `Server error (${response.status} ${response.statusText})` };
      }

      if (!response.ok) {
        const errorMsg = data.message || data.error || `HTTP error! Status: ${response.status}`;
        throw new Error(errorMsg);
      }

      return data;
    } catch (error) {
      console.error(`API Error on ${endpoint}:`, error);
      throw error;
    }
  }

  // Toast notification helper
  static showToast(message, type = 'success') {
    let container = document.querySelector('.toast-container');
    if (!container) {
      container = document.createElement('div');
      container.className = 'toast-container';
      document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `
      <span>${message}</span>
      <span style="cursor:pointer; margin-left:12px;" onclick="this.parentElement.remove()">&times;</span>
    `;

    container.appendChild(toast);

    setTimeout(() => {
      if (toast.parentElement) {
        toast.remove();
      }
    }, 4000);
  }
}
