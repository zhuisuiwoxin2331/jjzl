<template>
  <div class="profile-page">
    <div class="profile-header">
      <div class="avatar-section">
        <div class="avatar">
          <img v-if="userInfo?.avatar" :src="userInfo.avatar" class="avatar-img" />
          <span v-else class="avatar-placeholder">{{ userInfo?.nickname?.slice(0, 1) || '游' }}</span>
        </div>
        <div class="user-info">
          <text class="nickname">{{ userInfo?.nickname || '游客用户' }}</text>
          <text class="phone">{{ formatPhone(userInfo?.phone) }}</text>
        </div>
      </div>
    </div>

    <div class="menu-section">
      <div class="menu-item" @click="goToEditProfile">
        <span class="menu-icon">👤</span>
        <span class="menu-text">编辑资料</span>
        <span class="menu-arrow">›</span>
      </div>
      <div class="menu-item" @click="goToHabitTemplate">
        <span class="menu-icon">📋</span>
        <span class="menu-text">习惯模板</span>
        <span class="menu-arrow">›</span>
      </div>
      <div class="menu-item" @click="goToDataExport">
        <span class="menu-icon">📊</span>
        <span class="menu-text">数据导出</span>
        <span class="menu-arrow">›</span>
      </div>
      <div class="menu-item" @click="goToSettings">
        <span class="menu-icon">⚙️</span>
        <span class="menu-text">设置</span>
        <span class="menu-arrow">›</span>
      </div>
      <div class="menu-item" @click="goToAbout">
        <span class="menu-icon">ℹ️</span>
        <span class="menu-text">关于</span>
        <span class="menu-arrow">›</span>
      </div>
    </div>

    <div class="action-section">
      <button class="logout-btn" @click="handleLogout">退出登录</button>
    </div>

    <div class="version-info">
      <text>极简自律 v1.0.0</text>
    </div>

    <!-- Toast 提示 -->
    <div v-if="showToast" class="toast" :class="toastClass">{{ toastMessage }}</div>

    <!-- 编辑资料弹窗 -->
    <div v-if="showEditModal" class="modal-mask" @click="closeEditModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">编辑资料</div>
        <div class="modal-body">
          <div class="form-item">
            <text class="label">昵称</text>
            <input v-model="editForm.nickname" class="input" placeholder="请输入昵称" maxlength="20" />
          </div>
          <div class="form-item">
            <text class="label">手机号</text>
            <input v-model="editForm.phone" class="input" placeholder="请输入手机号" maxlength="11" />
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-cancel" @click="closeEditModal">取消</button>
          <button class="btn btn-confirm" @click="saveProfile">保存</button>
        </div>
      </div>
    </div>

    <!-- 习惯模板弹窗 -->
    <div v-if="showTemplateModal" class="modal-mask" @click="closeTemplateModal">
      <div class="modal-content template-modal" @click.stop>
        <div class="modal-header">习惯模板</div>
        <div class="modal-body">
          <div v-if="templatesLoading" class="loading">
            <div class="loading-spinner"></div>
          </div>
          <div v-else-if="templates.length === 0" class="empty-state">
            <text>暂无模板</text>
          </div>
          <div v-else class="template-list">
            <div
              v-for="template in templates"
              :key="template.id"
              class="template-item"
              @click="useTemplate(template)"
            >
              <span class="template-icon">{{ template.icon }}</span>
              <span class="template-name">{{ template.name }}</span>
              <span class="template-arrow">›</span>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-confirm" @click="closeTemplateModal">关闭</button>
        </div>
      </div>
    </div>

    <!-- 关于弹窗 -->
    <div v-if="showAboutModal" class="modal-mask" @click="closeAboutModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">关于</div>
        <div class="modal-body about-content">
          <div class="about-icon">🌱</div>
          <text class="about-title">极简自律</text>
          <text class="about-version">v1.0.0</text>
          <text class="about-desc">一款帮助用户培养良好生活习惯的自律工具。</text>
          <text class="about-features">功能特点：</text>
          <ul class="features-list">
            <li>✅ 习惯打卡</li>
            <li>📅 打卡日历</li>
            <li>📊 数据统计</li>
            <li>📝 待办清单</li>
            <li>💭 心情日记</li>
          </ul>
        </div>
        <div class="modal-footer">
          <button class="btn btn-confirm" @click="closeAboutModal">确定</button>
        </div>
      </div>
    </div>

    <!-- 设置弹窗 -->
    <div v-if="showSettingsModal" class="modal-mask" @click="closeSettingsModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">设置</div>
        <div class="modal-body">
          <div class="settings-list">
            <div class="settings-item" @click="clearCache">
              <span class="settings-icon">🗑️</span>
              <span class="settings-text">清除缓存</span>
              <span class="settings-arrow">›</span>
            </div>
            <div class="settings-item" @click="showNotificationSettings">
              <span class="settings-icon">🔔</span>
              <span class="settings-text">通知设置</span>
              <span class="settings-arrow">›</span>
            </div>
            <div class="settings-item" @click="goToFeedback">
              <span class="settings-icon">💬</span>
              <span class="settings-text">意见反馈</span>
              <span class="settings-arrow">›</span>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-confirm" @click="closeSettingsModal">关闭</button>
        </div>
      </div>
    </div>

    <TabBar />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '../../stores/user'
