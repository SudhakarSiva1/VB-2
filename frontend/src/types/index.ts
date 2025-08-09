// Common types used throughout the application

export interface Message {
  id: string
  type: 'user' | 'assistant'
  content: string
  timestamp: Date
  sources?: string[]
  isLoading?: boolean
}

export interface UploadedFile {
  id: string
  name: string
  size: number
  status: 'uploading' | 'success' | 'error'
  chunks?: number
  error?: string
  timestamp: Date
}

export interface VisionResult {
  id: string
  image: File
  imageUrl: string
  prompt: string
  response: string
  timestamp: Date
  confidence?: number
}

export interface Tab {
  id: string
  label: string
  icon: React.ComponentType<any>
  description: string
}

// API Response types
export interface ApiResponse<T = any> {
  data: T
  status: number
  message?: string
}

export interface ErrorResponse {
  error: string
  message: string
  details?: Record<string, any>
  timestamp: string
}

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

export interface VisionRequest {
  prompt: string
  max_tokens?: number
}

export interface VisionResponse {
  response: string
  filename: string
  prompt: string
  confidence?: number
  timestamp: string
}

export interface HealthResponse {
  status: string
  message: string
  timestamp: string
  services?: Record<string, string>
}

// File handling types
export interface FileValidation {
  isValid: boolean
  error?: string
}

export interface FileUploadProgress {
  fileId: string
  progress: number
  status: 'uploading' | 'processing' | 'complete' | 'error'
}

// UI State types
export interface UIState {
  isLoading: boolean
  error: string | null
  success: string | null
}

export interface SidebarState {
  isOpen: boolean
  activeTab: string
}

// Component prop types
export interface BaseComponentProps {
  className?: string
  children?: React.ReactNode
}

export interface ButtonProps extends BaseComponentProps {
  variant?: 'primary' | 'secondary' | 'danger'
  size?: 'sm' | 'md' | 'lg'
  disabled?: boolean
  loading?: boolean
  onClick?: () => void
}

export interface InputProps extends BaseComponentProps {
  type?: string
  placeholder?: string
  value?: string
  onChange?: (value: string) => void
  disabled?: boolean
  error?: string
}

// Configuration types
export interface AppConfig {
  apiUrl: string
  maxFileSize: number
  supportedFileTypes: string[]
  supportedImageTypes: string[]
}

// Theme types
export interface Theme {
  colors: {
    primary: string
    secondary: string
    success: string
    warning: string
    error: string
    background: string
    surface: string
    text: string
  }
  spacing: Record<string, string>
  borderRadius: Record<string, string>
}

// Animation types
export interface AnimationProps {
  initial?: Record<string, any>
  animate?: Record<string, any>
  exit?: Record<string, any>
  transition?: Record<string, any>
}

// Utility types
export type Optional<T, K extends keyof T> = Omit<T, K> & Partial<Pick<T, K>>
export type Nullable<T> = T | null
export type ValueOf<T> = T[keyof T]
