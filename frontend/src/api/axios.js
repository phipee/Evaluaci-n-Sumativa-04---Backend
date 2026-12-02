import axios from 'axios'

const baseURL =
  import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api'

const api = axios.create({ baseURL })
const refreshClient = axios.create({ baseURL })

let refreshPromise

const isAuthEndpoint = (url = '') =>
  /\/auth\/(?:login|refresh)\/?$/.test(url)

const clearTokens = () => {
  localStorage.removeItem('access')
  localStorage.removeItem('refresh')
}

const redirectToLogin = () => {
  if (window.location.pathname !== '/login') {
    window.location.replace('/login')
  }
}

const refreshAccessToken = (refreshToken) => {
  if (!refreshPromise) {
    refreshPromise = refreshClient
      .post('/auth/refresh/', { refresh: refreshToken })
      .then(({ data }) => {
        if (!data.access) {
          throw new Error('La respuesta de renovación no contiene un token.')
        }
        localStorage.setItem('access', data.access)
        return data.access
      })
      .finally(() => {
        refreshPromise = undefined
      })
  }
  return refreshPromise
}

api.interceptors.request.use((config) => {
  if (!isAuthEndpoint(config.url)) {
    const accessToken = localStorage.getItem('access')
    if (accessToken) {
      config.headers = config.headers || {}
      config.headers.Authorization = `Bearer ${accessToken}`
    }
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    if (error.response?.status !== 401 || !originalRequest) {
      return Promise.reject(error)
    }

    if (isAuthEndpoint(originalRequest.url)) {
      if (originalRequest._retry) {
        clearTokens()
        redirectToLogin()
      }
      return Promise.reject(error)
    }

    if (originalRequest._retry) {
      clearTokens()
      redirectToLogin()
      return Promise.reject(error)
    }

    const refreshToken = localStorage.getItem('refresh')
    if (!refreshToken) {
      clearTokens()
      redirectToLogin()
      return Promise.reject(error)
    }

    originalRequest._retry = true
    try {
      const accessToken = await refreshAccessToken(refreshToken)
      originalRequest.headers = originalRequest.headers || {}
      originalRequest.headers.Authorization = `Bearer ${accessToken}`
      return api(originalRequest)
    } catch (refreshError) {
      clearTokens()
      redirectToLogin()
      return Promise.reject(refreshError)
    }
  },
)

export default api
