/**
 * 小程序端日志上报工具
 * 
 * 负责收集和上报用户行为日志，包括：
 * - 页面访问（onLoad）
 * - 页面离开（onUnload）
 * - 页面分享（onShareAppMessage）
 * - 按钮点击
 * - 表单提交
 * - 数据请求
 * 
 * 日志格式符合后端日志系统要求
 */

// 使用后端服务的绝对地址，确保手机端可以正常访问
const BASE_URL = 'http://192.168.31.58:8000/api/v1'

/**
 * 获取存储值（兼容小程序和浏览器）
 */
function getStorage(key) {
  try {
    if (typeof wx !== 'undefined' && wx.getStorageSync) {
      return wx.getStorageSync(key)
    } else if (typeof localStorage !== 'undefined') {
      return localStorage.getItem(key)
    }
  } catch (e) {
    console.error('获取存储失败:', e)
  }
  return null
}

/**
 * 发送请求（兼容小程序和浏览器）
 */
async function request(url, options = {}) {
  return new Promise((resolve, reject) => {
    // 获取token
    const token = getStorage('access_token') || null
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers
    }
    if (token) {
      headers['Authorization'] = `Bearer ${token}`
    }
    
    // 优先使用小程序API，否则使用fetch
    if (typeof wx !== 'undefined' && wx.request) {
      // 小程序环境
      wx.request({
        url: BASE_URL + url,
        method: options.method || 'GET',
        data: options.body || {},
        header: headers,
        success: (res) => {
          if (res.statusCode >= 200 && res.statusCode < 300) {
            resolve(res.data)
          } else {
            reject(new Error(res.data?.message || '请求失败'))
          }
        },
        fail: (err) => {
          reject(err)
        }
      })
    } else if (typeof fetch !== 'undefined') {
      // 浏览器环境
      fetch(BASE_URL + url, {
        method: options.method || 'GET',
        headers: headers,
        body: options.body ? JSON.stringify(options.body) : undefined
      }).then(res => {
        if (res.ok) {
          res.json().then(data => resolve(data)).catch(() => resolve({}))
        } else {
          res.json().then(data => reject(new Error(data?.message || '请求失败')))
            .catch(() => reject(new Error('请求失败')))
        }
      }).catch(err => {
        reject(err)
      })
    } else {
      reject(new Error('不支持的运行环境'))
    }
  })
}

// 日志级别
export const LogLevel = {
  INFO: 'info',
  WARN: 'warn',
  ERROR: 'error'
}

// 日志类型
export const LogType = {
  API: 'api',
  WEB_OPERATION: 'web_operation',
  MINI_APP: 'mini_app'
}

// 操作分类
export const OperationCategory = {
  PAGE_VIEW: 'page_view',
  PAGE_LEAVE: 'page_leave',
  BUTTON_CLICK: 'button_click',
  FORM_SUBMIT: 'form_submit',
  LOGIN: 'login',
  LOGOUT: 'logout',
  REGISTER: 'register',
  HABIT_CREATE: 'habit_create',
  HABIT_UPDATE: 'habit_update',
  HABIT_DELETE: 'habit_delete',
  HABIT_CHECKIN: 'habit_checkin',
  TODO_CREATE: 'todo_create',
  TODO_UPDATE: 'todo_update',
  TODO_DELETE: 'todo_delete',
  TODO_COMPLETE: 'todo_complete',
  DIARY_CREATE: 'diary_create',
  DIARY_UPDATE: 'diary_update',
  DIARY_DELETE: 'diary_delete',
  TEMPLATE_VIEW: 'template_view',
  TEMPLATE_APPLY: 'template_apply',
  OTHER: 'other'
}

class LogReporter {
  constructor() {
    this.userId = null
    this.userPhone = null
    this.userNickname = null
    this.currentPage = ''
    this.pageStartTime = null
    this.deviceInfo = null
    this.networkInfo = null
    this.ipAddress = null
    
    this._initAllInfo()
  }
  
