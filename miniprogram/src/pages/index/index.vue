<template>
  <div class="index-page">
    <!-- 页面头部 -->
    <div class="header">
      <div class="greeting">{{ greeting }}，开始新的一天！</div>
      <div class="date">{{ currentDate }}</div>
    </div>

    <!-- 习惯区域 -->
    <div class="habits-section">
      <div class="section-title">
        <span>我的习惯</span>
        <span class="check-count">{{ checkedInCount }}/{{ habits.length }} 已打卡</span>
      </div>

      <!-- 加载状态 -->
      <div v-if="loading" class="loading">
        <div class="loading-spinner"></div>
        <text>加载中...</text>
      </div>

      <!-- 空状态 -->
      <div v-if="habits.length === 0" class="empty-state">
        <div class="empty-icon">✨</div>
        <div class="empty-text">还没有习惯，点击下方添加吧</div>
        <!-- 添加习惯卡片 - 空状态时显示 -->
        <div class="habit-card add-card" @click="showAddHabit">
          <div class="add-icon">+</div>
          <div class="add-text">添加习惯</div>
        </div>
      </div>

      <!-- 习惯卡片网格 -->
      <div v-else class="habits-grid">
        <div
          v-for="habit in habits"
          :key="habit.id"
          class="habit-card"
          :class="{ checked: isCheckedIn(habit.id), pressing: longPressingId === habit.id }"
          :style="{ '--habit-color': habit.color }"
          @click="handleCheckin(habit)"
          @contextmenu.prevent="showHabitOptions(habit)"
          @touchstart="startLongPress(habit)"
          @touchend="cancelLongPress"
          @touchcancel="cancelLongPress"
        >
          <div class="habit-icon">{{ habit.icon }}</div>
          <div class="habit-name">{{ habit.name }}</div>
          <div class="habit-streak" v-if="getStreak(habit.id) > 0">
            🔥 {{ getStreak(habit.id) }}天
          </div>
          <div v-if="isCheckedIn(habit.id)" class="check-overlay">
            <span class="check-icon">✓</span>
          </div>
        </div>

        <!-- 添加习惯卡片 -->
        <div class="habit-card add-card" @click="showAddHabit">
          <div class="add-icon">+</div>
          <div class="add-text">添加习惯</div>
        </div>
      </div>
    </div>

    <!-- Toast提示 -->
    <div v-if="showToast" class="toast" :class="toastClass">
      {{ toastMessage }}
    </div>

    <!-- 添加习惯弹窗 -->
    <div v-if="showAddModal" class="modal-mask" @click="closeAddModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">添加自定义习惯</div>
        <div class="modal-body">
          <div class="form-item">
            <text class="label">习惯名称</text>
            <input v-model="newHabit.name" class="input" placeholder="请输入习惯名称" :maxlength="MAX_HABIT_NAME_LENGTH" />
          </div>
          <div class="form-item">
            <text class="label">打卡频率</text>
            <div class="frequency-selector">
              <span
                v-for="freq in frequencyOptions"
                :key="freq.value"
                class="frequency-option"
                :class="{ selected: newHabit.frequency === freq.value }"
                @click="newHabit.frequency = freq.value"
              >{{ freq.label }}</span>
            </div>
          </div>
          <div class="form-item">
            <text class="label">选择图标</text>
            <div class="icon-selector">
              <span
                v-for="icon in iconOptions"
                :key="icon"
                class="icon-option"
                :class="{ selected: newHabit.icon === icon }"
                @click="newHabit.icon = icon"
              >{{ icon }}</span>
            </div>
          </div>
          <div class="form-item">
            <text class="label">选择颜色</text>
            <div class="color-selector">
              <span
                v-for="color in colorOptions"
                :key="color"
                class="color-option"
                :class="{ selected: newHabit.color === color }"
                :style="{ backgroundColor: color }"
                @click="newHabit.color = color"
              ></span>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-cancel" @click="closeAddModal">取消</button>
          <button class="btn btn-confirm" @click="confirmAddHabit">确认</button>
        </div>
      </div>
    </div>

    <!-- 编辑习惯弹窗 -->
    <div v-if="showEditModal" class="modal-mask" @click="closeEditModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">编辑习惯</div>
        <div class="modal-body">
          <div class="form-item">
            <text class="label">习惯名称</text>
            <input v-model="editHabitForm.name" class="input" placeholder="请输入习惯名称" :maxlength="MAX_HABIT_NAME_LENGTH" />
          </div>
          <div class="form-item">
            <text class="label">打卡频率</text>
            <div class="frequency-selector">
              <span
                v-for="freq in frequencyOptions"
                :key="freq.value"
                class="frequency-option"
                :class="{ selected: editHabitForm.frequency === freq.value }"
                @click="editHabitForm.frequency = freq.value"
              >{{ freq.label }}</span>
            </div>
          </div>
          <div class="form-item">
            <text class="label">选择图标</text>
            <div class="icon-selector">
              <span
                v-for="icon in iconOptions"
                :key="icon"
                class="icon-option"
                :class="{ selected: editHabitForm.icon === icon }"
                @click="editHabitForm.icon = icon"
              >{{ icon }}</span>
            </div>
          </div>
          <div class="form-item">
            <text class="label">选择颜色</text>
            <div class="color-selector">
              <span
                v-for="color in colorOptions"
                :key="color"
                class="color-option"
                :class="{ selected: editHabitForm.color === color }"
                :style="{ backgroundColor: color }"
                @click="editHabitForm.color = color"
              ></span>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-cancel" @click="closeEditModal">取消</button>
          <button class="btn btn-delete" @click="confirmDeleteHabitFromEdit">删除</button>
          <button class="btn btn-confirm" @click="confirmEditHabit">保存</button>
        </div>
      </div>
    </div>

    <!-- 习惯操作菜单 -->
    <div v-if="showHabitMenu" class="action-sheet-mask" @click="closeHabitMenu">
      <div class="action-sheet" @click.stop>
        <div class="action-sheet-item" @click="editHabitFromMenu">
          <span class="action-sheet-icon">✏️</span>
          <span class="action-sheet-text">编辑习惯</span>
        </div>
        <div class="action-sheet-item danger" @click="confirmDeleteHabitFromMenu">
          <span class="action-sheet-icon">🗑️</span>
          <span class="action-sheet-text">删除习惯</span>
        </div>
        <div class="action-sheet-item cancel" @click="closeHabitMenu">
          <span class="action-sheet-text">取消</span>
        </div>
      </div>
    </div>

    <!-- 底部导航栏 -->
    <TabBar />
  </div>
