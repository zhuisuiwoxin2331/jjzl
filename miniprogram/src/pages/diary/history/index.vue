<template>
  <div class="history-page">
    <div class="header">
      <text class="back-btn" @click="goBack">← 返回</text>
      <text class="title">历史日记</text>
    </div>

    <div class="filter-section">
      <div class="mood-filter">
        <span
          v-for="mood in moodOptions"
          :key="mood.value"
          class="mood-filter-btn"
          :class="{ selected: selectedMood === mood.value }"
          @click="toggleMoodFilter(mood.value)"
        >
          {{ mood.emoji }}
        </span>
      </div>
    </div>

    <div v-if="loading" class="loading">
      <div class="loading-spinner"></div>
    </div>

    <div v-else-if="diaries.length === 0" class="empty-state">
      <text>暂无日记记录</text>
    </div>

    <div v-else class="diary-list">
      <div
        v-for="diary in diaries"
        :key="diary.id"
        class="diary-item"
        @click="viewDiary(diary)"
      >
        <div class="diary-mood">{{ getMoodEmoji(diary.mood) }}</div>
        <div class="diary-info">
          <text class="diary-date">{{ formatDiaryDate(diary.diary_date) }}</text>
          <text class="diary-preview">{{ diary.content.slice(0, 80) }}{{ diary.content.length > 80 ? '...' : '' }}</text>
        </div>
      </div>
    </div>

    <div v-if="showDetail" class="detail-modal" @click="closeDetail">
      <div class="detail-content" @click.stop>
        <div class="detail-header">
          <div class="detail-mood">{{ getMoodEmoji(detailDiary?.mood) }}</div>
          <text class="detail-date">{{ formatDiaryDate(detailDiary?.diary_date) }}</text>
          <text class="close-btn" @click="closeDetail">×</text>
        </div>
        <div class="detail-body">
          <text class="detail-content-text">{{ detailDiary?.content }}</text>
        </div>
      </div>
    </div>

    <div v-if="showToast" class="toast">{{ toastMessage }}</div>

    <TabBar />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import TabBar from '@/components/TabBar.vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const diaries = ref([])
const loading = ref(true)
const selectedMood = ref('')
const showDetail = ref(false)
const detailDiary = ref(null)
const showToast = ref(false)
const toastMessage = ref('')

const moodOptions = [
  { value: 'happy', emoji: '😊', label: '开心' },
  { value: 'excited', emoji: '🤩', label: '兴奋' },
  { value: 'calm', emoji: '😌', label: '平静' },
  { value: 'worried', emoji: '😟', label: '担忧' },
  { value: 'sad', emoji: '😢', label: '难过' },
  { value: 'angry', emoji: '😠', label: '生气' },
]

const TOAST_DISPLAY_DURATION = 2000

function getMoodEmoji(mood) {
  const option = moodOptions.find(m => m.value === mood)
  return option ? option.emoji : '😐'
}

function formatDiaryDate(dateStr) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const month = date.getMonth() + 1
  const day = date.getDate()
  const weekdays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
  const weekday = weekdays[date.getDay()]
  return `${month}月${day}日 ${weekday}`
}

function goBack() {
  router.back()
}

function toggleMoodFilter(mood) {
  if (selectedMood.value === mood) {
    selectedMood.value = ''
  } else {
    selectedMood.value = mood
  }
  loadDiaries()
}

async function loadDiaries() {
  loading.value = true
  try {
    const params = {}
    if (selectedMood.value) {
      params.mood = selectedMood.value
    }
    const result = await request('/diaries', { params })
    diaries.value = result.items || []
  } catch (error) {
    console.error('[History] 加载日记失败:', error)
    showToastMsg('加载失败')
  } finally {
    loading.value = false
  }
}

function viewDiary(diary) {
  detailDiary.value = diary
  showDetail.value = true
}

function closeDetail() {
  showDetail.value = false
  detailDiary.value = null
}

function showToastMsg(msg) {
  toastMessage.value = msg
  showToast.value = true
  setTimeout(() => {
    showToast.value = false
  }, TOAST_DISPLAY_DURATION)
}

onMounted(() => {
  loadDiaries()
})
</script>

<script>
import request from '@/utils/request'

export default {
  methods: {
    request
  }
}
</script>

<style lang="scss" scoped>
.history-page {
  min-height: 100vh;
  background: linear-gradient(180deg, #FFF8E1 0%, #FAFAFA 100%);
  padding-bottom: 100px;
}

.header {
  display: flex;
  align-items: center;
  padding: 40px 20px 20px;
  background: #FFE082;

  .back-btn {
    font-size: 16px;
    color: #666;
    margin-right: 15px;
  }

  .title {
    font-size: 20px;
    font-weight: bold;
    color: #333;
  }
}

.filter-section {
  padding: 15px 20px;
  background: #FFFDE7;

  .mood-filter {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;

    .mood-filter-btn {
      width: 40px;
      height: 40px;
      border-radius: 50%;
      background: #fff;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 20px;
      border: 2px solid #eee;

      &.selected {
        border-color: #4A90E2;
        background: #E3F2FD;
      }
    }
  }
}

.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 60px 20px;

  .loading-spinner {
    width: 40px;
    height: 40px;
    border: 4px solid #E0E0E0;
    border-top-color: #4A90E2;
    border-radius: 50%;
    animation: spin 1s linear infinite;
  }
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 60px 20px;
  color: #999;
  font-size: 14px;
}

.diary-list {
  padding: 15px 20px;

  .diary-item {
    display: flex;
    background: #fff;
    border-radius: 12px;
    padding: 15px;
    margin-bottom: 12px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

    .diary-mood {
      font-size: 32px;
      margin-right: 15px;
    }

    .diary-info {
      flex: 1;
      display: flex;
      flex-direction: column;

      .diary-date {
        font-size: 14px;
        color: #666;
        margin-bottom: 5px;
      }

      .diary-preview {
        font-size: 14px;
        color: #333;
        line-height: 1.5;
      }
    }
  }
}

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

  .detail-content {
    background: #fff;
    border-radius: 16px;
    width: 90%;
    max-height: 80vh;
    overflow: hidden;

    .detail-header {
      display: flex;
      align-items: center;
      padding: 20px;
      background: #FFE082;

      .detail-mood {
        font-size: 32px;
        margin-right: 15px;
      }

      .detail-date {
        flex: 1;
        font-size: 16px;
        color: #333;
      }

      .close-btn {
        font-size: 28px;
        color: #666;
        padding: 0 10px;
      }
    }

    .detail-body {
      padding: 20px;

      .detail-content-text {
        font-size: 15px;
        line-height: 1.8;
        color: #333;
      }
    }
  }
}

.toast {
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background: rgba(0, 0, 0, 0.75);
  color: #fff;
  padding: 12px 24px;
  border-radius: 8px;
  font-size: 14px;
  z-index: 2000;
}
</style>