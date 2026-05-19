<template>
  <!-- 打卡日历页面主容器 -->
  <div class="checkin-page">
    <!-- 页面头部 -->
    <div class="header">
      <div class="title">打卡日历</div>
      <div class="habit-selector" @click="showHabitPicker = true">
        <span class="selected-habit">{{ selectedHabit?.icon }} {{ selectedHabit?.name || '选择习惯' }}</span>
        <span class="arrow">▼</span>
      </div>
    </div>

    <!-- 日历区域 -->
    <div class="calendar">
      <div class="calendar-header">
        <text class="month-title">{{ currentYear }}年{{ currentMonth }}月</text>
        <div class="month-nav">
          <text class="nav-btn" @click="prevMonth">◀</text>
          <text class="nav-btn today-btn" @click="goToday">今天</text>
          <text class="nav-btn" @click="nextMonth">▶</text>
        </div>
      </div>

      <!-- 星期标题行 -->
      <div class="weekday-row">
        <text v-for="day in weekdays" :key="day" class="weekday">{{ day }}</text>
      </div>

      <!-- 日期网格 -->
      <div class="days-grid">
        <div
          v-for="(day, index) in calendarDays"
          :key="index"
          class="day-cell"
          :class="{
            'empty': !day,
            'today': day && isToday(day),
            'checked': day && calendarData[day],
            'future': day && isFuture(day)
          }"
          @click="day && !isFuture(day) && handleDayClick(day)"
        >
          <text v-if="day" class="day-text">{{ day }}</text>
          <div v-if="day && calendarData[day]" class="check-dot"></div>
        </div>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-card">
      <div class="stat-item">
        <text class="stat-value">{{ selectedHabitStats?.current_streak || 0 }}</text>
        <text class="stat-label">当前连续</text>
      </div>
      <div class="stat-divider"></div>
      <div class="stat-item">
        <text class="stat-value">{{ selectedHabitStats?.longest_streak || 0 }}</text>
        <text class="stat-label">最长连续</text>
      </div>
      <div class="stat-divider"></div>
      <div class="stat-item">
        <text class="stat-value">{{ selectedHabitStats?.completion_rate || 0 }}%</text>
        <text class="stat-label">完成率</text>
      </div>
    </div>

    <!-- 日期详情弹窗 -->
    <div v-if="showDayDetail" class="detail-modal" @click="closeDetail">
      <div class="detail-content" @click.stop>
        <div class="detail-header">
          <text class="detail-date">{{ detailDate }}</text>
          <text class="detail-close" @click="closeDetail">×</text>
        </div>
        <div class="detail-body">
          <div class="detail-status" :class="{ checked: selectedHabitCalendar[detailDay] }">
            <text class="status-icon">{{ selectedHabitCalendar[detailDay] ? '✓' : '×' }}</text>
            <text class="status-text">{{ selectedHabitCalendar[detailDay] ? '已打卡' : '未打卡' }}</text>
          </div>
        </div>
      </div>
    </div>

    <!-- 习惯选择器弹窗 -->
    <div v-if="showHabitPicker" class="picker-mask" @click="showHabitPicker = false">
      <div class="picker-content" @click.stop>
        <div class="picker-header">选择习惯</div>
        <div class="picker-body">
          <div
            v-for="habit in habits"
            :key="habit.id"
            class="picker-item"
            :class="{ selected: selectedHabit?.id === habit.id }"
            @click="selectHabit(habit)"
          >
            <span class="habit-icon">{{ habit.icon }}</span>
            <span class="habit-name">{{ habit.name }}</span>
            <span v-if="selectedHabit?.id === habit.id" class="check-mark">✓</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 底部导航栏 -->
    <TabBar />
  </div>
</template>

<script setup>
/**
 * 打卡日历页面 - 展示习惯的历史打卡记录
 * 主要功能：
 * 1. 显示指定习惯的月度打卡日历
 * 2. 切换月份查看历史记录
 * 3. 选择不同习惯查看打卡情况
 * 4. 显示习惯的统计数据（连续天数、完成率）
 * 5. 点击日期查看打卡详情
 */
import { ref, computed, onMounted, watch } from 'vue'
import { useHabitStore } from '../../stores/habit'
import TabBar from '../../components/TabBar.vue'

// 初始化习惯状态管理
const habitStore = useHabitStore()

// 星期标题数组
const weekdays = ['日', '一', '二', '三', '四', '五', '六']
// 从状态管理获取习惯列表
const habits = computed(() => habitStore.habits)

// 当前日期
const currentDate = new Date()
// 当前年份
const currentYear = ref(currentDate.getFullYear())
// 当前月份
const currentMonth = ref(currentDate.getMonth() + 1)

// 当前选中的习惯
const selectedHabit = ref(null)
// 选中习惯的统计数据
const selectedHabitStats = ref(null)
// 选中习惯的日历数据（记录哪些日期已打卡）
const selectedHabitCalendar = ref({})
// 是否显示习惯选择器
const showHabitPicker = ref(false)
// 是否显示日期详情弹窗
const showDayDetail = ref(false)
// 详情弹窗中的日期显示
const detailDate = ref('')
// 详情弹窗中的日期（日）
const detailDay = ref(null)