</template>

<script setup>
/**
 * 首页 - 展示用户习惯列表和打卡功能
 * 主要功能：
 * 1. 根据时间显示问候语
 * 2. 展示用户的习惯卡片
 * 3. 支持打卡/取消打卡操作
 * 4. 添加新习惯
 * 5. 编辑和删除习惯
 * 6. 设置习惯频率（每日/工作日/周末/每周）
 * 7. 长按/右键显示操作菜单
 * 8. 显示连续打卡天数（streak）
 */
import { ref, computed, onMounted } from 'vue'
import { useHabitStore } from '../../stores/habit'
import { logReporter } from '../../utils/logReporter'
import TabBar from '../../components/TabBar.vue'

// 初始化习惯状态管理
const habitStore = useHabitStore()

// 响应式状态
const loading = ref(true)           // 数据加载状态
const showToast = ref(false)        // Toast显示状态
const toastMessage = ref('')        // Toast消息内容
const toastClass = ref('')          // Toast样式类
const showAddModal = ref(false)     // 添加习惯弹窗显示状态
const showEditModal = ref(false)    // 编辑习惯弹窗显示状态
const showHabitMenu = ref(false)    // 习惯操作菜单显示状态
const habitToEdit = ref(null)       // 待编辑的习惯
const newHabit = ref({              // 新习惯表单数据
  name: '',
  icon: '📌',
  color: '#4A90E2',
  frequency: 'daily'
})
const editHabitForm = ref({         // 编辑习惯表单数据
  id: null,
  name: '',
  icon: '📌',
  color: '#4A90E2',
  frequency: 'daily'
})
const longPressTimer = ref(null)    // 长按定时器
const longPressingId = ref(null)    // 当前正在长按的习惯ID

