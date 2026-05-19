<template>
  <div class="statistics-page">
    <div class="header">
      <div class="title">数据统计</div>
      <div class="view-toggle">
        <span
          v-for="view in viewOptions"
          :key="view.value"
          class="view-btn"
          :class="{ active: currentView === view.value }"
          @click="currentView = view.value"
        >{{ view.label }}</span>
      </div>
    </div>

    <div class="overview-card">
      <div class="overview-title">总体概览</div>
      <div class="overview-grid">
        <div class="overview-item">
          <text class="overview-value">{{ stats.total_habits }}</text>
          <text class="overview-label">习惯数</text>
        </div>
        <div class="overview-item">
          <text class="overview-value">{{ stats.today_checkins }}</text>
          <text class="overview-label">今日打卡</text>
        </div>
        <div class="overview-item">
          <text class="overview-value">{{ stats.current_streak }}</text>
          <text class="overview-label">当前连续</text>
        </div>
        <div class="overview-item">
          <text class="overview-value">{{ stats.longest_streak }}</text>
          <text class="overview-label">最长连续</text>
        </div>
      </div>
      <div class="completion-rate">
        <div class="rate-circle" :style="{ '--completion-rate': (stats.completion_rate || 0) + '%' }">
          <text class="rate-value">{{ stats.completion_rate || 0 }}%</text>
        </div>
        <text class="rate-label">综合完成率</text>
      </div>
    </div>

    <div class="chart-section">
      <div class="section-title">打卡趋势</div>
      <div class="trend-chart">
        <div
          v-for="(item, index) in trendData"
          :key="index"
          class="trend-bar"
        >
          <div class="bar" :style="{ height: getBarHeight(item.count) + '%' }"></div>
          <text class="bar-label">{{ formatDate(item.date) }}</text>
        </div>
      </div>
    </div>

    <div class="chart-section">
      <div class="section-title">各习惯完成率</div>
      <div class="habits-completion">
        <div
          v-for="habit in habitsCompletion"
          :key="habit.habit_id"
          class="completion-item"
        >
          <div class="habit-info">
            <span class="habit-icon">{{ habit.icon }}</span>
            <span class="habit-name">{{ habit.habit_name }}</span>
          </div>
          <div class="progress-bar">
            <div class="progress-fill" :style="{ width: habit.completion_rate + '%', backgroundColor: habit.color }"></div>
          </div>
          <text class="completion-value">{{ habit.completion_rate }}%</text>
        </div>
      </div>
    </div>

    <div class="chart-section">
      <div class="section-title">待办完成</div>
      <div class="todo-stats">
        <div class="todo-item">
          <text class="todo-value">{{ stats.completed_todos || 0 }}</text>
          <text class="todo-label">已完成</text>
        </div>
        <div class="todo-item">
          <text class="todo-value">{{ (stats.total_todos || 0) - (stats.completed_todos || 0) }}</text>
          <text class="todo-label">进行中</text>
        </div>
        <div class="todo-item">
          <text class="todo-value">{{ stats.total_diaries || 0 }}</text>
          <text class="todo-label">日记数</text>
        </div>
      </div>
    </div>
  </div>

  <TabBar />
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { request } from '../../stores/user'
import TabBar from '../../components/TabBar.vue'

const currentView = ref('week')
const viewOptions = [
  { label: '日', value: 'day' },
  { label: '周', value: 'week' },
  { label: '月', value: 'month' }
]

const viewDays = {
  day: 1,
  week: 7,
  month: 30
}

const stats = ref({
  total_habits: 0,
  today_checkins: 0,
  current_streak: 0,
  longest_streak: 0,
  completion_rate: 0,
  total_todos: 0,
  completed_todos: 0,
  total_diaries: 0
})

const trendData = ref([])
const habitsCompletion = ref([])
const maxTrendCount = ref(1)

const maxBarHeight = 100

onMounted(async () => {
  await loadStatistics()
})

watch(currentView, async () => {
  await loadStatistics()
})

