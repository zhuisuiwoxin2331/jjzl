import { createRouter, createWebHashHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

const routes = [
  {
    path: '/',
    redirect: '/pages/login/index'
  },
  {
    path: '/pages/login/index',
    name: 'Login',
    component: () => import('../pages/login/index.vue')
  },
  {
    path: '/pages/index/index',
    name: 'Index',
    component: () => import('../pages/index/index.vue')
  },
  {
    path: '/pages/checkin/index',
    name: 'Checkin',
    component: () => import('../pages/checkin/index.vue')
  },
  {
    path: '/pages/statistics/index',
    name: 'Statistics',
    component: () => import('../pages/statistics/index.vue')
  },
  {
    path: '/pages/todo/index',
    name: 'Todo',
    component: () => import('../pages/todo/index.vue')
  },
  {
    path: '/pages/diary/index',
    name: 'Diary',
    component: () => import('../pages/diary/index.vue')
  },
  {
    path: '/pages/diary/history',
    name: 'DiaryHistory',
    component: () => import('../pages/diary/history/index.vue')
  },
  {
    path: '/pages/profile/index',
    name: 'Profile',
    component: () => import('../pages/profile/index.vue')
  }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  userStore.checkLogin()
  
  const publicPaths = ['/pages/login/index']
  
  if (!userStore.isLoggedIn && !publicPaths.includes(to.path)) {
    console.log('[Router] 用户未登录，跳转到登录页')
    next('/pages/login/index')
  } else if (userStore.isLoggedIn && to.path === '/pages/login/index') {
    console.log('[Router] 用户已登录，跳转到首页')
    next('/pages/index/index')
  } else {
    next()
  }
})

export default router
