import axios, { AxiosInstance } from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1'

export const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
})

// Request interceptor for adding auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for handling errors
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized - redirect to login
      localStorage.removeItem('access_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// API service functions
export const analyticsApi = {
  getDashboard: () => apiClient.get('/analytics/dashboard'),
  
  getAppUsage: (appCode: string, params?: { start_date?: string; end_date?: string }) =>
    apiClient.get(`/analytics/apps/${appCode}/usage`, { params }),
  
  getFeatureUsage: (appCode: string, params?: { start_date?: string; end_date?: string; limit?: number }) =>
    apiClient.get(`/analytics/apps/${appCode}/features`, { params }),
  
  getTopUsers: (params?: { app_code?: string; limit?: number; days?: number }) =>
    apiClient.get('/analytics/users/top', { params }),
  
  getTopAccounts: (params?: { limit?: number; days?: number }) =>
    apiClient.get('/analytics/accounts/top', { params }),
}

export const applicationsApi = {
  list: (params?: { skip?: number; limit?: number; include_inactive?: boolean }) =>
    apiClient.get('/applications', { params }),
  
  get: (appCode: string) =>
    apiClient.get(`/applications/${appCode}`),
  
  create: (data: any) =>
    apiClient.post('/applications', data),
  
  update: (appCode: string, data: any) =>
    apiClient.patch(`/applications/${appCode}`, data),
  
  delete: (appCode: string) =>
    apiClient.delete(`/applications/${appCode}`),
  
  getEventTypes: (appCode: string, params?: { include_inactive?: boolean }) =>
    apiClient.get(`/applications/${appCode}/event-types`, { params }),
  
  createEventType: (data: any) =>
    apiClient.post('/applications/event-types', data),
}

export const eventsApi = {
  ingest: (data: any) =>
    apiClient.post('/events/ingest', data),
  
  ingestBatch: (data: { events: any[] }) =>
    apiClient.post('/events/ingest/batch', data),
}
