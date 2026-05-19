<template>
  <div class="login-page">
    <div class="login-bg-decoration">
      <div class="decoration-circle circle-1"></div>
      <div class="decoration-circle circle-2"></div>
      <div class="decoration-circle circle-3"></div>
      <div class="decoration-circle circle-4"></div>
    </div>
    
    <div class="login-card">
      <div class="login-header">
        <span class="logo-icon">🌿</span>
        <h1 class="title">极简自律</h1>
        <p class="subtitle">管理后台</p>
      </div>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        class="login-form"
        @submit.prevent="handleLogin"
      >
        <el-form-item prop="phone">
          <el-input
            v-model="form.phone"
            placeholder="请输入手机号"
            size="large"
            prefix-icon="User"
            class="input-field"
          />
        </el-form-item>

        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码"
            size="large"
            prefix-icon="Lock"
            show-password
            class="input-field"
          />
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            size="large"
            :loading="loading"
            class="login-btn"
            native-type="submit"
          >
            登录
          </el-button>
        </el-form-item>
      </el-form>

      <div class="login-footer">
        <p>默认管理员账号: 13800138000 / admin123</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import type { FormInstance, FormRules } from 'element-plus'
import { useUserStore } from '../../stores/user'
import { logReporter } from '../../utils/logReporter'

const router = useRouter()
const userStore = useUserStore()

const formRef = ref<FormInstance>()
const loading = ref(false)

const form = reactive({
  phone: '13800138000',
  password: 'admin123'
})

const rules: FormRules = {
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' }
  ]
}

async function handleLogin() {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        const result = await userStore.login(form.phone, form.password)
        if (result.user) {
          logReporter.setUser(result.user)
          logReporter.reportLogin({ phone: form.phone })
        }
        ElMessage.success('登录成功')
        router.push('/dashboard')
      } catch (error: any) {
        logReporter.reportError(`登录失败: ${error.message || '未知错误'}`)
        ElMessage.error(error.message || '登录失败')
      } finally {
        loading.value = false
      }
    }
  })
}
</script>

<style lang="scss" scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--bg-primary) 0%, var(--bg-secondary) 50%, #E8F5E9 100%);
  position: relative;
  overflow: hidden;
}

.login-bg-decoration {
  position: absolute;
  width: 100%;
  height: 100%;
  pointer-events: none;

  .decoration-circle {
    position: absolute;
    border-radius: 50%;
    opacity: 0.3;
    transition: all var(--transition-slow);
  }

  .circle-1 {
    width: 300px;
    height: 300px;
    background: linear-gradient(135deg, var(--accent-color), transparent);
    top: -100px;
    right: -100px;
    animation: float 8s ease-in-out infinite;
  }

  .circle-2 {
    width: 200px;
    height: 200px;
    background: linear-gradient(135deg, #B2EBF2, transparent);
    bottom: -50px;
    left: -50px;
    animation: float 6s ease-in-out infinite reverse;
  }

  .circle-3 {
    width: 150px;
    height: 150px;
    background: linear-gradient(135deg, #DCEDC8, transparent);
    top: 50%;
    left: 10%;
    animation: float 7s ease-in-out infinite;
  }

  .circle-4 {
    width: 100px;
    height: 100px;
    background: linear-gradient(135deg, #FFF3E0, transparent);
    bottom: 20%;
    right: 20%;
    animation: float 5s ease-in-out infinite reverse;
  }
}

@keyframes float {
  0%, 100% {
    transform: translateY(0) rotate(0deg);
  }
  50% {
    transform: translateY(-20px) rotate(5deg);
  }
}

.login-card {
  width: 420px;
  padding: 48px;
  background: var(--bg-card);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-medium);
  position: relative;
  z-index: 10;
  transition: all var(--transition-normal);

  &:hover {
    box-shadow: var(--shadow-hover);
    transform: translateY(-2px);
  }

  @media (max-width: 480px) {
    width: 90%;
    padding: 32px 24px;
  }
}

.login-header {
  text-align: center;
  margin-bottom: 40px;

  .logo-icon {
    font-size: 56px;
    display: block;
    transition: transform var(--transition-normal);
  }

  &:hover .logo-icon {
    transform: scale(1.1) rotate(-5deg);
  }

  .title {
    font-size: 32px;
    font-weight: 700;
    color: var(--text-primary);
    margin: 20px 0 8px;
    letter-spacing: 2px;
  }

  .subtitle {
    font-size: 14px;
    color: var(--text-muted);
    letter-spacing: 1px;
  }
}

.login-form {
  .input-field {
    margin-bottom: 8px;
  }

  :deep(.el-input__wrapper) {
    background-color: var(--bg-primary);
    border: 1px solid transparent;
    transition: all var(--transition-fast);

    &:hover {
      border-color: var(--accent-color);
    }

    &.is-focus {
      border-color: var(--accent-dark);
      background-color: var(--bg-card);
    }
  }

  :deep(.el-input__icon) {
    color: var(--text-muted);
  }

  .login-btn {
    width: 100%;
    height: 48px;
    background: linear-gradient(135deg, var(--accent-color) 0%, var(--accent-dark) 100%);
    border: none;
    border-radius: var(--radius-lg);
    font-size: 16px;
    font-weight: 600;
    letter-spacing: 2px;
    transition: all var(--transition-fast);

    &:hover:not(:disabled) {
      transform: translateY(-2px);
      box-shadow: 0 6px 20px rgba(129, 212, 250, 0.4);
    }

    &:active:not(:disabled) {
      transform: translateY(0);
    }
  }
}

.login-footer {
  margin-top: 28px;
  text-align: center;

  p {
    font-size: 13px;
    color: var(--text-muted);
    background-color: var(--bg-secondary);
    padding: 10px 16px;
    border-radius: var(--radius-md);
    display: inline-block;
  }
}
</style>
