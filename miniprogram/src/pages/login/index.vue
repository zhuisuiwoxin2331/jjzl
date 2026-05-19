<template>
  <div class="login-page">
    <div class="header">
      <div class="logo">🌱</div>
      <div class="title">极简自律</div>
      <div class="subtitle">让坚持成为习惯</div>
    </div>

    <div class="form-section">
      <div class="form-item">
        <text class="label">手机号</text>
        <input 
          v-model="form.phone" 
          class="input" 
          placeholder="请输入手机号" 
          maxlength="11" 
          type="tel"
        />
      </div>
      <div class="form-item">
        <text class="label">密码</text>
        <input 
          v-model="form.password" 
          class="input" 
          placeholder="请输入密码" 
          :type="showPassword ? 'text' : 'password'"
        />
        <span class="password-toggle" @click="showPassword = !showPassword">
          {{ showPassword ? '👁️' : '👁️‍🗨️' }}
        </span>
      </div>
    </div>

    <div class="action-section">
      <button class="btn btn-primary" @click="handleLogin" :disabled="loading">
        {{ loading ? '登录中...' : '登录' }}
      </button>
      <div class="register-link">
        <text class="link-text" @click="showRegister = true">还没有账号？立即注册</text>
      </div>
    </div>

    <div class="demo-account">
      <text class="demo-text">演示账号：13800138000 / admin123</text>
    </div>

    <div v-if="showToast" class="toast" :class="toastClass">{{ toastMessage }}</div>

    <div v-if="showRegister" class="modal-mask" @click="showRegister = false">
      <div class="modal-content" @click.stop>
        <div class="modal-header">注册账号</div>
        <div class="modal-body">
          <div class="form-item">
            <text class="label">手机号</text>
            <input v-model="registerForm.phone" class="input" placeholder="请输入手机号" maxlength="11" type="tel" />
          </div>
          <div class="form-item">
            <text class="label">密码</text>
            <input v-model="registerForm.password" class="input" placeholder="请输入密码（至少6位）" :type="showRegisterPassword ? 'text' : 'password'" />
            <span class="password-toggle" @click="showRegisterPassword = !showRegisterPassword">
              {{ showRegisterPassword ? '👁️' : '👁️‍🗨️' }}
            </span>
          </div>
          <div class="form-item">
            <text class="label">昵称</text>
            <input v-model="registerForm.nickname" class="input" placeholder="请输入昵称" maxlength="20" />
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-cancel" @click="showRegister = false">取消</button>
          <button class="btn btn-confirm" @click="handleRegister" :disabled="registerLoading">
            {{ registerLoading ? '注册中...' : '注册' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../../stores/user'
import { logReporter } from '../../utils/logReporter'

const router = useRouter()
const userStore = useUserStore()

const form = ref({
  phone: '',
  password: ''
})

const registerForm = ref({
  phone: '',
  password: '',
  nickname: ''
})

const showPassword = ref(false)
const showRegisterPassword = ref(false)
const showRegister = ref(false)
const loading = ref(false)
const registerLoading = ref(false)
const showToast = ref(false)
const toastMessage = ref('')
const toastClass = ref('')

function showToastMsg(msg, type = 'info') {
  toastMessage.value = msg
  toastClass.value = type
  showToast.value = true
  setTimeout(() => {
    showToast.value = false
  }, 2000)
}

async function handleLogin() {
  console.log('[Login] 开始登录...')
  if (!form.value.phone.trim()) {
    showToastMsg('请输入手机号', 'warn')
    return
  }
  if (!form.value.password.trim()) {
    showToastMsg('请输入密码', 'warn')
    return
  }

  loading.value = true
  try {
    console.log('[Login] 调用登录API...')
    const result = await userStore.login(form.value.phone, form.value.password)
    console.log('[Login] 登录成功')
    
    // 上报登录日志（异步，不阻塞主流程）
    if (result && result.user) {
      logReporter.setUser(result.user)
      logReporter.reportLogin({ phone: form.value.phone }).then(() => {
        console.log('[Login] 登录日志上报完成')
      }).catch(e => {
        console.error('[Login] 登录日志上报失败:', e)
      })
    }
    
    showToastMsg('登录成功', 'success')
    setTimeout(() => {
      router.push('/pages/index/index')
    }, 500)
  } catch (error) {
    console.error('[Login] 登录失败:', error)
    showToastMsg(error.message || '登录失败', 'error')
  } finally {
    loading.value = false
  }
}

async function handleRegister() {
  console.log('[Login] 开始注册...')
  if (!registerForm.value.phone.trim()) {
    showToastMsg('请输入手机号', 'warn')
    return
  }
  if (!registerForm.value.password.trim()) {
    showToastMsg('请输入密码', 'warn')
    return
  }
  if (registerForm.value.password.length < 6) {
    showToastMsg('密码至少6位', 'warn')
    return
  }
  if (!registerForm.value.nickname.trim()) {
    showToastMsg('请输入昵称', 'warn')
    return
  }

  registerLoading.value = true
  try {
    console.log('[Login] 调用注册API...')
    const result = await userStore.register(
      registerForm.value.phone,
      registerForm.value.password,
      registerForm.value.nickname
    )
    console.log('[Login] 注册成功')
    
    // 上报注册日志（等待上报完成）
    if (result && result.user) {
      logReporter.setUser(result.user)
      await logReporter.reportRegister({ phone: registerForm.value.phone, nickname: registerForm.value.nickname })
      console.log('[Login] 注册日志上报完成')
    }
    
    showRegister.value = false
    showToastMsg('注册成功', 'success')
    setTimeout(() => {
      router.push('/pages/index/index')
    }, 500)
  } catch (error) {
    console.error('[Login] 注册失败:', error)
    showToastMsg(error.message || '注册失败', 'error')
  } finally {
    registerLoading.value = false
  }
}
</script>

<style lang="scss" scoped>
.login-page {
  min-height: 100vh;
  background: linear-gradient(180deg, #E8F4FD 0%, #FAFAFA 100%);
  padding: 40px 20px;
}

.header {
  text-align: center;
  margin-bottom: 60px;
  padding-top: 40px;

  .logo {
    font-size: 80px;
    margin-bottom: 16px;
  }

  .title {
    font-size: 28px;
    font-weight: 600;
    color: #333;
    margin-bottom: 8px;
  }

  .subtitle {
    font-size: 14px;
    color: #666;
  }
}

.form-section {
  margin-bottom: 32px;
}

.form-item {
  position: relative;
  margin-bottom: 20px;

  .label {
    display: block;
    font-size: 14px;
    color: #666;
    margin-bottom: 8px;
  }

  .input {
    width: 100%;
    height: 48px;
    padding: 0 16px;
    padding-right: 50px;
    border: 1px solid #E0E0E0;
    border-radius: 12px;
    font-size: 16px;
    box-sizing: border-box;
    background: #FFFFFF;
    transition: border-color 0.2s;

    &:focus {
      outline: none;
      border-color: #4A90E2;
    }
  }

  .password-toggle {
    position: absolute;
    right: 16px;
    bottom: 12px;
    font-size: 20px;
    cursor: pointer;
  }
}

.action-section {
  .btn-primary {
    width: 100%;
    height: 48px;
    background: linear-gradient(135deg, #4A90E2 0%, #67B26F 100%);
    border: none;
    border-radius: 12px;
    font-size: 16px;
    font-weight: 600;
    color: #FFFFFF;
    cursor: pointer;
    transition: opacity 0.2s;

    &:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }
  }

  .register-link {
    text-align: center;
    margin-top: 20px;

    .link-text {
      font-size: 14px;
      color: #4A90E2;
      cursor: pointer;
    }
  }
}

.demo-account {
  text-align: center;
  margin-top: 40px;

  .demo-text {
    font-size: 12px;
    color: #999;
  }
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
</style>
