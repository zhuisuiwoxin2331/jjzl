import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 10000
})

const refreshApi = axios.create({
  baseURL: '/api/v1',
  timeout: 10000
})

function clearAuthStorage() {
  localStorage.removeItem('access_token')
  localStorage.removeItem('refresh_token')
  localStorage.removeItem('user_info')
}

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response.data,
  async (error) => {
    if (error.response?.status === 401) {
      const refreshToken = localStorage.getItem('refresh_token')
      if (refreshToken) {
        try {
          const res: { access_token: string; refresh_token: string; user: any } = await refreshApi.post('/auth/refresh', { refresh_token: refreshToken })
          localStorage.setItem('access_token', res.access_token)
          localStorage.setItem('refresh_token', res.refresh_token)
          localStorage.setItem('user_info', JSON.stringify(res.user))
          if (!error.config.headers) {
            error.config.headers = {}
          }
          error.config.headers.Authorization = `Bearer ${res.access_token}`
          return api.request(error.config)
        } catch {
          clearAuthStorage()
          window.location.href = '/login'
        }
      } else {
        clearAuthStorage()
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('access_token') || '')
  const userInfo = ref(JSON.parse(localStorage.getItem('user_info') || 'null'))

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => userInfo.value?.role === 'admin')

  function logout() {
    token.value = ''
    userInfo.value = null
    clearAuthStorage()
  }

  async function login(phone: string, password: string) {
    const res: { access_token: string; refresh_token: string; user: any } = await api.post('/auth/login', { phone, password })
    token.value = res.access_token
    userInfo.value = res.user
    localStorage.setItem('access_token', res.access_token)
    localStorage.setItem('refresh_token', res.refresh_token)
    localStorage.setItem('user_info', JSON.stringify(res.user))
    return res
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    isAdmin,
    logout,
    login
  }
})

export { api }