// 图标选项列表
const iconOptions = ['📌', '🌅', '💧', '🏃', '📚', '🌙', '🎯', '💪', '🧘', '✍️', '🎨', '🎵']
// 颜色选项列表
const colorOptions = ['#4A90E2', '#FF9800', '#4CAF50', '#9C27B0', '#673AB7', '#E91E63', '#00BCD4', '#FF5722']
// 频率选项列表
const frequencyOptions = [
  { label: '每天', value: 'daily' },
  { label: '工作日', value: 'weekday' },
  { label: '周末', value: 'weekend' },
  { label: '每周', value: 'weekly' }
]

const LONG_PRESS_DURATION = 500
const MAX_HABIT_NAME_LENGTH = 20
const MAX_DIARY_CONTENT_LENGTH = 500
const TOAST_DISPLAY_DURATION = 2000

// 从状态管理获取数据
const habits = computed(() => habitStore.habits)
const todayCheckins = computed(() => habitStore.todayCheckins)
const streaks = computed(() => habitStore.streaks)

/**
 * 计算属性：今日已打卡数量
 */
const checkedInCount = computed(() => {
  const checkedIds = todayCheckins.value.map(c => c.habit_id)
  const count = habits.value.filter(h => checkedIds.includes(h.id)).length
  console.log('[Index] 今日已打卡:', count, '/', habits.value.length)
  return count
})

/**
 * 计算属性：根据当前时间显示问候语
 */
const greeting = computed(() => {
  const hour = new Date().getHours()
  let greet = ''
  if (hour < 6) greet = '凌晨好'
  else if (hour < 9) greet = '早上好'
  else if (hour < 12) greet = '上午好'
  else if (hour < 14) greet = '中午好'
  else if (hour < 18) greet = '下午好'
  else if (hour < 22) greet = '晚上好'
  else greet = '夜深了'
  console.log('[Index] 当前时间:', hour, '点 -> 问候语:', greet)
  return greet
})

/**
 * 计算属性：当前日期显示字符串
 */
const currentDate = computed(() => {
  const now = new Date()
  const weekdays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
  const dateStr = `${now.getMonth() + 1}月${now.getDate()}日 ${weekdays[now.getDay()]}`
  console.log('[Index] 当前日期:', dateStr)
  return dateStr
})

/**
 * 页面挂载时执行初始化
 */
onMounted(async () => {
  console.log('[Index] 页面挂载，开始加载数据...')
  // 上报页面访问日志
  logReporter.reportPageView('/pages/index/index')
  await loadData()
})

/**
 * 加载习惯数据
 */
async function loadData() {
  console.log('[Index] 开始加载习惯数据...')
  loading.value = true
  
  try {
    console.log('[Index] 并行请求：习惯列表和今日打卡记录')
    await Promise.all([
      habitStore.fetchHabits(),
      habitStore.fetchTodayCheckins()
    ])
    
    console.log('[Index] 习惯列表:', habits.value.length, '条')
    console.log('[Index] 今日打卡:', todayCheckins.value.length, '条')
    
    // 加载每个习惯的连续打卡天数
    console.log('[Index] 加载连续打卡天数...')
    for (const habit of habits.value) {
      await habitStore.fetchStreak(habit.id)
    }
    console.log('[Index] 连续打卡天数加载完成')
    
  } catch (error) {
    console.error('[Index] 数据加载失败:', error)
  } finally {
    loading.value = false
    console.log('[Index] 数据加载完成，loading状态设为false')
  }
}

/**
 * 检查习惯是否已打卡
 * @param {number} habitId - 习惯ID
 * @returns {boolean} 是否已打卡
 */
function isCheckedIn(habitId) {
  const result = habitStore.isCheckedIn(habitId)
  console.log('[Index] 习惯', habitId, '已打卡:', result)
  return result
}

/**
 * 获取习惯的连续打卡天数
 * @param {number} habitId - 习惯ID
 * @returns {number} 连续天数
 */
function getStreak(habitId) {
  const streak = streaks.value[habitId]?.current_streak || 0
  return streak
}

/**
 * 处理打卡/取消打卡操作
 * @param {object} habit - 习惯对象
 */
