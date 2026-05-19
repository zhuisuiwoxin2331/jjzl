/**
 * 用户状态管理模块
 * 
 * 负责管理用户登录状态、令牌管理和API请求封装
 * 核心功能：
 * 1. 用户登录/注册/退出
 * 2. JWT令牌管理（access_token、refresh_token）
 * 3. 自动刷新过期令牌
 * 4. 统一API请求封装，自动添加认证头
 * 
 * 注意：为兼容浏览器环境，使用localStorage替代微信小程序API
 */

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

// 后端API基础地址 - 使用相对路径，自动继承当前页面的服务器地址
const BASE_URL = '/api/v1'

/**
 * 用户状态管理Store
 */
export const useUserStore = defineStore('user', () => {
  // ==================== 响应式状态 ====================
  
  /** 访问令牌 */
  const token = ref(getStorage('access_token') || '')
  /** 刷新令牌 */
  const refreshToken = ref(getStorage('refresh_token') || '')
  /** 用户信息 */
  const userInfo = ref(getStorage('user_info') || null)

  // ==================== 计算属性 ====================

  /** 是否已登录 */
  const isLoggedIn = computed(() => !!token.value)

  // ==================== 核心方法 ====================

  /**
   * 检查登录状态
   * 从localStorage恢复令牌和用户信息
   */
  function checkLogin() {
    console.log('[UserStore] 检查登录状态')
    if (!token.value) {
      token.value = getStorage('access_token') || ''
      refreshToken.value = getStorage('refresh_token') || ''
      userInfo.value = getStorage('user_info') || null
    }
    console.log('[UserStore] 登录状态:', isLoggedIn.value)
  }

  /**
   * 用户登录
   * @param {string} phone - 用户手机号
   * @param {string} password - 用户密码
   * @returns {object} 登录结果（包含令牌和用户信息）
   */
  async function login(phone, password) {
    console.log('[UserStore] 用户登录:', phone)
    try {
      const res = await request('/auth/login', {
        method: 'POST',
        body: { phone, password }
      })
      setToken(res.access_token, res.refresh_token, res.user)
      console.log('[UserStore] 登录成功:', res.user.nickname)
      return res
    } catch (error) {
      console.error('[UserStore] 登录失败:', error.message)
      throw error
    }
  }

  /**
   * 用户注册
   * @param {string} phone - 用户手机号
   * @param {string} password - 用户密码
   * @param {string} nickname - 用户昵称
   * @returns {object} 注册结果（包含令牌和用户信息）
   */
  async function register(phone, password, nickname) {
    console.log('[UserStore] 用户注册:', phone)
    try {
      const res = await request('/auth/register', {
        method: 'POST',
        body: { phone, password, nickname }
      })
      setToken(res.access_token, res.refresh_token, res.user)
      console.log('[UserStore] 注册成功:', res.user.nickname)
      return res
    } catch (error) {
      console.error('[UserStore] 注册失败:', error.message)
      throw error
    }
  }

  /**
   * 微信登录（预留接口）
   * @param {string} openid - 微信OpenID
   * @param {string} nickname - 用户昵称
   * @param {string} avatar - 用户头像URL
   * @returns {object} 登录结果
   */
  async function wxLogin(openid, nickname, avatar) {
    console.log('[UserStore] 微信登录:', openid)
    try {
      const res = await request('/auth/wx-login', {
        method: 'POST',
        body: { openid, nickname, avatar }
      })
      setToken(res.access_token, res.refresh_token, res.user)
      console.log('[UserStore] 微信登录成功:', res.user.nickname)
      return res
    } catch (error) {
      console.error('[UserStore] 微信登录失败:', error.message)
      throw error
    }
  }

  /**
   * 设置令牌和用户信息
   * @param {string} access - 访问令牌
   * @param {string} refresh - 刷新令牌
   * @param {object} user - 用户信息
   */
  function setToken(access, refresh, user) {
    console.log('[UserStore] 设置令牌')
    token.value = access
    refreshToken.value = refresh
    userInfo.value = user
    setStorage('access_token', access)
    setStorage('refresh_token', refresh)
    setStorage('user_info', user)
  }

  /**
   * 用户退出登录
   * 清除本地存储的令牌和用户信息
   */
  function logout() {
    console.log('[UserStore] 用户退出登录')
    token.value = ''
    refreshToken.value = ''
    userInfo.value = null
    removeStorage('access_token')
    removeStorage('refresh_token')
    removeStorage('user_info')
    console.log('[UserStore] 已清除所有登录信息')
  }

  /**
   * 刷新访问令牌
   * @returns {string} 新的访问令牌
   */
  async function refreshAccessToken() {
    console.log('[UserStore] 刷新访问令牌')
    
    // 如果没有刷新令牌，直接退出登录
    if (!refreshToken.value) {
      console.error('[UserStore] 没有刷新令牌，无法刷新访问令牌')
      logout()
      throw new Error('登录已过期')
    }
    
    try {
      const res = await request('/auth/refresh', {
        method: 'POST',
        body: { refresh_token: refreshToken.value }
      })
      setToken(res.access_token, res.refresh_token, res.user)
      console.log('[UserStore] 令牌刷新成功')
      return res.access_token
    } catch (error) {
      console.error('[UserStore] 令牌刷新失败，执行退出:', error.message)
      logout()
      throw error
    }
  }

  /**
   * 获取用户信息（从后端刷新）
   */
  async function fetchUserInfo() {
    console.log('[UserStore] 获取用户信息')
    try {
      const res = await request('/auth/me')
      userInfo.value = res
      setStorage('user_info', res)
      console.log('[UserStore] 用户信息获取成功:', res.nickname)
      return res
    } catch (error) {
      console.error('[UserStore] 获取用户信息失败:', error.message)
      throw error
    }
  }

  // ==================== 返回状态和方法 ====================

  return {
    token,
    userInfo,
    isLoggedIn,
    checkLogin,
    login,
    register,
    wxLogin,
    logout,
    refreshAccessToken,
    fetchUserInfo
  }
})

