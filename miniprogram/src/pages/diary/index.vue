<template>
  <!-- 心情日记页面主容器 -->
  <div class="diary-page">
    <!-- 页面头部区域 -->
    <div class="header">
      <div class="title">心情日记</div>
      <div class="date-display">{{ currentDate }}</div>
    </div>

    <!-- 日记表单区域 -->
    <div class="diary-form">
      <!-- 心情选择器 -->
      <div class="mood-selector">
        <text class="label">今天的心情</text>
        <div class="mood-options">
          <span
            v-for="mood in moodOptions"
            :key="mood.value"
            class="mood-option"
            :class="{ selected: selectedMood === mood.value }"
            @click="selectedMood = mood.value"
          >
            <span class="mood-emoji">{{ mood.emoji }}</span>
            <span class="mood-label">{{ mood.label }}</span>
          </span>
        </div>
      </div>

      <!-- 内容输入框 -->
      <div class="content-input">
        <text class="label">写点什么</text>
        <textarea
          v-model="diaryContent"
          class="textarea"
          placeholder="记录今天的点点滴滴..."
          maxlength="500"
        ></textarea>
        <text class="char-count">{{ diaryContent.length }}/500</text>
      </div>

      <!-- 保存按钮 -->
      <button class="save-btn" :disabled="!canSave" @click="saveDiary">
        保存日记
      </button>
    </div>

    <!-- 历史日记区域 -->
    <div class="history-section">
      <div class="section-header">
        <text class="section-title">历史日记</text>
        <text class="more-btn" @click="goToHistory">查看全部</text>
      </div>

      <!-- 加载状态 -->
      <div v-if="loadingHistory" class="loading">
        <div class="loading-spinner"></div>
      </div>

      <!-- 空状态 -->
      <div v-else-if="recentDiaries.length === 0" class="empty-history">
        <text>还没有日记记录</text>
      </div>

      <!-- 日记列表 -->
      <div v-else class="diary-list">
        <div
          v-for="diary in recentDiaries"
          :key="diary.id"
          class="diary-item"
          @click="viewDiary(diary)"
        >
          <div class="diary-mood">{{ getMoodEmoji(diary.mood) }}</div>
          <div class="diary-info">
            <text class="diary-date">{{ formatDiaryDate(diary.diary_date) }}</text>
            <text class="diary-preview">{{ diary.content.slice(0, 50) }}...</text>
          </div>
        </div>
      </div>
    </div>

    <!-- 日记详情弹窗 -->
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

    <!-- Toast提示 -->
    <div v-if="showToast" class="toast">{{ toastMessage }}</div>

    <!-- 底部导航栏 -->
    <TabBar />
  </div>
</template>

<script setup>
/**
 * 心情日记页面 - 记录用户每日心情和日记内容
 * 功能包括：选择心情、撰写日记、保存日记、查看历史记录
 */
import { ref, computed, onMounted } from 'vue'
import { request } from '../../stores/user'
import TabBar from '../../components/TabBar.vue'

/**
 * 心情选项配置
 * value: 心情标识（用于存储）
 * emoji: 心情表情符号
 * label: 心情标签文字
 */
const moodOptions = [
  { value: 'great', emoji: '😄', label: '很棒' },
  { value: 'good', emoji: '😃', label: '不错' },
  { value: 'okay', emoji: '😐', label: '一般' },
  { value: 'bad', emoji: '😔', label: '低落' },
  { value: 'terrible', emoji: '😢', label: '糟糕' }
]

const TOAST_DISPLAY_DURATION = 2000

// 当前选中的心情
const selectedMood = ref('')
// 日记内容
const diaryContent = ref('')
// 最近日记列表
const recentDiaries = ref([])
// 加载状态
const loadingHistory = ref(false)
// 是否显示详情弹窗
const showDetail = ref(false)
// 详情弹窗中的日记数据
const detailDiary = ref(null)
// Toast显示状态
const showToast = ref(false)
// Toast提示消息
const toastMessage = ref('')

/**
 * 显示Toast提示
 * @param {string} msg - 提示消息内容
 */
