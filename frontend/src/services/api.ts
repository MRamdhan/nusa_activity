import axios from 'axios'

import { authStorage } from '@/utils/auth-storage'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,

  timeout: 30000,

  headers: {
    Accept: 'application/json',
    'Content-Type': 'application/json',
  },
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    const token = authStorage.getToken()

    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }

    return config
  },

  (error) => {
    return Promise.reject(error)
  },
)

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response
  },

  (error) => {
    const status = error.response?.status
    const requestUrl = error.config?.url

    if (
      status === 401 &&
      requestUrl !== '/auth/login' &&
      authStorage.getToken()
    ) {
      authStorage.removeToken()

      window.dispatchEvent(
        new Event('auth:unauthorized'),
      )
    }

    return Promise.reject(error)
  },
)

export default api