// ==================== 工具函数（兼容浏览器和小程序） ====================

/**
 * 获取本地存储
 * @param {string} key - 存储键名
 * @returns {any} 存储值
 */
function getStorage(key) {
  try {
    const value = localStorage.getItem(key)
    return value ? JSON.parse(value) : null
  } catch {
    return null
  }
}

/**
 * 设置本地存储
 * @param {string} key - 存储键名
 * @param {any} value - 存储值
 */
function setStorage(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value))
  } catch (error) {
    console.error('[UserStore] 设置存储失败:', error)
  }
}

/**
 * 删除本地存储
 * @param {string} key - 存储键名
 */
function removeStorage(key) {
  try {
    localStorage.removeItem(key)
  } catch (error) {
    console.error('[UserStore] 删除存储失败:', error)
  }
}

/**
 * 统一API请求封装
 * @param {string} url - 请求路径（相对于BASE_URL）
 * @param {object} options - 请求配置
 * @param {string} options.method - HTTP方法（默认GET）
 * @param {object} options.body - 请求体
 * @param {object} options.header - 请求头
 * @returns {any} 响应数据
 */
export async function request(url, options = {}) {
  const userStore = useUserStore()
  const header = {
    'Content-Type': 'application/json',
    ...options.header
  }

  // 如果有令牌，添加认证头
  if (userStore.token) {
    header['Authorization'] = `Bearer ${userStore.token}`
  }

  console.log('[Request] 请求:', options.method || 'GET', url)
  if (options.body && url.includes('/auth/')) {
    const safeBody = { ...options.body }
    if (safeBody.password) safeBody.password = '******'
    if (safeBody.phone) safeBody.phone = safeBody.phone.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2')
    console.log('[Request] 请求体:', safeBody)
  } else {
    console.log('[Request] 请求体:', options.body)
  }

  try {
    const response = await fetch(BASE_URL + url, {
      method: options.method || 'GET',
      headers: header,
      body: options.body ? JSON.stringify(options.body) : null
    })

    console.log('[Request] 响应状态码:', response.status)
    console.log('[Request] 响应头:', response.headers)

    let res = null
    try {
      const text = await response.text()
      console.log('[Request] 响应原始文本长度:', text?.length, '前200字符:', text?.substring(0, 200))
      res = text ? JSON.parse(text) : null
      console.log('[Request] 响应解析结果:', res)
    } catch (parseError) {
      console.error('[Request] 响应解析失败:', parseError)
      throw new Error('响应格式错误')
    }

    if (response.status === 401) {
      console.log('[Request] 令牌过期，尝试刷新...')
      try {
        await userStore.refreshAccessToken()
        header['Authorization'] = `Bearer ${userStore.token}`

        const retryResponse = await fetch(BASE_URL + url, {
          method: options.method || 'GET',
          headers: header,
          body: options.body ? JSON.stringify(options.body) : null
        })
        const retryText = await retryResponse.text()
        const retryRes = retryText ? JSON.parse(retryText) : null

        if (retryResponse.status >= 400) {
          const errorMsg = retryRes?.detail || retryRes?.message || `HTTP错误 ${retryResponse.status}`
          console.error(`[Request] 令牌刷新后请求失败: ${url} - ${errorMsg}`)
          throw new Error(errorMsg)
        }
        console.log('[Request] 令牌刷新后重试成功')
        return retryRes
      } catch (refreshError) {
        console.error('[Request] 令牌刷新失败，跳转到首页')
        window.location.href = '/'
        throw new Error('登录已过期')
      }
    }

    if (response.status >= 400) {
      let errorMsg = '请求失败'
      if (res) {
        errorMsg = res.detail || res.message || res.msg || `HTTP错误 ${response.status}`
      } else {
        errorMsg = `HTTP错误 ${response.status}`
      }
      console.error(`[Request] 业务错误: ${url} - ${errorMsg}`)
      throw new Error(errorMsg)
    }

    console.log('[Request] 请求成功:', url)
    return res
  } catch (error) {
    let errorMsg = error.message
    if (errorMsg === 'Failed to fetch' || errorMsg.includes('fetch')) {
      errorMsg = '网络连接失败，请检查后端服务是否运行'
    }
    console.error(`[Request] 请求失败 [${url}]: ${errorMsg}`)
    throw new Error(errorMsg)
  }
}