function showToastMsg(msg) {
  console.log('[Diary] 显示Toast提示:', msg)
  toastMessage.value = msg
  showToast.value = true
  setTimeout(() => {
    showToast.value = false
  }, TOAST_DISPLAY_DURATION)
}

/**
 * 计算属性：当前日期显示字符串
 * 格式：YYYY年MM月DD日 周X
 */
const currentDate = computed(() => {
  const now = new Date()
  const weekdays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
  return `${now.getFullYear()}年${now.getMonth() + 1}月${now.getDate()}日 ${weekdays[now.getDay()]}`
})

/**
 * 计算属性：是否可以保存日记
 * 条件：已选择心情 且 内容不为空
 */
const canSave = computed(() => {
  const result = selectedMood.value && diaryContent.value.trim().length > 0
  console.log('[Diary] 可保存状态:', result, '| 心情:', selectedMood.value, '| 内容长度:', diaryContent.value.length)
  return result
})

/**
 * 页面挂载时执行
 */
onMounted(async () => {
  console.log('[Diary] 页面挂载，开始加载最近日记...')
  await loadRecentDiaries()
})

/**
 * 加载最近日记列表（最多5条）
 */
async function loadRecentDiaries() {
  console.log('[Diary] 开始加载最近日记...')
  loadingHistory.value = true
  
  try {
    console.log('[Diary] 请求API: /diaries?limit=5')
    const response = await request('/diaries?limit=5')
    recentDiaries.value = response
    console.log('[Diary] 日记加载成功，共', response.length, '条')
  } catch (error) {
    console.error('[Diary] 加载日记失败:', error)
    showToastMsg('加载失败')
  } finally {
    loadingHistory.value = false
    console.log('[Diary] 加载完成，loading状态设为false')
  }
}

/**
 * 根据心情值获取对应的表情符号
 * @param {string} mood - 心情标识
 * @returns {string} 表情符号
 */
function getMoodEmoji(mood) {
  const found = moodOptions.find(m => m.value === mood)
  const emoji = found ? found.emoji : '😐'
  console.log('[Diary] 心情转换:', mood, '->', emoji)
  return emoji
}

/**
 * 格式化日记日期显示
 * @param {string} dateStr - ISO日期字符串
 * @returns {string} 格式化后的日期（MM月DD日）
 */
function formatDiaryDate(dateStr) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const formatted = `${date.getMonth() + 1}月${date.getDate()}日`
  console.log('[Diary] 日期格式化:', dateStr, '->', formatted)
  return formatted
}

/**
 * 保存日记
 * 验证表单后提交到后端API
 */
async function saveDiary() {
  // 验证保存条件
  if (!canSave.value) {
    console.log('[Diary] 保存失败：条件不满足')
    return
  }
  
  // 获取今天日期（YYYY-MM-DD格式）
  const today = new Date().toISOString().split('T')[0]
  
  console.log('[Diary] 开始保存日记:', {
    mood: selectedMood.value,
    content: diaryContent.value,
    diary_date: today
  })
  
  try {
    // 调用后端API保存日记
    await request('/diaries', {
      method: 'POST',
      body: {
        mood: selectedMood.value,
        content: diaryContent.value,
        diary_date: today
      }
    })
    
    console.log('[Diary] 日记保存成功')
    showToastMsg('保存成功')
    
    // 清空表单
    selectedMood.value = ''
    diaryContent.value = ''
    console.log('[Diary] 表单已清空')
    
    // 重新加载日记列表
    await loadRecentDiaries()
  } catch (error) {
    console.error('[Diary] 保存失败:', error)
    showToastMsg('保存失败')
  }
}

/**
 * 查看日记详情
 * @param {object} diary - 日记对象
 */
function viewDiary(diary) {
  console.log('[Diary] 查看日记详情:', diary.id)
  detailDiary.value = diary
  showDetail.value = true
}

/**
 * 关闭详情弹窗
 */
function closeDetail() {
  console.log('[Diary] 关闭日记详情弹窗')
  showDetail.value = false
  detailDiary.value = null
}

function goToHistory() {
  console.log('[Diary] 跳转到历史日记页面')
  uni.navigateTo({
    url: '/pages/diary/history'
  })
}
</script>

