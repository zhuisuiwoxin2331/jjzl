/**
 * Web端日志上报工具
 * 
 * 负责收集和上报用户操作日志，包括：
 * - 页面访问
 * - 按钮点击
 * - 表单提交
 * - 页面离开
 * 
 * 日志格式符合后端日志系统要求
 */

import axios from 'axios'

// 日志级别
export const LogLevel = {
  INFO: 'info',
  WARN: 'warn',
  ERROR: 'error'
} as const

export type LogLevelType = typeof LogLevel[keyof typeof LogLevel]

// 日志类型
export const LogType = {
  API: 'api',
  WEB_OPERATION: 'web_operation',
  MINI_APP: 'mini_app'
} as const

export type LogTypeType = typeof LogType[keyof typeof LogType]

// 操作分类
export const OperationCategory = {
  PAGE_VIEW: 'page_view',
  PAGE_LEAVE: 'page_leave',
  BUTTON_CLICK: 'button_click',
  FORM_SUBMIT: 'form_submit',
  LOGIN: 'login',
  LOGOUT: 'logout',
  REGISTER: 'register',
  OTHER: 'other'
} as const

export type OperationCategoryType = typeof OperationCategory[keyof typeof OperationCategory]

interface UserInfo {
  id?: number | null
  phone?: string | null
  nickname?: string | null
}

interface DeviceInfo {
  deviceType: string
  browser: string
  browserVersion: string
  osType: string
  osVersion: string
  userAgent: string
}

interface NetworkInfo {
  networkType?: string
  effectiveType?: string
  downlink?: number
  rtt?: number
}

interface ReportData {
  operationCategory?: OperationCategoryType
  operationContent?: string
  requestUrl?: string
  requestParams?: any
  targetId?: string | null
  targetType?: string | null
  duration?: number | null
}

class LogReporter {
  private userId: number | null = null
  private userPhone: string | null = null
  private userNickname: string | null = null
  private currentPage: string = ''
  private pageStartTime: number | null = null
  private deviceInfo: DeviceInfo
  private networkInfo: NetworkInfo | null = null
  private ipAddress: string | null = null

  constructor() {
    this.deviceInfo = this._getDeviceInfo()
    this._initNetworkInfo()
    this._initIpAddress()
    this._setupPageTracking()
  }

  /**
   * 设置用户信息
   * @param {UserInfo} user - 用户对象
   */
  setUser(user: UserInfo): void {
    if (user) {
      this.userId = user.id ?? null
      this.userPhone = user.phone ?? null
      this.userNickname = user.nickname ?? null
    }
  }

  /**
   * 获取设备信息
   */
  private _getDeviceInfo(): DeviceInfo {
    const ua = navigator.userAgent

    // 判断设备类型
    let deviceType = 'pc'
    if (/Mobile|Android|iPhone|iPad|iPod/.test(ua)) {
      deviceType = 'mobile'
    } else if (/Tablet/.test(ua)) {
      deviceType = 'tablet'
    }

    // 获取浏览器信息
    let browser = 'unknown'
    let browserVersion = 'unknown'

    if (ua.includes('Chrome') && !ua.includes('Edg')) {
      browser = 'Chrome'
      const match = ua.match(/Chrome\/(\d+)/)
      browserVersion = match ? match[1] : 'unknown'
    } else if (ua.includes('Edg')) {
      browser = 'Edge'
      const match = ua.match(/Edg\/(\d+)/)
      browserVersion = match ? match[1] : 'unknown'
    } else if (ua.includes('Firefox')) {
      browser = 'Firefox'
      const match = ua.match(/Firefox\/(\d+)/)
      browserVersion = match ? match[1] : 'unknown'
    } else if (ua.includes('Safari') && !ua.includes('Chrome')) {
      browser = 'Safari'
      const match = ua.match(/Version\/(\d+)/)
      browserVersion = match ? match[1] : 'unknown'
    } else if (ua.includes('MSIE') || ua.includes('Trident')) {
      browser = 'IE'
      const match = ua.match(/MSIE (\d+)/) || ua.match(/rv:(\d+)/)
      browserVersion = match ? match[1] : 'unknown'
    }

    // 获取操作系统
    let osType = 'unknown'
    let osVersion = 'unknown'

    if (ua.includes('Windows')) {
      osType = 'windows'
      const match = ua.match(/Windows NT (\d+\.\d+)/)
      osVersion = match ? match[1] : 'unknown'
    } else if (ua.includes('Mac OS X')) {
      osType = 'macos'
      const match = ua.match(/Mac OS X (\d+_\d+)/)
      osVersion = match ? match[1].replace('_', '.') : 'unknown'
    } else if (ua.includes('Android')) {
      osType = 'android'
      const match = ua.match(/Android (\d+\.\d+)/)
      osVersion = match ? match[1] : 'unknown'
    } else if (ua.includes('iPhone OS')) {
      osType = 'ios'
      const match = ua.match(/iPhone OS (\d+_\d+)/)
      osVersion = match ? match[1].replace('_', '.') : 'unknown'
    }

    return {
      deviceType,
      browser,
      browserVersion,
      osType,
      osVersion,
      userAgent: ua
    }
  }

