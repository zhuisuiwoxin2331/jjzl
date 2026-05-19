import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import App from './App.vue'
import router from './router'
import { logReporter } from './utils/logReporter'

const app = createApp(App)
const pinia = createPinia()

for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

app.use(pinia)
app.use(router)
app.use(ElementPlus)

// 尝试从localStorage获取用户信息并设置给日志上报器
const userInfoStr = localStorage.getItem('user_info')
if (userInfoStr) {
  try {
    const userInfo = JSON.parse(userInfoStr)
    logReporter.setUser(userInfo)
  } catch (e) {
    console.error('解析用户信息失败:', e)
  }
}

app.mount('#app')

// 全局错误捕获
app.config.errorHandler = (err: unknown, vm, info) => {
  const errorMessage = err instanceof Error ? err.message : String(err)
  logReporter.reportError(`${errorMessage} - ${info}`)
}