async function handleCheckin(habit) {
  console.log('[Index] 处理打卡操作，习惯:', habit.name, ', ID:', habit.id)
  
  try {
    if (isCheckedIn(habit.id)) {
      console.log('[Index] 取消打卡:', habit.name)
      await habitStore.undoCheckin(habit.id)
      showToastMsg('已取消打卡', 'warn')
    } else {
      console.log('[Index] 执行打卡:', habit.name)
      await habitStore.checkin(habit.id)
      await habitStore.fetchStreak(habit.id)
      showToastMsg(`打卡成功！🔥连续${getStreak(habit.id)}天`, 'success')
      
      // 上报打卡日志
      logReporter.reportHabitCheckin(habit.name, habit.id)
    }
  } catch (error) {
    console.error('[Index] 打卡操作失败:', error)
    showToastMsg(error.message || '操作失败', 'error')
  }
}

/**
 * 显示习惯操作选项（右键/长按）
 * @param {object} habit - 习惯对象
 */
function showHabitOptions(habit) {
  console.log('[Index] 显示习惯操作菜单:', habit.name)
  habitToEdit.value = habit
  showHabitMenu.value = true
}

/**
 * 关闭习惯操作菜单
 */
function closeHabitMenu() {
  console.log('[Index] 关闭习惯操作菜单')
  showHabitMenu.value = false
  habitToEdit.value = null
}

/**
 * 开始长按计时
 * @param {object} habit - 习惯对象
 */
function startLongPress(habit) {
  console.log('[Index] 开始长按计时:', habit.name)
  longPressingId.value = habit.id
  longPressTimer.value = setTimeout(() => {
    showHabitOptions(habit)
    longPressingId.value = null
  }, LONG_PRESS_DURATION)
}

/**
 * 取消长按计时
 */
function cancelLongPress() {
  console.log('[Index] 取消长按计时')
  if (longPressTimer.value) {
    clearTimeout(longPressTimer.value)
    longPressTimer.value = null
  }
  longPressingId.value = null
}

/**
 * 从菜单编辑习惯
 */
function editHabitFromMenu() {
  console.log('[Index] 从菜单编辑习惯:', habitToEdit.value?.name)
  editHabitForm.value = {
    id: habitToEdit.value.id,
    name: habitToEdit.value.name,
    icon: habitToEdit.value.icon,
    color: habitToEdit.value.color,
    frequency: habitToEdit.value.frequency || 'daily'
  }
  showHabitMenu.value = false
  showEditModal.value = true
}

/**
 * 从菜单确认删除习惯
 */
async function confirmDeleteHabitFromMenu() {
  console.log('[Index] 从菜单删除习惯:', habitToEdit.value?.name)
  showHabitMenu.value = false
  await confirmDeleteHabit(habitToEdit.value)
}

/**
 * 从编辑弹窗确认删除习惯
 */
async function confirmDeleteHabitFromEdit() {
  console.log('[Index] 从编辑弹窗删除习惯:', habitToEdit.value?.name)
  showEditModal.value = false
  await confirmDeleteHabit(habitToEdit.value)
}

/**
 * 确认删除习惯
 * @param {object} habit - 习惯对象
 */
async function confirmDeleteHabit(habit) {
  if (!confirm(`确定要删除习惯"${habit.name}"吗？`)) {
    console.log('[Index] 用户取消删除习惯')
    return
  }
  
  console.log('[Index] 确认删除习惯:', habit.name)
  
  try {
    await habitStore.deleteHabit(habit.id)
    console.log('[Index] 习惯删除成功:', habit.name)
    showToastMsg('删除成功', 'success')
  } catch (error) {
    console.error('[Index] 习惯删除失败:', error)
    showToastMsg('删除失败', 'error')
  }
}

/**
 * 关闭编辑习惯弹窗
 */
function closeEditModal() {
  console.log('[Index] 关闭编辑习惯弹窗')
  showEditModal.value = false
  habitToEdit.value = null
  editHabitForm.value = { id: null, name: '', icon: '📌', color: '#4A90E2', frequency: 'daily' }
}

/**
 * 确认编辑习惯
 */
async function confirmEditHabit() {
  if (!editHabitForm.value.name.trim()) {
    console.log('[Index] 编辑习惯失败：名称为空')
    showToastMsg('请输入习惯名称', 'warn')
    return
  }
  
  console.log('[Index] 确认编辑习惯:', editHabitForm.value)
  
  try {
    await habitStore.updateHabit(editHabitForm.value)
    closeEditModal()
    console.log('[Index] 习惯编辑成功:', editHabitForm.value.name)
    showToastMsg('保存成功', 'success')
  } catch (error) {
    console.error('[Index] 习惯编辑失败:', error)
    showToastMsg(error.message || '保存失败', 'error')
  }
}