async function loadStatistics() {
  try {
    const days = viewDays[currentView.value]
    const [overviewRes, trendRes, habitsRes] = await Promise.all([
      request('/statistics/overview'),
      request(`/statistics/checkin/trend?days=${days}`),
      request(`/statistics/habits/completion-rates?days=${days}`)
    ])
    stats.value = overviewRes
    trendData.value = trendRes.trend
    habitsCompletion.value = habitsRes.habits
    maxTrendCount.value = Math.max(...trendData.value.map(t => t.count), 1)
  } catch (error) {
    console.error('加载统计数据失败:', error)
  }
}

function getBarHeight(count) {
  if (maxTrendCount.value === 0) return 0
  return (count / maxTrendCount.value) * maxBarHeight
}

function formatDate(dateStr) {
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}/${date.getDate()}`
}
</script>

<style lang="scss" scoped>
.statistics-page {
  min-height: 100vh;
  background: #FAFAFA;
  padding: 20px;
}

.header {
  margin-bottom: 20px;

  .title {
    font-size: 24px;
    font-weight: 600;
    color: #333;
    margin-bottom: 16px;
  }

  .view-toggle {
    display: inline-flex;
    background: #FFFFFF;
    border-radius: 20px;
    padding: 4px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

    .view-btn {
      padding: 6px 16px;
      font-size: 14px;
      color: #666;
      border-radius: 16px;
      transition: all 0.2s;

      &.active {
        background: #4A90E2;
        color: #FFFFFF;
      }
    }
  }
}

.overview-card {
  background: #FFFFFF;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  margin-bottom: 20px;

  .overview-title {
    font-size: 16px;
    font-weight: 600;
    color: #333;
    margin-bottom: 16px;
  }

  .overview-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
    margin-bottom: 20px;

    .overview-item {
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 16px;
      background: #F8F9FA;
      border-radius: 12px;

      .overview-value {
        font-size: 24px;
        font-weight: 600;
        color: #4A90E2;
        margin-bottom: 4px;
      }

      .overview-label {
        font-size: 12px;
        color: #999;
      }
    }
  }

  .completion-rate {
        display: flex;
        align-items: center;
        gap: 16px;

        .rate-circle {
          width: 80px;
          height: 80px;
          border-radius: 50%;
          background: conic-gradient(#4A90E2 var(--completion-rate, 0%), #E8F4FD 0%);
          display: flex;
          align-items: center;
          justify-content: center;

          .rate-value {
            width: 64px;
            height: 64px;
            background: #FFFFFF;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 18px;
            font-weight: 600;
            color: #4A90E2;
          }
        }

        .rate-label {
          font-size: 14px;
          color: #666;
        }
      }
}

.chart-section {
  background: #FFFFFF;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  margin-bottom: 20px;

  .section-title {
    font-size: 16px;
    font-weight: 600;
    color: #333;
    margin-bottom: 16px;
  }
}

.trend-chart {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  height: 120px;
  padding-top: 20px;

  .trend-bar {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    height: 100%;

    .bar {
      width: 24px;
      background: linear-gradient(180deg, #4A90E2 0%, #E8F4FD 100%);
      border-radius: 4px 4px 0 0;
      transition: height 0.3s;
      margin-top: auto;
    }

    .bar-label {
      font-size: 10px;
      color: #999;
      margin-top: 8px;
    }
  }
}

.habits-completion {
  display: flex;
  flex-direction: column;
  gap: 16px;

  .completion-item {
    display: flex;
    align-items: center;
    gap: 12px;

    .habit-info {
      width: 80px;
      display: flex;
      align-items: center;
      gap: 4px;

      .habit-icon {
        font-size: 18px;
      }

      .habit-name {
        font-size: 14px;
        color: #333;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
    }

    .progress-bar {
      flex: 1;
      height: 8px;
      background: #F0F0F0;
      border-radius: 4px;
      overflow: hidden;

      .progress-fill {
        height: 100%;
        border-radius: 4px;
        transition: width 0.3s;
      }
    }

    .completion-value {
      width: 45px;
      font-size: 14px;
      color: #666;
      text-align: right;
    }
  }
}

.todo-stats {
  display: flex;
  justify-content: space-around;

  .todo-item {
    display: flex;
    flex-direction: column;
    align-items: center;

    .todo-value {
      font-size: 28px;
      font-weight: 600;
      color: #4A90E2;
      margin-bottom: 4px;
    }

    .todo-label {
      font-size: 12px;
      color: #999;
    }
  }
}
</style>