import { useHabitStore } from '../../stores/habit'
import { request } from '../../stores/user'
import TabBar from '../../components/TabBar.vue'
import { logReporter } from '../../utils/logReporter'

const userStore = useUserStore()
const habitStore = useHabitStore()

const userInfo = computed(() => userStore.userInfo)
const showToast = ref(false)
const toastMessage = ref('')
const toastClass = ref('')

// 编辑资料
const showEditModal = ref(false)
const editForm = ref({
  nickname: '',
  phone: ''
})

// 习惯模板
const showTemplateModal = ref(false)
const templates = ref([])
const templatesLoading = ref(false)

// 关于
const showAboutModal = ref(false)

// 设置
const showSettingsModal = ref(false)

onMounted(() => {
  editForm.value = {
    nickname: userInfo.value?.nickname || '',
    phone: userInfo.value?.phone || ''
  }
})

function formatPhone(phone) {
  if (!phone) return '未绑定手机号'
  return phone.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2')
}

function showToastMsg(msg, type = 'success') {
  toastMessage.value = msg
  toastClass.value = type
  showToast.value = true
  setTimeout(() => {
    showToast.value = false
  }, 2000)
}

// 编辑资料
function goToEditProfile() {
  showEditModal.value = true
}

function closeEditModal() {
  showEditModal.value = false
}

async function saveProfile() {
  if (!editForm.value.nickname.trim()) {
    showToastMsg('请输入昵称', 'warn')
    return
  }
  try {
    await request('/auth/me', {
      method: 'PUT',
      body: {
        nickname: editForm.value.nickname,
        phone: editForm.value.phone
      }
    })
    await userStore.fetchUserInfo()
    closeEditModal()
    showToastMsg('保存成功')
  } catch (error) {
    console.error('保存失败:', error)
    showToastMsg('保存失败', 'error')
  }
}

// 习惯模板
function goToHabitTemplate() {
  showTemplateModal.value = true
  loadTemplates()
}

function closeTemplateModal() {
  showTemplateModal.value = false
}

async function loadTemplates() {
  templatesLoading.value = true
  try {
    templates.value = await request('/habits/templates')
  } catch (error) {
    console.error('加载模板失败:', error)
    templates.value = []
  } finally {
    templatesLoading.value = false
  }
}

async function useTemplate(template) {
  try {
    await habitStore.createHabit({
      name: template.name,
      icon: template.icon,
      color: template.color,
      frequency: template.frequency
    })
    closeTemplateModal()
    showToastMsg('已添加到我的习惯')
  } catch (error) {
    showToastMsg('添加失败', 'error')
  }
}

// 数据导出
function goToDataExport() {
  showToastMsg('正在准备数据...')
  setTimeout(() => {
    const data = {
      habits: [],
      checkins: [],
      todos: [],
      diaries: [],
      exportTime: new Date().toISOString()
    }
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `jjzl-data-${Date.now()}.json`
    a.click()
    URL.revokeObjectURL(url)
    showToastMsg('导出成功')
  }, 500)
}

// 设置
function goToSettings() {
  showSettingsModal.value = true
}

function closeSettingsModal() {
  showSettingsModal.value = false
}

function clearCache() {
  if (confirm('确定要清除缓存吗？')) {
    localStorage.clear()
    sessionStorage.clear()
    showToastMsg('缓存已清除')
  }
}

function showNotificationSettings() {
  showToastMsg('通知设置功能开发中')
}

function goToFeedback() {
  showToastMsg('意见反馈功能开发中')
}

// 关于
function goToAbout() {
  showAboutModal.value = true
}

function closeAboutModal() {
  showAboutModal.value = false
}

// 退出登录
async function handleLogout() {
  if (confirm('确定要退出登录吗？')) {
    // 上报退出日志（等待上报完成）
    try {
      await logReporter.reportLogout()
      console.log('[Profile] 退出日志上报完成')
    } catch (e) {
      console.error('[Profile] 退出日志上报失败:', e)
    }
    userStore.logout()
    window.location.href = '/pages/index/index'
  }
}
</script>

<style lang="scss" scoped>
.profile-page {
  min-height: 100vh;
  background: #FAFAFA;
  padding: 20px;
  padding-bottom: 80px;
}