/**
 * 计算属性：生成日历日期数组
 * 返回当前月份的所有日期，包括填充的空日期（用于对齐星期）
 */
const calendarDays = computed(() => {
  const year = currentYear.value
  const month = currentMonth.value
  // 获取当月第一天是星期几
  const firstDay = new Date(year, month - 1, 1).getDay()
  // 获取当月天数
  const daysInMonth = new Date(year, month, 0).getDate()
  const days = []
  
  // 填充空白日期（上月剩余天数）
  for (let i = 0; i < firstDay; i++) {
    days.push(null)
  }
  
  // 添加当月日期
  for (let i = 1; i <= daysInMonth; i++) {
    days.push(i)
  }
  
  console.log('[Checkin] 生成日历:', year, '年', month, '月, 共', daysInMonth, '天')
  return days
})

/**
 * 计算属性：日历数据格式转换
 * 将选中习惯的日历数据转换为便于渲染的格式
 */
const calendarData = computed(() => {
  const data = {}
  for (const day in selectedHabitCalendar.value) {
    if (selectedHabitCalendar.value[day]) {
      const monthStr = String(currentMonth.value).padStart(2, '0')
      const dayStr = String(day).padStart(2, '0')
      data[`${currentYear.value}-${monthStr}-${dayStr}`] = true
    }
  }
  return data
})

/**
 * 页面挂载时执行初始化
 */
onMounted(async () => {
  console.log('[Checkin] 页面挂载，开始加载数据...')
  await habitStore.fetchHabits()
  
  if (habits.value.length > 0) {
    console.log('[Checkin] 习惯列表加载完成，共', habits.value.length, '个习惯')
    selectHabit(habits.value[0])
  } else {
    console.log('[Checkin] 暂无习惯')
  }
})

/**
 * 监听年月变化，重新加载日历数据
 */
watch([currentYear, currentMonth], () => {
  console.log('[Checkin] 年月变化:', currentYear.value, '年', currentMonth.value, '月')
  if (selectedHabit.value) {
    loadCalendarData()
  }
})

/**
 * 选择习惯
 * @param {object} habit - 习惯对象
 */
async function selectHabit(habit) {
  console.log('[Checkin] 选择习惯:', habit.name, ', ID:', habit.id)
  selectedHabit.value = habit
  showHabitPicker.value = false
  
  await loadCalendarData()
  await loadStats()
}

/**
 * 加载习惯的日历数据
 */
async function loadCalendarData() {
  if (!selectedHabit.value) return
  
  console.log('[Checkin] 加载日历数据:', selectedHabit.value.name, currentYear.value, currentMonth.value)
  
  try {
    const calendar = await habitStore.fetchCalendar(
      selectedHabit.value.id,
      currentYear.value,
      currentMonth.value
    )
    selectedHabitCalendar.value = calendar
    console.log('[Checkin] 日历数据加载成功:', Object.keys(calendar).length, '天已打卡')
  } catch (error) {
    console.error('[Checkin] 日历数据加载失败:', error)
    selectedHabitCalendar.value = {}
  }
}

/**
 * 加载习惯的统计数据
 */
async function loadStats() {
  if (!selectedHabit.value) return
  
  console.log('[Checkin] 加载统计数据:', selectedHabit.value.name)
  
  try {
    const stats = await habitStore.fetchStreak(selectedHabit.value.id)
    selectedHabitStats.value = stats
    console.log('[Checkin] 统计数据加载成功:', stats)
  } catch (error) {
    console.error('[Checkin] 统计数据加载失败:', error)
    selectedHabitStats.value = null
  }
}

/**
 * 切换到上月
 */
function prevMonth() {
  console.log('[Checkin] 切换到上月')
  if (currentMonth.value === 1) {
    currentMonth.value = 12
    currentYear.value--
  } else {
    currentMonth.value--
  }
}

/**
 * 切换到下月
 */
function nextMonth() {
  console.log('[Checkin] 切换到下月')
  if (currentMonth.value === 12) {
    currentMonth.value = 1
    currentYear.value++
  } else {
    currentMonth.value++
  }
}

/**
 * 返回今天
 */
function goToday() {
  console.log('[Checkin] 返回今天')
  const today = new Date()
  currentYear.value = today.getFullYear()
  currentMonth.value = today.getMonth() + 1
}

/**
 * 判断是否是今天
 * @param {number} day - 日期（日）
 * @returns {boolean} 是否是今天
 */
function isToday(day) {
  const today = new Date()
  const result = day === today.getDate() &&
    currentMonth.value === today.getMonth() + 1 &&
    currentYear.value === today.getFullYear()
  return result
}

/**
 * 判断是否是未来日期
 * @param {number} day - 日期（日）
 * @returns {boolean} 是否是未来日期
 */
function isFuture(day) {
  const today = new Date()
  const checkDate = new Date(currentYear.value, currentMonth.value - 1, day)
  const result = checkDate > today
  return result
}

/**
 * 点击日期处理
 * @param {number} day - 日期（日）
 */