  /**
   * 设置用户信息
   * @param {Object} user - 用户对象
   */
  setUser(user) {
    if (user) {
      this.userId = user.id
      this.userPhone = user.phone
      this.userNickname = user.nickname
    }
  }
  
  /**
   * 初始化所有信息
   */
  _initAllInfo() {
    // 异步初始化，不阻塞主流程
    Promise.all([
      this._initDeviceInfo(),
      this._initNetworkInfo()
    ]).catch(e => {
      console.error('初始化日志上报器信息失败:', e)
    })
    
    // IP地址获取单独异步进行，因为调用外部API可能较慢
    this._initIpAddress().catch(e => {
      console.error('获取IP地址失败:', e)
    })
  }
  
  /**
   * 获取设备信息（兼容小程序和浏览器）
   */
  async _initDeviceInfo() {
    try {
      if (typeof wx !== 'undefined' && wx.getSystemInfoSync) {
        // 小程序环境
        const sysInfo = wx.getSystemInfoSync()
        this.deviceInfo = {
          deviceType: sysInfo.platform === 'ios' ? 'ios' : 'android',
          deviceModel: sysInfo.model,
          osType: sysInfo.platform,
          osVersion: sysInfo.system,
          brand: sysInfo.brand,
          version: sysInfo.version,
          screenWidth: sysInfo.screenWidth,
          screenHeight: sysInfo.screenHeight,
          pixelRatio: sysInfo.pixelRatio
        }
      } else if (typeof navigator !== 'undefined') {
        // 浏览器环境
        const ua = navigator.userAgent
        this.deviceInfo = {
          deviceType: ua.includes('Mobile') ? 'mobile' : 'desktop',
          deviceModel: 'browser',
          osType: ua.includes('Windows') ? 'windows' : 
                  ua.includes('Mac') ? 'mac' : 
                  ua.includes('Linux') ? 'linux' : 'unknown',
          osVersion: 'unknown',
          brand: 'browser',
          version: 'unknown',
          screenWidth: window.innerWidth,
          screenHeight: window.innerHeight,
          pixelRatio: window.devicePixelRatio
        }
      } else {
        throw new Error('不支持的环境')
      }
    } catch (e) {
      console.error('获取设备信息失败:', e)
      this.deviceInfo = {
        deviceType: 'unknown',
        deviceModel: 'unknown',
        osType: 'unknown',
        osVersion: 'unknown'
      }
    }
  }
  
  /**
   * 获取IP地址（兼容小程序和浏览器）
   */
  async _initIpAddress() {
    try {
      const url = 'https://api.ipify.org?format=json'
      
      if (typeof wx !== 'undefined' && wx.request) {
        // 小程序环境
        const res = await new Promise((resolve, reject) => {
          wx.request({
            url: url,
            success: (response) => {
              if (response.data && response.data.ip) {
                resolve(response.data.ip)
              } else {
                reject(new Error('获取IP失败'))
              }
            },
            fail: () => {
              reject(new Error('网络请求失败'))
            }
          })
        })
        this.ipAddress = res
      } else if (typeof fetch !== 'undefined') {
        // 浏览器环境
        const res = await fetch(url)
        const data = await res.json()
        this.ipAddress = data.ip || 'unknown'
      } else {
        throw new Error('不支持的环境')
      }
    } catch (e) {
      console.error('获取IP地址失败:', e)
      this.ipAddress = 'unknown'
    }
  }
  
  /**
   * 获取网络信息
   */
  async _initNetworkInfo() {
    try {
      const networkType = await this._getNetworkType()
      this.networkInfo = {
        networkType
      }
    } catch (e) {
      console.error('获取网络信息失败:', e)
      this.networkInfo = {
        networkType: 'unknown'
      }
    }
  }
  