/**
 * 显示添加习惯弹窗
 */
function showAddHabit() {
  console.log('[Index] 显示添加习惯弹窗')
  newHabit.value = { name: '', icon: '📌', color: '#4A90E2', frequency: 'daily' }
  showAddModal.value = true
}

/**
 * 关闭添加习惯弹窗
 */
function closeAddModal() {
  console.log('[Index] 关闭添加习惯弹窗')
  showAddModal.value = false
}

/**
 * 确认添加习惯
 */
async function confirmAddHabit() {
  if (!newHabit.value.name.trim()) {
    console.log('[Index] 添加习惯失败：名称为空')
    showToastMsg('请输入习惯名称', 'warn')
    return
  }
  
  console.log('[Index] 确认添加习惯:', newHabit.value)
  
  try {
    await habitStore.createHabit(newHabit.value)
    closeAddModal()
    console.log('[Index] 习惯添加成功:', newHabit.value.name)
    showToastMsg('添加成功', 'success')
  } catch (error) {
    console.error('[Index] 习惯添加失败:', error)
    showToastMsg(error.message || '添加失败', 'error')
  }
}

/**
 * 显示Toast提示
 * @param {string} msg - 提示消息
 * @param {string} type - 提示类型（success/error/warn/info）
 */
function showToastMsg(msg, type = 'info') {
  console.log('[Index] 显示Toast:', type, '-', msg)
  toastMessage.value = msg
  toastClass.value = type
  showToast.value = true
  setTimeout(() => {
    showToast.value = false
    console.log('[Index] Toast隐藏')
  }, 2000)
}
</script>

<style lang="scss" scoped>
/* 页面主容器 */
.index-page {
  min-height: 100vh;
  background: linear-gradient(180deg, #E8F4FD 0%, #FAFAFA 100%);
  padding: 20px;
  padding-bottom: 80px;
}

/* 页面头部 */
.header {
  padding: 20px 0 30px;
}

.greeting {
  font-size: 28px;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.date {
  font-size: 14px;
  color: #666;
}

/* 习惯区域 */
.habits-section {
  .section-title {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
    font-size: 18px;
    font-weight: 600;
    color: #333;

    .check-count {
      font-size: 14px;
      color: #4A90E2;
      font-weight: normal;
    }
  }
}

/* 加载状态 */
.loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 60px 0;

  .loading-spinner {
    width: 40px;
    height: 40px;
    border: 3px solid #E8F4FD;
    border-top-color: #4A90E2;
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
  }

  text {
    margin-top: 16px;
    color: #999;
    font-size: 14px;
  }
}

/* 旋转动画 */
@keyframes spin {
  to { transform: rotate(360deg); }
}

/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 60px 0;

  .empty-icon {
    font-size: 60px;
    margin-bottom: 16px;
  }

  .empty-text {
    color: #999;
    font-size: 14px;
  }
}

/* 习惯卡片网格 */
.habits-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

/* 习惯卡片 */
.habit-card {
  position: relative;
  background: #FFFFFF;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  transition: transform 0.2s, box-shadow 0.2s;
  overflow: hidden;
  user-select: none;

  &:active {
    transform: scale(0.96);
  }

  &.checked {
    background: linear-gradient(135deg, var(--habit-color) 0%, var(--habit-color) 100%);
    opacity: 0.9;

    .habit-icon,
    .habit-name,
    .habit-streak {
      color: #FFFFFF;
    }
  }

  &.pressing {
    transform: scale(0.95);
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
    background: var(--habit-color);
    opacity: 0.8;

    .habit-icon,
    .habit-name,
    .habit-streak {
      color: #FFFFFF;
    }
  }

  .habit-icon {
    font-size: 36px;
    margin-bottom: 8px;
  }

  .habit-name {
    font-size: 16px;
    font-weight: 600;
    color: #333;
    margin-bottom: 4px;
  }

  .habit-streak {
    font-size: 12px;
    color: #666;
  }

  .check-overlay {
    position: absolute;
    top: 12px;
    right: 12px;
    width: 24px;
    height: 24px;
    background: #FFFFFF;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;

    .check-icon {
      color: var(--habit-color);
      font-size: 14px;
      font-weight: bold;
    }
  }
}