  /**
   * 获取网络信息
   */
  private async _initNetworkInfo(): Promise<void> {
    if ('connection' in navigator) {
      const connection = navigator.connection || (navigator as any).mozConnection || (navigator as any).webkitConnection
      if (connection) {
        let networkType = 'unknown'
        const effectiveType = connection.effectiveType

        if (effectiveType === '4g') {
          networkType = '4g'
        } else if (effectiveType === '3g') {
          networkType = '3g'
        } else if (effectiveType === '2g') {
          networkType = '2g'
        } else if (effectiveType === 'slow-2g') {
          networkType = 'slow-2g'
        } else if (effectiveType === 'wifi') {
          networkType = 'wifi'
        }

        this.networkInfo = {
          networkType,
          effectiveType,
          downlink: connection.downlink,
          rtt: connection.rtt
        }
      }
    }
  }

  /**
   * 获取IP地址
   */
  private async _initIpAddress(): Promise<void> {
    try {
      const response = await fetch('https://api.ipify.org?format=json')
      const data = await response.json()
      this.ipAddress = data.ip || null
    } catch (e) {
      console.error('获取IP地址失败:', e)
      this.ipAddress = null
    }
  }

  /**
   * 设置页面追踪
   */
  private _setupPageTracking(): void {
    // 监听页面可见性变化
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) {
        this._reportPageLeave()
      } else {
        this._reportPageView()
      }
    })

    // 监听页面卸载
    window.addEventListener('beforeunload', () => {
      this._reportPageLeave()
    })
  }

  /**
   * 上报页面访问
   */
  private _reportPageView(): void {
    const pageUrl = window.location.href
    const pageTitle = document.title

    this.currentPage = pageUrl
    this.pageStartTime = Date.now()

    this.report({
      operationCategory: OperationCategory.PAGE_VIEW,
      operationContent: `访问页面: ${pageTitle}`,
      requestUrl: pageUrl,
      targetType: 'page',
      targetId: pageTitle
    })
  }

  /**
   * 上报页面离开
   */
  private _reportPageLeave(): void {
    if (!this.currentPage || !this.pageStartTime) return

    const duration = Date.now() - this.pageStartTime

    this.report({
      operationCategory: OperationCategory.PAGE_LEAVE,
      operationContent: `离开页面: ${document.title}，停留${duration}ms`,
      requestUrl: this.currentPage,
      duration: duration,
      targetType: 'page',
      targetId: document.title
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
  reportButtonClick(buttonName: string, pageName: string = '', extra: object = {}): void {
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
  reportFormSubmit(formName: string, formData: object = {}): void {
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
  reportLogin(loginInfo: object = {}): void {
    this.report({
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
  reportLogout(): void {
    this.report({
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
  reportRegister(registerInfo: object = {}): void {
    this.report({
      operationCategory: OperationCategory.REGISTER,
      operationContent: '用户注册',
      requestParams: registerInfo,
      targetType: 'auth',
      targetId: 'register'
    })
  }

  /**
   * 上报通用日志
   * @param {ReportData} data - 日志数据
   */
  report(data: ReportData): void {
    const logData = {
      log_type: LogType.WEB_OPERATION,
      log_level: LogLevel.INFO,
      operation_category: data.operationCategory || OperationCategory.OTHER,
      operation_content: data.operationContent || '',
      user_id: this.userId,
      user_phone: this.userPhone,
      user_nickname: this.userNickname,
      request_url: data.requestUrl || window.location.href,
      request_params: data.requestParams || null,
      target_id: data.targetId || null,
      target_type: data.targetType || null,
      duration: data.duration || null,
      device_type: this.deviceInfo.deviceType,
      browser: this.deviceInfo.browser,
      browser_version: this.deviceInfo.browserVersion,
      os_type: this.deviceInfo.osType,
      os_version: this.deviceInfo.osVersion,
      network_type: this.networkInfo?.networkType || null,
      user_agent: this.deviceInfo.userAgent,
      ip_address: this.ipAddress || null
    }

    // 获取认证令牌
    const token = localStorage.getItem('access_token')
    
    // 使用fetch上报，确保携带认证头
    fetch('/api/v1/logs/report', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { 'Authorization': `Bearer ${token}` } : {})
      },
      body: JSON.stringify(logData),
      keepalive: true
    }).catch(e => console.error('日志上报失败:', e))
  }

  /**
   * 上报错误日志
   * @param {string} message - 错误信息
   * @param {Object} extra - 额外信息
   */
  reportError(message: string, extra: object = {}): void {
    const logData = {
      log_type: LogType.WEB_OPERATION,
      log_level: LogLevel.ERROR,
      operation_category: OperationCategory.OTHER,
      operation_content: `前端错误: ${message}`,
      user_id: this.userId,
      user_phone: this.userPhone,
      user_nickname: this.userNickname,
      request_url: window.location.href,
      request_params: extra,
      device_type: this.deviceInfo.deviceType,
      browser: this.deviceInfo.browser,
      user_agent: this.deviceInfo.userAgent,
      ip_address: this.ipAddress || null
    }

    fetch('/api/v1/logs/report', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(logData)
    }).catch(e => console.error('错误日志上报失败:', e))
  }
}

// 创建单例
export const logReporter = new LogReporter()

export default logReporter
