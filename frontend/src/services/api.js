import axios from 'axios'

// Create axios instance
const api = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  }
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    
    console.log('=== API REQUEST DEBUG ===')
    console.log('URL:', config.url)
    console.log('Method:', config.method)
    console.log('Data:', config.data)
    console.log('Headers:', config.headers)
    console.log('=== END API REQUEST DEBUG ===')
    
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor to handle auth errors
api.interceptors.response.use(
  (response) => {
    console.log('=== API RESPONSE DEBUG ===')
    console.log('Status:', response.status)
    console.log('Data:', response.data)
    console.log('=== END API RESPONSE DEBUG ===')
    return response
  },
  async (error) => {
    const originalRequest = error.config

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true

      try {
        const refreshToken = localStorage.getItem('refresh_token')
        if (refreshToken) {
          const response = await axios.post('http://localhost:8000/token/refresh/', {
            refresh: refreshToken
          })
          
          const { access } = response.data
          localStorage.setItem('access_token', access)
          
          originalRequest.headers.Authorization = `Bearer ${access}`
          return api(originalRequest)
        }
      } catch (refreshError) {
        // Refresh token failed, redirect to login
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        window.location.href = '/login'
        return Promise.reject(refreshError)
      }
    }

    // Handle other errors
    if (error.response?.data) {
      const errorMessage = error.response.data.detail || 
                          error.response.data.message || 
                          error.response.data.error ||
                          'An error occurred'
      console.error('API Error:', errorMessage)
    } else {
      console.error('Network error occurred')
    }

    return Promise.reject(error)
  }
)

// Auth API
export const authAPI = {
  login: (credentials) => api.post('/auth/login/', credentials),
  register: (userData) => api.post('/auth/register/', userData),
  logout: () => api.post('/auth/logout/'),
  refreshToken: (refresh) => api.post('/token/refresh/', { refresh }),
  getProfile: () => api.get('/auth/profile/'),
  updateProfile: (data) => api.put('/auth/profile/', data)
}

// User API
export const userAPI = {
  getUsers: (params) => api.get('/users/', { params }),
  getUser: (userId) => api.get(`/users/${userId}/`),
  createUser: (userData) => api.post('/users/', userData),
  updateUser: (userId, userData) => api.patch(`/users/${userId}/`, userData),
  deleteUser: (userId) => api.delete(`/users/${userId}/`)
}

// Task API
export const taskAPI = {
  getTasks: (params) => api.get('/tasks/', { params }),
  getTask: (taskId) => api.get(`/tasks/${taskId}/`),
  createTask: (taskData) => api.post('/tasks/', taskData),
  updateTask: (taskId, taskData) => api.patch(`/tasks/${taskId}/`, taskData),
  deleteTask: (taskId) => api.delete(`/tasks/${taskId}/`),
  updateProgress: (taskId, progress) => api.post(`/tasks/${taskId}/update_progress/`, { progress_percentage: progress }),
  addComment: (taskId, comment) => api.post(`/tasks/${taskId}/add_comment/`, { content: comment }),
  getComments: (taskId) => api.get(`/tasks/${taskId}/comments/`),
  deleteComment: (commentId) => api.delete(`/comments/${commentId}/`)
}

// Notification API
export const notificationAPI = {
  getNotifications: () => api.get('/notifications/'),
  markAsRead: (notificationId) => api.patch(`/notifications/${notificationId}/`, { is_read: true }),
  deleteNotification: (notificationId) => api.delete(`/notifications/${notificationId}/`)
}

// Analytics API
export const analyticsAPI = {
  getDashboardData: () => api.get('/analytics/dashboard/'),
  getTaskStats: (params) => api.get('/analytics/task-stats/', { params }),
  getUserStats: (params) => api.get('/analytics/user-stats/', { params }),
  getGeneralUserStats: () => api.get('/analytics/general-user-stats/')
}

export default api 