  /**
   * 获取网络类型（兼容小程序和浏览器）
   */
  _getNetworkType() {
    return new Promise((resolve) => {
      if (typeof wx !== 'undefined' && wx.getNetworkType) {
        // 小程序环境
        wx.getNetworkType({
          success: (res) => {
            resolve(res.networkType || 'unknown')
          },
          fail: () => {
            resolve('unknown')
          }
        })
      } else if (typeof navigator !== 'undefined' && navigator.connection) {
        // 浏览器环境
        const connection = navigator.connection
        const effectiveType = connection.effectiveType || 'unknown'
        resolve(effectiveType === '4g' ? '4g' : 
                effectiveType === '3g' ? '3g' : 
                effectiveType === '2g' ? '2g' : 
                effectiveType === 'slow-2g' ? '2g' : 'wifi')
      } else {
        resolve('unknown')
      }
    })
  }
  
  /**
   * 上报页面访问
   * @param {string} pagePath - 页面路径
   * @param {Object} options - 页面参数
   */
  reportPageView(pagePath, options = {}) {
    this.currentPage = pagePath
    this.pageStartTime = Date.now()
    
    this.report({
      operationCategory: OperationCategory.PAGE_VIEW,
      operationContent: `访问页面: ${pagePath}`,
      requestUrl: pagePath,
      requestParams: options,
      targetType: 'page',
      targetId: pagePath
    })
  }
  
  /**
   * 上报页面离开
   */
  reportPageLeave() {
    if (!this.currentPage || !this.pageStartTime) return
    
    const duration = Date.now() - this.pageStartTime
    
    this.report({
      operationCategory: OperationCategory.PAGE_LEAVE,
      operationContent: `离开页面: ${this.currentPage}，停留${duration}ms`,
      requestUrl: this.currentPage,
      duration: duration,
      targetType: 'page',
      targetId: this.currentPage
    })
    
    this.currentPage = ''
    this.pageStartTime = null
  }
  
  /**
   * 上报按钮点击
   * @param {string} buttonName - 按钮名称
   * @param {string} pageName - 页面名称
   * @param {Object} extra - 额外信息
   */
  reportButtonClick(buttonName, pageName = '', extra = {}) {
    this.report({
      operationCategory: OperationCategory.BUTTON_CLICK,
      operationContent: `点击按钮: ${buttonName}${pageName ? ` (页面: ${pageName})` : ''}`,
      targetType: 'button',
      targetId: buttonName,
      ...extra
    })
  }
  
  /**
   * 上报表单提交
   * @param {string} formName - 表单名称
   * @param {Object} formData - 表单数据（可选）
   */
  reportFormSubmit(formName, formData = {}) {
    this.report({
      operationCategory: OperationCategory.FORM_SUBMIT,
      operationContent: `提交表单: ${formName}`,
      requestParams: formData,
      targetType: 'form',
      targetId: formName
    })
  }
  
  /**
   * 上报登录
   * @param {Object} loginInfo - 登录信息
   */
  reportLogin(loginInfo = {}) {
    return this.report({
      operationCategory: OperationCategory.LOGIN,
      operationContent: '用户登录',
      requestParams: loginInfo,
      targetType: 'auth',
      targetId: 'login'
    })
  }
  
  /**
   * 上报登出
   */
  reportLogout() {
    return this.report({
      operationCategory: OperationCategory.LOGOUT,
      operationContent: '用户登出',
      targetType: 'auth',
      targetId: 'logout'
    })
  }
  
  /**
   * 上报注册
   * @param {Object} registerInfo - 注册信息
   */
  reportRegister(registerInfo = {}) {
    return this.report({
      operationCategory: OperationCategory.REGISTER,
      operationContent: '用户注册',
      requestParams: registerInfo,
      targetType: 'auth',
      targetId: 'register'
    })
  }
  
  /**
   * 上报习惯创建
   * @param {string} habitName - 习惯名称
   */
  reportHabitCreate(habitName) {
    this.report({
      operationCategory: OperationCategory.HABIT_CREATE,
      operationContent: `创建习惯: ${habitName}`,
      targetType: 'habit',
      targetId: habitName
    })
  }
  
  /**
   * 上报习惯打卡
   * @param {string} habitName - 习惯名称
   * @param {number} habitId - 习惯ID
   */
  reportHabitCheckin(habitName, habitId) {
    this.report({
      operationCategory: OperationCategory.HABIT_CHECKIN,
      operationContent: `打卡习惯: ${habitName}`,
      targetType: 'habit',
      targetId: habitId
    })
  }
  
