<template>
  <div class="tab-bar">
    <div
      v-for="item in tabList"
      :key="item.path"
      class="tab-item"
      :class="{ active: isActive(item.path) }"
      @click="switchTab(item.path)"
    >
      <span class="tab-icon">{{ item.icon }}</span>
      <span class="tab-text">{{ item.text }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'

const props = defineProps({
  currentPath: {
    type: String,
    default: '/pages/index/index'
  }
})

const router = useRouter()
const route = useRoute()

const tabList = [
  { path: '/pages/index/index', text: '首页', icon: '🏠' },
  { path: '/pages/checkin/index', text: '打卡', icon: '✅' },
  { path: '/pages/todo/index', text: '代办', icon: '📋' },
  { path: '/pages/diary/index', text: '日记', icon: '📔' },
  { path: '/pages/statistics/index', text: '统计', icon: '📊' },
  { path: '/pages/profile/index', text: '我的', icon: '👤' }
]

function isActive(path) {
  return route.path === path
}

function switchTab(path) {
  router.push(path)
}
</script>

<style lang="scss" scoped>
.tab-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 56px;
  background: #FFFFFF;
  display: flex;
  align-items: center;
  justify-content: space-around;
  box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.05);
  z-index: 999;
  padding-bottom: env(safe-area-inset-bottom);
}

.tab-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  flex: 1;
  height: 100%;
  transition: all 0.2s;

  .tab-icon {
    font-size: 22px;
    margin-bottom: 4px;
    transition: transform 0.2s;
  }

  .tab-text {
    font-size: 12px;
    color: #999;
    transition: color 0.2s;
  }

  &.active {
    .tab-icon {
      transform: scale(1.1);
    }

    .tab-text {
      color: #4A90E2;
      font-weight: 600;
    }
  }
}
</style>
