import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 seconds timeout
});

// Request interceptor for adding auth tokens
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/';
    }
    return Promise.reject(error);
  }
);

// Authentication API
export const authAPI = {
  login: async (email, password) => {
    const formData = new FormData();
    formData.append('username', email);
    formData.append('password', password);
    
    return api.post('/auth/login', formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
  },
  
  register: async (userData) => {
    return api.post('/auth/register', userData);
  },
  
  getCurrentUser: async () => {
    return api.get('/auth/me');
  },
  
  logout: async () => {
    return api.post('/auth/logout');
  }
};

// Documents API
export const documentsAPI = {
  upload: async (file, onProgress) => {
    const formData = new FormData();
    formData.append('file', file);
    
    return api.post('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        if (onProgress) {
          const percentCompleted = Math.round(
            (progressEvent.loaded * 100) / progressEvent.total
          );
          onProgress(percentCompleted);
        }
      },
    });
  },
  
  getAll: async (params = {}) => {
    const response = await api.get('/documents/', { params });
    return response.data;
  },
  
  getById: async (id) => {
    const response = await api.get(`/documents/${id}`);
    return response.data;
  },
  
  delete: async (id) => {
    const response = await api.delete(`/documents/${id}`);
    return response.data;
  },
  
  search: async (query, filters = {}) => {
    const response = await api.post('/documents/search', {
      query,
      filters,
    });
    return response.data;
  },
};


// Chat API
export const chatAPI = {
  getChats: async () => {
    return api.get('/chat/');
  },
  
  sendMessage: async (message, chatId = null, mode = 'simple', documentIds = []) => {
    return api.post('/chat/', {
      message,
      chat_id: chatId,
      mode,
      document_ids: documentIds,
    });
  },
  
  getChatMessages: async (chatId) => {
    return api.get(`/chat/${chatId}/messages`);
  },
  
  deleteChat: async (chatId) => {
    return api.delete(`/chat/${chatId}`);
  },
  
  getModes: async () => {
    return ['agent', 'document', 'web_search'];
  },
  
  getRoles: async () => {
    return [
      { value: 'user', label: 'General User' },
      { value: 'product_lead', label: 'Product Lead' },
      { value: 'tech_lead', label: 'Tech Lead' },
      { value: 'compliance_lead', label: 'Compliance Lead' },
      { value: 'bank_alliance_lead', label: 'Bank Alliance Lead' }
    ];
  },
};





// Theme Detection API
export const themeDetectionAPI = {
  analyzeTheme: async (requestData) => {
    const response = await api.post('/theme-detection/analyze', requestData);
    return response.data;
  },
  
  generatePreview: async (url, previewType = 'payment_button') => {
    const response = await api.post('/theme-detection/preview', {
      url,
      preview_type: previewType
    });
    return response.data;
  },
  
  getColorSuggestions: async (primaryColor) => {
    const response = await api.get('/theme-detection/color-suggestions', {
      params: { primary_color: primaryColor }
    });
    return response.data;
  }
};

export default api;