  /**
   * 上报待办创建
   * @param {string} todoTitle - 待办标题
   */
  reportTodoCreate(todoTitle) {
    this.report({
      operationCategory: OperationCategory.TODO_CREATE,
      operationContent: `创建待办: ${todoTitle}`,
      targetType: 'todo',
      targetId: todoTitle
    })
  }
  
  /**
   * 上报待办完成
   * @param {string} todoTitle - 待办标题
   * @param {number} todoId - 待办ID
   */
  reportTodoComplete(todoTitle, todoId) {
    this.report({
      operationCategory: OperationCategory.TODO_COMPLETE,
      operationContent: `完成待办: ${todoTitle}`,
      targetType: 'todo',
      targetId: todoId
    })
  }
  
  /**
   * 上报日记创建
   * @param {string} diaryTitle - 日记标题（可选）
   */
  reportDiaryCreate(diaryTitle = '') {
    this.report({
      operationCategory: OperationCategory.DIARY_CREATE,
      operationContent: `创建日记${diaryTitle ? `: ${diaryTitle}` : ''}`,
      targetType: 'diary',
      targetId: diaryTitle || 'untitled'
    })
  }
  
  /**
   * 上报模板应用
   * @param {string} templateName - 模板名称
   */
  reportTemplateApply(templateName) {
    this.report({
      operationCategory: OperationCategory.TEMPLATE_APPLY,
      operationContent: `应用模板: ${templateName}`,
      targetType: 'template',
      targetId: templateName
    })
  }
  
  /**
   * 上报通用日志
   * @param {Object} data - 日志数据
   * @returns {Promise} - 返回上报Promise
   */
  report(data) {
    const logData = {
      log_type: LogType.MINI_APP,
      log_level: LogLevel.INFO,
      operation_category: data.operationCategory || OperationCategory.OTHER,
      operation_content: data.operationContent || '',
      user_id: this.userId,
      user_phone: this.userPhone,
      user_nickname: this.userNickname,
      request_url: data.requestUrl || this.currentPage,
      request_params: data.requestParams || null,
      target_id: data.targetId || null,
      target_type: data.targetType || null,
      duration: data.duration || null,
      device_type: this.deviceInfo?.deviceType || null,
      device_model: this.deviceInfo?.deviceModel || null,
      os_type: this.deviceInfo?.osType || null,
      os_version: this.deviceInfo?.osVersion || null,
      network_type: this.networkInfo?.networkType || null,
      ip_address: this.ipAddress || null
    }
    
    // 异步上报日志，返回Promise
    return this._sendLog(logData)
  }
  
  /**
   * 发送日志到服务器
   * @param {Object} logData - 日志数据
   */
  async _sendLog(logData) {
    console.log('[LogReporter] 准备上报日志:', JSON.stringify(logData, null, 2))
    try {
      const result = await request('/logs/report', {
        method: 'POST',
        body: logData
      })
      console.log('[LogReporter] 日志上报成功:', result)
    } catch (e) {
      // 日志上报失败不影响主流程
      console.error('[LogReporter] 日志上报失败:', e)
    }
  }
  
  /**
   * 上报错误日志
   * @param {string} message - 错误信息
   * @param {Object} extra - 额外信息
   */
  reportError(message, extra = {}) {
    const logData = {
      log_type: LogType.MINI_APP,
      log_level: LogLevel.ERROR,
      operation_category: OperationCategory.OTHER,
      operation_content: `小程序错误: ${message}`,
      user_id: this.userId,
      user_phone: this.userPhone,
      user_nickname: this.userNickname,
      request_url: this.currentPage,
      request_params: extra,
      device_type: this.deviceInfo?.deviceType || null,
      device_model: this.deviceInfo?.deviceModel || null,
      os_type: this.deviceInfo?.osType || null,
      network_type: this.networkInfo?.networkType || null,
      ip_address: this.ipAddress || null
    }
    
    this._sendLog(logData)
  }
}

// 创建单例
export const logReporter = new LogReporter()

export default logReporter