<style lang="scss" scoped>
/* 页面主容器 */
.diary-page {
  min-height: 100vh;
  background: linear-gradient(180deg, #FFF8E1 0%, #FAFAFA 100%);
  padding: 20px;
}

/* 页面头部 */
.header {
  margin-bottom: 24px;

  .title {
    font-size: 24px;
    font-weight: 600;
    color: #333;
    margin-bottom: 8px;
  }

  .date-display {
    font-size: 14px;
    color: #666;
  }
}

/* 日记表单 */
.diary-form {
  background: #FFFFFF;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  margin-bottom: 24px;
}

/* 心情选择器 */
.mood-selector {
  margin-bottom: 20px;

  .label {
    display: block;
    font-size: 14px;
    color: #666;
    margin-bottom: 12px;
  }

  .mood-options {
    display: flex;
    justify-content: space-between;

    .mood-option {
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 12px;
      border-radius: 12px;
      background: #F8F9FA;
      transition: all 0.2s;
      min-width: 60px;

      &.selected {
        background: #FFF8E1;
        transform: scale(1.05);
      }

      .mood-emoji {
        font-size: 28px;
        margin-bottom: 4px;
      }

      .mood-label {
        font-size: 11px;
        color: #666;
      }
    }
  }
}

/* 内容输入框 */
.content-input {
  margin-bottom: 20px;
  position: relative;

  .label {
    display: block;
    font-size: 14px;
    color: #666;
    margin-bottom: 12px;
  }

  .textarea {
    width: 100%;
    height: 150px;
    padding: 12px;
    border: 1px solid #E0E0E0;
    border-radius: 12px;
    font-size: 14px;
    line-height: 1.6;
    resize: none;
    box-sizing: border-box;
  }

  .char-count {
    position: absolute;
    right: 12px;
    bottom: 12px;
    font-size: 11px;
    color: #999;
  }
}

/* 保存按钮 */
.save-btn {
  width: 100%;
  height: 48px;
  background: linear-gradient(135deg, #FF9800 0%, #FFB74D 100%);
  color: #FFFFFF;
  font-size: 16px;
  font-weight: 600;
  border: none;
  border-radius: 24px;
  box-shadow: 0 4px 12px rgba(255, 152, 0, 0.3);

  &:disabled {
    background: #E0E0E0;
    box-shadow: none;
  }
}

/* 历史日记区域 */
.history-section {
  background: #FFFFFF;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

/* 区域头部 */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;

  .section-title {
    font-size: 16px;
    font-weight: 600;
    color: #333;
  }

  .more-btn {
    font-size: 13px;
    color: #4A90E2;
  }
}

/* 加载状态 */
.loading {
  display: flex;
  justify-content: center;
  padding: 40px 0;

  .loading-spinner {
    width: 32px;
    height: 32px;
    border: 3px solid #FFF8E1;
    border-top-color: #FF9800;
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
  }
}

/* 旋转动画 */
@keyframes spin {
  to { transform: rotate(360deg); }
}

/* 空状态 */
.empty-history {
  text-align: center;
  padding: 40px 0;
  color: #999;
  font-size: 14px;
}

/* 日记列表 */
.diary-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

/* 日记项 */
.diary-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: #F8F9FA;
  border-radius: 12px;

  .diary-mood {
    font-size: 32px;
  }

  .diary-info {
    flex: 1;
    display: flex;
    flex-direction: column;

    .diary-date {
      font-size: 13px;
      color: #999;
      margin-bottom: 4px;
    }

    .diary-preview {
      font-size: 14px;
      color: #333;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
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
  padding: 20px;
}

/* 详情内容 */
.detail-content {
  width: 100%;
  max-height: 70vh;
  background: #FFFFFF;
  border-radius: 16px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

/* 详情头部 */
.detail-header {
  display: flex;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #F0F0F0;
  gap: 12px;

  .detail-mood {
    font-size: 32px;
  }

  .detail-date {
    flex: 1;
    font-size: 16px;
    color: #333;
  }

  .close-btn {
    font-size: 28px;
    color: #999;
  }
}

/* 详情内容区 */
.detail-body {
  padding: 20px;
  overflow-y: auto;

  .detail-content-text {
    font-size: 15px;
    line-height: 1.8;
    color: #333;
  }
}
</style>
