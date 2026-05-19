<template>
  <div class="dashboard">
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6" :xs="12">
        <div class="stat-card">
          <div class="stat-icon blue">
            <el-icon><User /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.total_users || 0 }}</span>
            <span class="stat-label">总用户数</span>
          </div>
        </div>
      </el-col>
      <el-col :span="6" :xs="12">
        <div class="stat-card">
          <div class="stat-icon green">
            <el-icon><UserFilled /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.today_active_users || 0 }}</span>
            <span class="stat-label">今日活跃</span>
          </div>
        </div>
      </el-col>
      <el-col :span="6" :xs="12">
        <div class="stat-card">
          <div class="stat-icon orange">
            <el-icon><Pointer /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.today_checkin_rate || 0 }}%</span>
            <span class="stat-label">今日打卡率</span>
          </div>
        </div>
      </el-col>
      <el-col :span="6" :xs="12">
        <div class="stat-card">
          <div class="stat-icon purple">
            <el-icon><Checked /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.total_checkins || 0 }}</span>
            <span class="stat-label">今日打卡数</span>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="charts-row">
      <el-col :span="16" :xs="24">
        <div class="chart-card">
          <div class="card-header">
            <span class="card-title">📈 打卡趋势</span>
          </div>
          <div ref="trendChartRef" class="chart-container"></div>
        </div>
      </el-col>
      <el-col :span="8" :xs="24">
        <div class="chart-card">
          <div class="card-header">
            <span class="card-title">📊 习惯分布</span>
          </div>
          <div ref="pieChartRef" class="chart-container"></div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { api } from '../../stores/user'
import * as echarts from 'echarts'

const trendChartRef = ref<HTMLElement>()
const pieChartRef = ref<HTMLElement>()

let trendChart: echarts.ECharts | null = null
let pieChart: echarts.ECharts | null = null

const stats = reactive({
  total_users: 0,
  today_active_users: 0,
  today_checkin_rate: 0,
  total_checkins: 0,
  habits_distribution: {} as Record<string, number>,
  checkin_trend: [] as Array<{ date: string; count: number }>
})

onMounted(async () => {
  await loadDashboardData()
  initCharts()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  trendChart?.dispose()
  pieChart?.dispose()
})

async function loadDashboardData() {
  try {
    const data = await api.get('/admin/dashboard/stats')
    Object.assign(stats, data)
  } catch (error) {
    console.error('加载数据失败:', error)
  }
}

function initCharts() {
  if (trendChartRef.value) {
    trendChart = echarts.init(trendChartRef.value)
    updateTrendChart()
  }

  if (pieChartRef.value) {
    pieChart = echarts.init(pieChartRef.value)
    updatePieChart()
  }
}

function updateTrendChart() {
  if (!trendChart) return
  const dates = stats.checkin_trend.map((item: any) => item.date)
  const counts = stats.checkin_trend.map((item: any) => item.count)

  trendChart.setOption({
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#E0F7FA',
      borderWidth: 1,
      textStyle: {
        color: '#3E2723'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: dates,
      boundaryGap: false,
      axisLine: {
        lineStyle: {
          color: '#E0F7FA'
        }
      },
      axisLabel: {
        color: '#6D4C41'
      }
    },
    yAxis: {
      type: 'value',
      axisLine: {
        show: false
      },
      axisTick: {
        show: false
      },
      splitLine: {
        lineStyle: {
          color: '#E0F7FA',
          type: 'dashed'
        }
      },
      axisLabel: {
        color: '#6D4C41'
      }
    },
    series: [
      {
        name: '打卡数',
        type: 'line',
        smooth: true,
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(129, 212, 250, 0.4)' },
            { offset: 1, color: 'rgba(129, 212, 250, 0.05)' }
          ])
        },
        lineStyle: {
          color: '#81D4FA',
          width: 3
        },
        itemStyle: {
          color: '#4FC3F7'
        },
        data: counts
      }
    ]
  })
}