/* 添加习惯卡片 */
.add-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border: 2px dashed #E0E0E0;
  background: transparent;
  box-shadow: none;

  .add-icon {
    font-size: 32px;
    color: #999;
    margin-bottom: 4px;
  }

  .add-text {
    font-size: 14px;
    color: #999;
  }
}

/* Toast提示 */
.toast {
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  padding: 12px 24px;
  border-radius: 8px;
  font-size: 14px;
  z-index: 9999;
  animation: fadeIn 0.3s;

  &.success {
    background: #4CAF50;
    color: #FFFFFF;
  }

  &.error {
    background: #F44336;
    color: #FFFFFF;
  }

  &.warn {
    background: #FF9800;
    color: #FFFFFF;
  }

  &.info {
    background: rgba(0, 0, 0, 0.7);
    color: #FFFFFF;
  }
}

/* Toast淡入动画 */
@keyframes fadeIn {
  from { opacity: 0; transform: translate(-50%, -50%) scale(0.8); }
  to { opacity: 1; transform: translate(-50%, -50%) scale(1); }
}

/* 弹窗遮罩 */
.modal-mask {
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

/* 弹窗内容 */
.modal-content {
  width: 100%;
  background: #FFFFFF;
  border-radius: 16px 16px 0 0;
  padding-bottom: env(safe-area-inset-bottom);
}

/* 弹窗头部 */
.modal-header {
  text-align: center;
  font-size: 18px;
  font-weight: 600;
  color: #333;
  padding: 20px;
  border-bottom: 1px solid #F0F0F0;
}

/* 弹窗内容区 */
.modal-body {
  padding: 20px;
}

/* 表单项 */
.form-item {
  margin-bottom: 20px;

  .label {
    display: block;
    font-size: 14px;
    color: #666;
    margin-bottom: 8px;
  }

  .input {
    width: 100%;
    height: 44px;
    padding: 0 16px;
    border: 1px solid #E0E0E0;
    border-radius: 8px;
    font-size: 14px;
    box-sizing: border-box;
  }
}

/* 频率选择器 */
.frequency-selector {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;

  .frequency-option {
    padding: 8px 16px;
    border-radius: 20px;
    background: #F5F5F5;
    font-size: 14px;
    color: #666;
    cursor: pointer;
    transition: all 0.2s;

    &.selected {
      background: #4A90E2;
      color: #FFFFFF;
    }
  }
}

/* 图标选择器 */
.icon-selector {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;

  .icon-option {
    width: 44px;
    height: 44px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
    border-radius: 8px;
    background: #F5F5F5;
    cursor: pointer;
    transition: background 0.2s;

    &.selected {
      background: #E8F4FD;
    }
  }
}

/* 颜色选择器 */
.color-selector {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;

  .color-option {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    cursor: pointer;
    border: 3px solid transparent;
    transition: border-color 0.2s;

    &.selected {
      border-color: #333;
    }
  }
}

/* 弹窗底部按钮区 */
.modal-footer {
  display: flex;
  padding: 16px 20px;
  gap: 12px;

  .btn {
    flex: 1;
    height: 44px;
    border-radius: 8px;
    font-size: 16px;
    border: none;
  }

  .btn-cancel {
    background: #F5F5F5;
    color: #666;
  }

  .btn-delete {
    background: #F44336;
    color: #FFFFFF;
  }

  .btn-confirm {
    background: #4A90E2;
    color: #FFFFFF;
  }
}

/* 操作菜单遮罩 */
.action-sheet-mask {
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

/* 操作菜单内容 */
.action-sheet {
  width: 100%;
  background: #FFFFFF;
  border-radius: 16px 16px 0 0;
  padding-bottom: env(safe-area-inset-bottom);
}

/* 操作菜单项 */
.action-sheet-item {
  display: flex;
  align-items: center;
  padding: 16px 20px;
  gap: 12px;
  cursor: pointer;
  transition: background 0.2s;

  &:active {
    background: #F5F5F5;
  }

  &.danger {
    .action-sheet-text {
      color: #F44336;
    }
  }

  &.cancel {
    border-top: 8px solid #F5F5F5;
  }

  .action-sheet-icon {
    font-size: 20px;
  }

  .action-sheet-text {
    font-size: 16px;
    color: #333;
  }
}
</style>
