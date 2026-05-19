<template>
  <el-container class="layout-container">
    <el-aside :width="isCollapsed ? '64px' : '220px'" class="sidebar" :class="{ collapsed: isCollapsed }">
      <div class="logo" @click="toggleSidebar">
        <span class="logo-icon">🌿</span>
        <span v-if="!isCollapsed" class="logo-text">极简自律</span>
      </div>
      <el-menu
        :default-active="currentRoute"
        router
        class="sidebar-menu"
        background-color="#FFFFFF"
        text-color="#6D4C41"
        active-text-color="#4FC3F7"
        :collapse="isCollapsed"
      >
        <el-menu-item index="/dashboard" title="数据看板">
          <el-icon><DataAnalysis /></el-icon>
          <span v-if="!isCollapsed">数据看板</span>
        </el-menu-item>
        <el-menu-item index="/users" title="用户管理">
          <el-icon><User /></el-icon>
          <span v-if="!isCollapsed">用户管理</span>
        </el-menu-item>
        <el-menu-item index="/habits" title="习惯模板">
          <el-icon><Collection /></el-icon>
          <span v-if="!isCollapsed">习惯模板</span>
        </el-menu-item>
        <el-menu-item index="/logs" title="操作日志">
          <el-icon><Document /></el-icon>
          <span v-if="!isCollapsed">操作日志</span>
        </el-menu-item>
        <el-menu-item index="/activity" title="行为追踪">
          <el-icon><TrendCharts /></el-icon>
          <span v-if="!isCollapsed">行为追踪</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="header">
        <div class="header-left">
          <button class="sidebar-toggle" @click="toggleSidebar">
            <el-icon><Menu /></el-icon>
          </button>
          <span class="page-title">{{ pageTitle }}</span>
        </div>
        <div class="header-right">
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              <el-avatar :size="32" class="user-avatar">{{ userStore.userInfo?.nickname?.[0] || '管' }}</el-avatar>
              <span v-if="!isMobile" class="username">{{ userStore.userInfo?.nickname || '管理员' }}</span>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { Menu, DataAnalysis, User, Collection, Document, TrendCharts } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const isCollapsed = ref(false)
const isMobile = ref(false)

const currentRoute = computed(() => route.path)
const pageTitle = computed(() => (route.meta.title as string) || '数据看板')

function handleCommand(command: string) {
  if (command === 'logout') {
    userStore.logout()
    router.push('/login')
  }
}

function toggleSidebar() {
  isCollapsed.value = !isCollapsed.value
}

function checkMobile() {
  isMobile.value = window.innerWidth < 768
  if (isMobile.value) {
    isCollapsed.value = true
  }
}

onMounted(() => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
})

onUnmounted(() => {
  window.removeEventListener('resize', checkMobile)
})
</script>

<style lang="scss" scoped>
.layout-container {
  height: 100vh;
  background-color: var(--bg-primary);
}

.sidebar {
  background-color: var(--bg-card);
  border-radius: 0 var(--radius-xl) var(--radius-xl) 0;
  box-shadow: var(--shadow-light);
  overflow: hidden;
  transition: all var(--transition-normal);
  position: relative;

  &.collapsed {
    .logo {
      .logo-text {
        opacity: 0;
        width: 0;
      }
    }
  }

  .logo {
    height: 64px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, var(--bg-secondary) 0%, #B2EBF2 100%);
    cursor: pointer;
    transition: all var(--transition-normal);

    .logo-icon {
      font-size: 28px;
      margin-right: 10px;
      transition: transform var(--transition-normal);
    }

    &:hover .logo-icon {
      transform: scale(1.1);
    }

    .logo-text {
      font-size: 18px;
      font-weight: 600;
      color: var(--text-primary);
      white-space: nowrap;
      overflow: hidden;
      transition: all var(--transition-normal);
    }
  }

  .sidebar-menu {
    border-right: none;
    padding: 12px;

    :deep(.el-menu-item) {
      margin-bottom: 6px;
      color: var(--text-secondary);
      border-radius: var(--radius-md);
      transition: all var(--transition-fast);

      &:hover {
        background-color: var(--bg-secondary) !important;
        color: var(--text-primary);
      }

      &.is-active {
        background-color: rgba(129, 212, 250, 0.3) !important;
        color: var(--accent-dark);
      }
    }
  }
}

.header {
  background-color: var(--bg-card);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  box-shadow: var(--shadow-light);
  border-radius: 0 0 var(--radius-lg) var(--radius-lg);
  position: relative;
  z-index: 10;

  .header-left {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .sidebar-toggle {
    width: 36px;
    height: 36px;
    display: flex;
    align-items: center;
    justify-content: center;
    border: none;
    background-color: var(--bg-secondary);
    border-radius: var(--radius-md);
    cursor: pointer;
    transition: all var(--transition-fast);
    color: var(--text-secondary);

    &:hover {
      background-color: var(--accent-color);
      color: var(--text-primary);
      transform: scale(1.05);
    }
  }

  .page-title {
    font-size: 18px;
    font-weight: 600;
    color: var(--text-primary);
    letter-spacing: 0.5px;
  }

  .user-info {
    display: flex;
    align-items: center;
    gap: 10px;
    cursor: pointer;
    padding: 6px 10px;
    border-radius: var(--radius-lg);
    transition: all var(--transition-fast);

    &:hover {
      background-color: var(--bg-secondary);
    }

    .user-avatar {
      background: linear-gradient(135deg, var(--accent-color) 0%, var(--accent-dark) 100%);
      color: white;
      font-weight: 600;
    }

    .username {
      font-size: 14px;
      color: var(--text-secondary);
      font-weight: 500;
    }
  }
}

.main-content {
  background-color: var(--bg-primary);
  padding: 24px;
  overflow-y: auto;

  @media (max-width: 768px) {
    padding: 16px;
  }
}
</style>