function handleDayClick(day) {
  console.log('[Checkin] 点击日期:', currentYear.value, '-', currentMonth.value, '-', day)
  detailDay.value = day
  const monthStr = String(currentMonth.value).padStart(2, '0')
  const dayStr = String(day).padStart(2, '0')
  detailDate.value = `${currentYear.value}年${currentMonth.value}月${day}日`
  showDayDetail.value = true
}

/**
 * 关闭详情弹窗
 */
function closeDetail() {
  console.log('[Checkin] 关闭详情弹窗')
  showDayDetail.value = false
}
</script>

<style lang="scss" scoped>
/* 页面主容器 */
.checkin-page {
  min-height: 100vh;
  background: #FAFAFA;
  padding: 20px;
}

/* 页面头部 */
.header {
  margin-bottom: 20px;

  .title {
    font-size: 24px;
    font-weight: 600;
    color: #333;
    margin-bottom: 12px;
  }

  .habit-selector {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 16px;
    background: #FFFFFF;
    border-radius: 20px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

    .selected-habit {
      font-size: 14px;
      color: #333;
    }

    .arrow {
      font-size: 10px;
      color: #999;
    }
  }
}

/* 日历容器 */
.calendar {
  background: #FFFFFF;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  margin-bottom: 20px;
}

/* 日历头部 */
.calendar-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;

  .month-title {
    font-size: 18px;
    font-weight: 600;
    color: #333;
  }

  .month-nav {
    display: flex;
    gap: 12px;

    .nav-btn {
      font-size: 14px;
      color: #666;
      padding: 4px 8px;
    }

    .today-btn {
      color: #4A90E2;
    }
  }
}

/* 星期标题行 */
.weekday-row {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  margin-bottom: 8px;

  .weekday {
    text-align: center;
    font-size: 12px;
    color: #999;
    padding: 8px 0;
  }
}

/* 日期网格 */
.days-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 4px;
}

/* 日期单元格 */
.day-cell {
  aspect-ratio: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  position: relative;
  cursor: pointer;

  &.empty {
    cursor: default;
  }

  &.today {
    .day-text {
      color: #4A90E2;
      font-weight: 600;
    }
  }

  &.checked {
    background: #4A90E2;

    .day-text {
      color: #FFFFFF;
    }

    .check-dot {
      display: none;
    }
  }

  &.future {
    opacity: 0.3;
    cursor: default;
  }

  .day-text {
    font-size: 14px;
    color: #333;
  }

  .check-dot {
    position: absolute;
    bottom: 4px;
    width: 4px;
    height: 4px;
    background: #4A90E2;
    border-radius: 50%;
  }
}

/* 统计卡片 */
.stats-card {
  display: flex;
  background: #FFFFFF;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  margin-bottom: 20px;

  .stat-item {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;

    .stat-value {
      font-size: 24px;
      font-weight: 600;
      color: #4A90E2;
      margin-bottom: 4px;
    }

    .stat-label {
      font-size: 12px;
      color: #999;
    }
  }

  .stat-divider {
    width: 1px;
    background: #F0F0F0;
    margin: 0 12px;
  }
}

/* 详情弹窗遮罩 */
.detail-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

/* 详情弹窗内容 */
.detail-content {
  width: 280px;
  background: #FFFFFF;
  border-radius: 16px;
  overflow: hidden;
}

/* 详情弹窗头部 */
.detail-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #F0F0F0;

  .detail-date {
    font-size: 16px;
    font-weight: 600;
    color: #333;
  }

  .detail-close {
    font-size: 24px;
    color: #999;
  }
}

/* 详情弹窗内容区 */
.detail-body {
  padding: 20px;

  .detail-status {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 16px;
    background: #FFF5F5;
    border-radius: 12px;

    &.checked {
      background: #E8F5E9;

      .status-icon {
        color: #4CAF50;
      }
    }

    .status-icon {
      font-size: 24px;
      color: #F44336;
    }

    .status-text {
      font-size: 16px;
      color: #333;
    }
  }
}

/* 选择器遮罩 */
.picker-mask {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: flex-end;
  z-index: 1000;
}

/* 选择器内容 */
.picker-content {
  width: 100%;
  background: #FFFFFF;
  border-radius: 16px 16px 0 0;
  max-height: 60vh;
  overflow: hidden;
}

/* 选择器头部 */
.picker-header {
  text-align: center;
  font-size: 18px;
  font-weight: 600;
  color: #333;
  padding: 20px;
  border-bottom: 1px solid #F0F0F0;
}

/* 选择器内容区 */
.picker-body {
  max-height: 50vh;
  overflow-y: auto;
  padding: 12px 20px;
}

/* 选择器项 */
.picker-item {
  display: flex;
  align-items: center;
  padding: 16px 0;
  border-bottom: 1px solid #F5F5F5;

  &.selected {
    .habit-name {
      color: #4A90E2;
      font-weight: 600;
    }
  }

  .habit-icon {
    font-size: 24px;
    margin-right: 12px;
  }

  .habit-name {
    flex: 1;
    font-size: 16px;
    color: #333;
  }

  .check-mark {
    color: #4A90E2;
    font-size: 18px;
  }
}
</style>
