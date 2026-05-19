/**
 * 习惯状态管理模块
 * 
 * 负责管理用户习惯数据和打卡相关操作
 * 核心功能：
 * 1. 习惯CRUD操作
 * 2. 打卡/取消打卡
 * 3. 连续天数计算
 * 4. 打卡日历数据
 */

import { defineStore } from 'pinia'
import { ref } from 'vue'
import { request } from './user'

/**
 * 习惯状态管理Store
 */
export const useHabitStore = defineStore('habit', () => {
  // ==================== 响应式状态 ====================
  
  /** 用户习惯列表 */
  const habits = ref([])
  /** 今日打卡记录 */
  const todayCheckins = ref([])
  /** 连续打卡天数缓存 { habitId: { current_streak, longest_streak } } */
  const streaks = ref({})

  // ==================== 核心方法 ====================

  /**
   * 获取用户习惯列表
   * @returns {Array} 习惯列表
   */
  async function fetchHabits() {
    console.log('[HabitStore] 获取习惯列表')
    try {
      const res = await request('/habits')
      habits.value = res
      console.log('[HabitStore] 习惯列表获取成功，共', res.length, '条')
      return res
    } catch (error) {
      console.error('[HabitStore] 获取习惯列表失败:', error.message)
      return []
    }
  }

  /**
   * 获取今日打卡记录
   * @returns {Array} 今日打卡记录列表
   */
  async function fetchTodayCheckins() {
    console.log('[HabitStore] 获取今日打卡记录')
    try {
      const res = await request('/habits/today/checkins')
      todayCheckins.value = res
      console.log('[HabitStore] 今日打卡记录获取成功，共', res.length, '条')
      return res
    } catch (error) {
      console.error('[HabitStore] 获取今日打卡记录失败:', error.message)
      return []
    }
  }

  /**
   * 打卡操作
   * @param {number} habitId - 习惯ID
   * @returns {object} 打卡记录
   */
  async function checkin(habitId) {
    const today = new Date().toISOString().split('T')[0]
    console.log('[HabitStore] 打卡操作:', habitId, ', 日期:', today)
    
    try {
      const res = await request('/habits/checkin', {
        method: 'POST',
        body: { habit_id: habitId, checkin_date: today }
      })
      
      // 更新本地状态
      await fetchTodayCheckins()
      await fetchStreak(habitId)
      
      console.log('[HabitStore] 打卡成功:', habitId)
      return res
    } catch (error) {
      console.error('[HabitStore] 打卡失败:', error.message)
      throw error
    }
  }

  /**
   * 取消打卡操作
   * @param {number} habitId - 习惯ID
   */
  async function undoCheckin(habitId) {
    const today = new Date().toISOString().split('T')[0]
    console.log('[HabitStore] 取消打卡:', habitId, ', 日期:', today)
    
    try {
      await request(`/habits/checkin/${habitId}/${today}`, {
        method: 'DELETE'
      })
      
      // 更新本地状态
      await fetchTodayCheckins()
      await fetchStreak(habitId)
      
      console.log('[HabitStore] 取消打卡成功:', habitId)
    } catch (error) {
      console.error('[HabitStore] 取消打卡失败:', error.message)
      throw error
    }
  }

  /**
   * 获取习惯的连续打卡天数
   * @param {number} habitId - 习惯ID
   * @returns {object} { current_streak, longest_streak }
   */
  async function fetchStreak(habitId) {
    console.log('[HabitStore] 获取连续打卡天数:', habitId)
    try {
      const res = await request(`/habits/${habitId}/streak`)
      streaks.value[habitId] = res
      console.log('[HabitStore] 连续天数获取成功:', habitId, '- 当前:', res.current_streak, ', 最长:', res.longest_streak)
      return res
    } catch (error) {
      console.error('[HabitStore] 获取连续打卡天数失败:', error.message)
      return { current_streak: 0, longest_streak: 0 }
    }
  }

  /**
   * 创建新习惯
   * @param {object} habitData - 习惯数据（name, icon, color, frequency）
   * @returns {object} 创建的习惯对象
   */
  async function createHabit(habitData) {
    console.log('[HabitStore] 创建习惯:', habitData.name)
    try {
      const res = await request('/habits', {
        method: 'POST',
        body: habitData
      })
      
      // 更新本地状态
      await fetchHabits()
      
      console.log('[HabitStore] 习惯创建成功:', res.name)
      return res
    } catch (error) {
      console.error('[HabitStore] 创建习惯失败:', error.message)
      throw error
    }
  }

  /**
   * 更新习惯信息
   * @param {object} habitData - 习惯数据（必须包含 id）
   * @returns {object} 更新后的习惯对象
   */
  async function updateHabit(habitData) {
    const habitId = habitData.id
    console.log('[HabitStore] 更新习惯:', habitId)
    try {
      const res = await request(`/habits/${habitId}`, {
        method: 'PUT',
        body: habitData
      })
      
      // 更新本地状态
      await fetchHabits()
      
      console.log('[HabitStore] 习惯更新成功:', habitId)
      return res
    } catch (error) {
      console.error('[HabitStore] 更新习惯失败:', error.message)
      throw error
    }
  }

  /**
   * 删除习惯
   * @param {number} habitId - 习惯ID
   */
  async function deleteHabit(habitId) {
    console.log('[HabitStore] 删除习惯:', habitId)
    try {
      await request(`/habits/${habitId}`, {
        method: 'DELETE'
      })
      
      // 更新本地状态
      await fetchHabits()
      
      // 清除连续天数缓存
      delete streaks.value[habitId]
      
      console.log('[HabitStore] 习惯删除成功:', habitId)
    } catch (error) {
      console.error('[HabitStore] 删除习惯失败:', error.message)
      throw error
    }
  }

  /**
   * 获取习惯的月度打卡日历
   * @param {number} habitId - 习惯ID
   * @param {number} year - 年份
   * @param {number} month - 月份
   * @returns {object} 日历数据 { day: true/false }
   */
  async function fetchCalendar(habitId, year, month) {
    console.log('[HabitStore] 获取打卡日历:', habitId, `${year}-${month}`)
    try {
      const res = await request(`/habits/${habitId}/calendar/${year}/${month}`)
      console.log('[HabitStore] 日历数据获取成功:', Object.keys(res.calendar).length, '天已打卡')
      return res.calendar
    } catch (error) {
      console.error('[HabitStore] 获取日历数据失败:', error.message)
      return {}
    }
  }

  /**
   * 检查习惯今日是否已打卡
   * @param {number} habitId - 习惯ID
   * @returns {boolean} 是否已打卡
   */
  function isCheckedIn(habitId) {
    const result = todayCheckins.value.some(c => c.habit_id === habitId)
    console.log('[HabitStore] 检查打卡状态:', habitId, '- 是否已打卡:', result)
    return result
  }

  // ==================== 返回状态和方法 ====================

  return {
    habits,
    todayCheckins,
    streaks,
    fetchHabits,
    fetchTodayCheckins,
    checkin,
    undoCheckin,
    fetchStreak,
    createHabit,
    updateHabit,
    deleteHabit,
    fetchCalendar,
    isCheckedIn
  }
})