function updatePieChart() {
  if (!pieChart) return
  const data = Object.entries(stats.habits_distribution).map(([name, value]) => ({ name, value }))

  const colors = ['#81D4FA', '#B2EBF2', '#DCEDC8', '#FFF3E0', '#FFECB3', '#FFCDD2']

  pieChart.setOption({
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#E0F7FA',
      borderWidth: 1,
      textStyle: {
        color: '#3E2723'
      },
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: '5%',
      top: 'center',
      textStyle: {
        color: '#6D4C41'
      }
    },
    series: [
      {
        type: 'pie',
        radius: ['45%', '75%'],
        center: ['40%', '50%'],
        avoidLabelOverlap: false,
        label: {
          show: false
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 14,
            fontWeight: 'bold',
            color: '#3E2723'
          },
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.1)'
          }
        },
        itemStyle: {
          borderRadius: 8,
          borderColor: '#fff',
          borderWidth: 2
        },
        color: colors,
        data
      }
    ]
  })
}

function handleResize() {
  trendChart?.resize()
  pieChart?.resize()
}
</script>

<style lang="scss" scoped>
.dashboard {
  .stats-row {
    margin-bottom: 24px;
  }

  .stat-card {
    background: var(--bg-card);
    border-radius: var(--radius-lg);
    padding: 24px;
    display: flex;
    align-items: center;
    gap: 20px;
    box-shadow: var(--shadow-light);
    transition: all var(--transition-normal);
    position: relative;
    overflow: hidden;

    &::before {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      width: 4px;
      height: 100%;
      background: linear-gradient(180deg, var(--accent-color) 0%, var(--accent-dark) 100%);
      border-radius: var(--radius-lg) 0 0 var(--radius-lg);
    }

    &:hover {
      transform: translateY(-4px);
      box-shadow: var(--shadow-hover);
    }

    .stat-icon {
      width: 64px;
      height: 64px;
      border-radius: var(--radius-md);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 28px;
      color: white;
      flex-shrink: 0;
      transition: transform var(--transition-fast);

      &:hover {
        transform: scale(1.05);
      }

      &.blue {
        background: linear-gradient(135deg, var(--accent-color) 0%, var(--accent-dark) 100%);
      }

      &.green {
        background: linear-gradient(135deg, #81C784 0%, #4CAF50 100%);
      }

      &.orange {
        background: linear-gradient(135deg, #FFB74D 0%, #FF9800 100%);
      }

      &.purple {
        background: linear-gradient(135deg, #CE93D8 0%, #9C27B0 100%);
      }
    }

    .stat-info {
      display: flex;
      flex-direction: column;
      gap: 4px;

      .stat-value {
        font-size: 32px;
        font-weight: 700;
        color: var(--text-primary);
        line-height: 1.2;
      }

      .stat-label {
        font-size: 14px;
        color: var(--text-muted);
        letter-spacing: 0.5px;
      }
    }
  }

  .charts-row {
    .chart-card {
      background: var(--bg-card);
      border-radius: var(--radius-lg);
      padding: 24px;
      box-shadow: var(--shadow-light);
      transition: all var(--transition-normal);

      &:hover {
        box-shadow: var(--shadow-hover);
      }

      .card-header {
        margin-bottom: 20px;

        .card-title {
          font-size: 16px;
          font-weight: 600;
          color: var(--text-primary);
          letter-spacing: 0.5px;
        }
      }

      .chart-container {
        height: 320px;
      }
    }
  }

  @media (max-width: 768px) {
    .stats-row {
      margin-bottom: 16px;
    }

    .stat-card {
      padding: 20px;
      gap: 16px;

      .stat-icon {
        width: 52px;
        height: 52px;
        font-size: 24px;
      }

      .stat-info {
        .stat-value {
          font-size: 26px;
        }
      }
    }

    .charts-row {
      .chart-card {
        padding: 20px;

        .chart-container {
          height: 260px;
        }
      }
    }
  }
}
</style>
