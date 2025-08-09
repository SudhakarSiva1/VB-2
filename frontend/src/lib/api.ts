import axios from 'axios'

// Configure axios defaults
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000, // 2 minutes for large file uploads
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor for logging
apiClient.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`)
    return config
  },
  (error) => {
    console.error('API Request Error:', error)
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => {
    console.log(`API Response: ${response.status} ${response.config.url}`)
    return response
  },
  (error) => {
    console.error('API Response Error:', error.response?.data || error.message)
    
    // Handle specific error cases
    if (error.response?.status === 413) {
      throw new Error('File too large. Please upload a smaller file.')
    } else if (error.response?.status === 429) {
      throw new Error('Too many requests. Please wait and try again.')
    } else if (error.response?.status >= 500) {
      throw new Error('Server error. Please try again later.')
    } else if (error.response?.data?.detail) {
      throw new Error(error.response.data.detail)
    } else if (error.code === 'ECONNABORTED') {
      throw new Error('Request timeout. Please try again.')
    }
    
    throw new Error(error.message || 'An unexpected error occurred')
  }
)

// Types
export interface ChatRequest {
  query: string
  max_tokens?: number
  temperature?: number
}

export interface ChatResponse {
  response: string
  sources: string[]
  timestamp: string
}

export interface UploadResponse {
  message: string
  filename: string
  chunks_created: number
  file_size?: number
  timestamp: string
}

export interface VisionResponse {
  response: string
  filename: string
  prompt: string
  confidence?: number
  timestamp: string
}

// Chat API
export const chatAPI = {
  async sendMessage(query: string, options?: { max_tokens?: number, temperature?: number }): Promise<ChatResponse> {
    const requestData: ChatRequest = {
      query,
      ...options,
    }
    
    const response = await apiClient.post('/api/chat', requestData)
    return response.data
  },
}

// Upload API
export const uploadAPI = {
  async uploadFile(file: File): Promise<UploadResponse> {
    const formData = new FormData()
    formData.append('file', file)
    
    const response = await apiClient.post('/api/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      timeout: 300000, // 5 minutes for large files
      onUploadProgress: (progressEvent) => {
        if (progressEvent.total) {
          const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total)
          console.log(`Upload Progress: ${percentCompleted}%`)
        }
      },
    })
    
    return response.data
  },
}

// Vision API
export const visionAPI = {
  async analyzeImage(file: File, prompt: string): Promise<VisionResponse> {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('prompt', prompt)
    
    const response = await apiClient.post('/api/vision', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      timeout: 180000, // 3 minutes for vision analysis
    })
    
    return response.data
  },
}

// Health API
export const healthAPI = {
  async checkHealth(): Promise<{ status: string; message: string }> {
    const response = await apiClient.get('/')
    return response.data
  },
}

// Utility function to test API connection
export const testConnection = async (): Promise<boolean> => {
  try {
    await healthAPI.checkHealth()
    return true
  } catch (error) {
    console.error('Connection test failed:', error)
    return false
  }
}

export default apiClient