.profile-header {
  background: linear-gradient(135deg, #4A90E2 0%, #67B26F 100%);
  border-radius: 20px;
  padding: 30px 20px;
  margin-bottom: 24px;
}

.avatar-section {
  display: flex;
  align-items: center;
  gap: 16px;

  .avatar {
    width: 70px;
    height: 70px;
    border-radius: 50%;
    background: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;

    .avatar-img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }

    .avatar-placeholder {
      font-size: 28px;
      font-weight: 600;
      color: #4A90E2;
    }
  }

  .user-info {
    display: flex;
    flex-direction: column;

    .nickname {
      font-size: 20px;
      font-weight: 600;
      color: #FFFFFF;
      margin-bottom: 4px;
    }

    .phone {
      font-size: 14px;
      color: rgba(255, 255, 255, 0.8);
    }
  }
}

.menu-section {
  background: #FFFFFF;
  border-radius: 16px;
  padding: 8px 0;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  margin-bottom: 24px;

  .menu-item {
    display: flex;
    align-items: center;
    padding: 16px 20px;
    border-bottom: 1px solid #F5F5F5;
    transition: background 0.2s;

    &:last-child {
      border-bottom: none;
    }

    &:active {
      background: #F8F9FA;
    }

    .menu-icon {
      font-size: 20px;
      margin-right: 12px;
    }

    .menu-text {
      flex: 1;
      font-size: 16px;
      color: #333;
    }

    .menu-arrow {
      font-size: 20px;
      color: #CCC;
    }
  }
}

.action-section {
  margin-bottom: 24px;

  .logout-btn {
    width: 100%;
    height: 44px;
    background: #FFFFFF;
    border: 1px solid #E0E0E0;
    border-radius: 8px;
    font-size: 16px;
    color: #666;
    transition: all 0.2s;

    &:active {
      background: #F5F5F5;
    }
  }
}

.version-info {
  text-align: center;
  font-size: 12px;
  color: #999;
}

.toast {
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  padding: 12px 24px;
  border-radius: 8px;
  font-size: 14px;
  z-index: 9999;
  background: rgba(0, 0, 0, 0.7);
  color: #FFFFFF;

  &.success {
    background: #4CAF50;
  }

  &.error {
    background: #F44336;
  }

  &.warn {
    background: #FF9800;
  }
}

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

.modal-content {
  width: 100%;
  background: #FFFFFF;
  border-radius: 16px 16px 0 0;
  padding-bottom: env(safe-area-inset-bottom);
  max-height: 80vh;
  overflow-y: auto;

  &.template-modal {
    max-height: 70vh;
  }

  .modal-header {
    text-align: center;
    font-size: 18px;
    font-weight: 600;
    color: #333;
    padding: 20px;
    border-bottom: 1px solid #F0F0F0;
  }

  .modal-body {
    padding: 20px;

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

    .loading {
      display: flex;
      justify-content: center;
      padding: 40px;

      .loading-spinner {
        width: 40px;
        height: 40px;
        border: 3px solid #E8F4FD;
        border-top-color: #4A90E2;
        border-radius: 50%;
        animation: spin 0.8s linear infinite;
      }
    }

    .empty-state {
      text-align: center;
      color: #999;
      padding: 40px;
    }

    .template-list {
      .template-item {
        display: flex;
        align-items: center;
        padding: 16px;
        border-bottom: 1px solid #F5F5F5;

        &:last-child {
          border-bottom: none;
        }

        &:active {
          background: #F8F9FA;
        }

        .template-icon {
          font-size: 24px;
          margin-right: 12px;
        }

        .template-name {
          flex: 1;
          font-size: 16px;
          color: #333;
        }

        .template-arrow {
          font-size: 18px;
          color: #CCC;
        }
      }
    }

    .about-content {
      text-align: center;

      .about-icon {
        font-size: 60px;
        margin-bottom: 16px;
      }

      .about-title {
        display: block;
        font-size: 20px;
        font-weight: 600;
        color: #333;
        margin-bottom: 8px;
      }

      .about-version {
        display: block;
        font-size: 14px;
        color: #999;
        margin-bottom: 16px;
      }

      .about-desc {
        display: block;
        font-size: 14px;
        color: #666;
        line-height: 1.6;
        margin-bottom: 16px;
      }

      .about-features {
        display: block;
        font-size: 14px;
        color: #333;
        margin-bottom: 12px;
      }

      .features-list {
        text-align: left;
        padding-left: 20px;
        font-size: 14px;
        color: #666;
        line-height: 2;
      }
    }

    .settings-list {
      .settings-item {
        display: flex;
        align-items: center;
        padding: 16px;
        border-bottom: 1px solid #F5F5F5;

        &:last-child {
          border-bottom: none;
        }

        &:active {
          background: #F8F9FA;
        }

        .settings-icon {
          font-size: 18px;
          margin-right: 12px;
        }

        .settings-text {
          flex: 1;
          font-size: 16px;
          color: #333;
        }

        .settings-arrow {
          font-size: 18px;
          color: #CCC;
        }
      }
    }
  }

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

    .btn-confirm {
      background: #4A90E2;
      color: #FFFFFF;
    }
  }
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
