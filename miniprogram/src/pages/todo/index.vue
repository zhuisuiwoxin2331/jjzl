<template>
  <!-- 待办清单页面主容器 -->
  <div class="todo-page">
    <!-- 页面头部区域 -->
    <div class="header">
      <div class="title">待办清单</div>
      <!-- 筛选标签 -->
      <div class="filter-tabs">
        <span
          v-for="tab in tabs"
          :key="tab.value"
          class="tab"
          :class="{ active: currentTab === tab.value }"
          @click="currentTab = tab.value"
        >{{ tab.label }}</span>
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading">
      <div class="loading-spinner"></div>
    </div>

    <!-- 空状态 -->
    <div v-else-if="filteredTodos.length === 0" class="empty-state">
      <text class="empty-icon">📝</text>
      <text class="empty-text">{{ currentTab === 'all' ? '还没有待办事项' : '没有符合条件的待办' }}</text>
    </div>

    <!-- 待办列表 -->
    <div v-else class="todo-list">
      <div
        v-for="todo in filteredTodos"
        :key="todo.id"
        class="todo-item"
        :class="{ completed: todo.is_completed, high: todo.priority === 'high' }"
      >
        <!-- 复选框 -->
        <div class="todo-checkbox" @click="toggleTodo(todo)">
          <text class="checkbox-icon">{{ todo.is_completed ? '✓' : '' }}</text>
        </div>
        <!-- 待办内容 -->
        <div class="todo-content" @click="editTodo(todo)">
          <text class="todo-title">{{ todo.title }}</text>
          <div class="todo-meta" v-if="todo.category || todo.priority !== 'medium'">
            <span v-if="todo.category" class="todo-category">{{ todo.category }}</span>
            <span v-if="todo.priority === 'high'" class="priority-tag high">高</span>
            <span v-if="todo.priority === 'low'" class="priority-tag low">低</span>
          </div>
        </div>
        <!-- 删除按钮 -->
        <div class="todo-delete" @click="deleteTodo(todo)">
          <text>×</text>
        </div>
      </div>
    </div>

    <!-- 添加待办按钮 -->
    <div class="add-btn" @click="showAddModal = true">
      <text class="add-icon">+</text>
    </div>

    <!-- 添加/编辑弹窗 -->
    <div v-if="showAddModal" class="modal-mask" @click="closeModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">{{ editingTodo ? '编辑待办' : '新增待办' }}</div>
        <div class="modal-body">
          <div class="form-item">
            <text class="label">待办内容</text>
            <input v-model="todoForm.title" class="input" placeholder="请输入待办内容" />
          </div>
          <div class="form-item">
            <text class="label">优先级</text>
            <div class="priority-selector">
              <span
                v-for="p in priorities"
                :key="p.value"
                class="priority-option"
                :class="{ selected: todoForm.priority === p.value, [p.value]: true }"
                @click="todoForm.priority = p.value"
              >{{ p.label }}</span>
            </div>
          </div>
          <div class="form-item">
            <text class="label">分类</text>
            <input v-model="todoForm.category" class="input" placeholder="可选，如工作、学习" />
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-cancel" @click="closeModal">取消</button>
          <button class="btn btn-confirm" @click="saveTodo">确认</button>
        </div>
      </div>
    </div>

    <!-- Toast提示 -->
    <div v-if="showToast" class="toast" :class="toastClass">{{ toastMessage }}</div>

    <!-- 底部导航栏 -->
    <TabBar />
  </div>
</template>

<script setup>
/**
 * 待办清单页面 - 管理用户的待办事项
 * 功能包括：
 * 1. 展示待办列表（支持筛选：全部、进行中、已完成）
 * 2. 添加新待办（设置标题、优先级、分类）
 * 3. 编辑待办
 * 4. 删除待办
 * 5. 完成/取消完成待办
 */
import { ref, computed, onMounted } from 'vue'
import { request } from '../../stores/user'
import TabBar from '../../components/TabBar.vue'

// ==================== 响应式状态 ====================

/** 数据加载状态 */
const loading = ref(true)
/** 待办列表 */
const todos = ref([])
/** 当前选中的筛选标签 */
const currentTab = ref('all')
/** 是否显示添加/编辑弹窗 */
const showAddModal = ref(false)
/** 当前编辑的待办 */
const editingTodo = ref(null)
/** Toast显示状态 */
const showToast = ref(false)
/** Toast消息内容 */
const toastMessage = ref('')
/** Toast样式类 */
const toastClass = ref('')
/** 待办表单数据 */
const todoForm = ref({
  title: '',
  priority: 'medium',
  category: ''
})

// ==================== 配置常量 ====================

/** 筛选标签配置 */
const tabs = [
  { label: '全部', value: 'all' },
  { label: '进行中', value: 'active' },
  { label: '已完成', value: 'completed' }
]

/** 优先级配置 */
const priorities = [
  { label: '高', value: 'high' },
  { label: '中', value: 'medium' },
  { label: '低', value: 'low' }
]

// ==================== 计算属性 ====================

/** 根据筛选标签过滤待办列表 */
const filteredTodos = computed(() => {
  console.log('[Todo] 筛选待办，当前标签:', currentTab.value)
  
  if (currentTab.value === 'active') {
    return todos.value.filter(t => !t.is_completed)
  }
  if (currentTab.value === 'completed') {
    return todos.value.filter(t => t.is_completed)
  }
  return todos.value
})

// ==================== 生命周期 ====================

/**
 * 页面挂载时加载待办数据
 */
onMounted(async () => {
  console.log('[Todo] 页面挂载，开始加载待办数据...')
  await loadTodos()
})

// ==================== 核心方法 ====================

/**
 * 显示Toast提示
 * @param {string} msg - 提示消息内容
 * @param {string} type - 提示类型（success/error/warn/info）
 */
function showToastMsg(msg, type = 'info') {
  console.log('[Todo] 显示Toast:', type, '-', msg)
  toastMessage.value = msg
  toastClass.value = type
  showToast.value = true
  setTimeout(() => {
    showToast.value = false
    console.log('[Todo] Toast隐藏')
  }, 2000)
}

/**
 * 加载待办列表
 */
async function loadTodos() {
  console.log('[Todo] 开始加载待办列表...')
  loading.value = true
  
  try {
    console.log('[Todo] 请求API: /todos?include_completed=true')
    todos.value = await request('/todos?include_completed=true')
    console.log('[Todo] 待办加载成功，共', todos.value.length, '条')
  } catch (error) {
    console.error('[Todo] 加载待办失败:', error)
    showToastMsg('加载失败', 'error')
  } finally {
    loading.value = false
    console.log('[Todo] 加载完成')
  }
}

/**
 * 切换待办完成状态
 * @param {object} todo - 待办对象
 */
async function toggleTodo(todo) {
  console.log('[Todo] 切换待办状态:', todo.title, '->', !todo.is_completed)
  
  try {
    await request(`/todos/${todo.id}/complete`, {
      method: 'POST'
    })
    await loadTodos()
    showToastMsg(todo.is_completed ? '已取消完成' : '完成成功')
  } catch (error) {
    console.error('[Todo] 切换状态失败:', error)
    showToastMsg('操作失败', 'error')
  }
}

/**
 * 编辑待办
 * @param {object} todo - 待办对象
 */
function editTodo(todo) {
  console.log('[Todo] 编辑待办:', todo.title)
  editingTodo.value = todo
  todoForm.value = {
    title: todo.title,
    priority: todo.priority,
    category: todo.category || ''
  }
  showAddModal.value = true
}

/**
 * 删除待办
 * @param {object} todo - 待办对象
 */
async function deleteTodo(todo) {
  console.log('[Todo] 删除待办:', todo.title)
  
  if (confirm(`确定要删除"${todo.title}"吗？`)) {
    try {
      await request(`/todos/${todo.id}`, { method: 'DELETE' })
      await loadTodos()
      showToastMsg('删除成功', 'success')
    } catch (error) {
      console.error('[Todo] 删除失败:', error)
      showToastMsg('删除失败', 'error')
    }
  }
}

/**
 * 关闭弹窗
 */
function closeModal() {
  console.log('[Todo] 关闭弹窗')
  showAddModal.value = false
  editingTodo.value = null
  todoForm.value = { title: '', priority: 'medium', category: '' }
}

/**
 * 保存待办（新增或编辑）
 */
async function saveTodo() {
  if (!todoForm.value.title.trim()) {
    console.log('[Todo] 保存失败：待办内容为空')
    showToastMsg('请输入待办内容', 'warn')
    return
  }
  
  console.log('[Todo] 保存待办:', editingTodo.value ? '编辑' : '新增', todoForm.value)
  
  try {
    if (editingTodo.value) {
      // 编辑已有待办
      await request(`/todos/${editingTodo.value.id}`, {
        method: 'PUT',
        body: todoForm.value
      })
      showToastMsg('修改成功', 'success')
    } else {
      // 新增待办
      await request('/todos', {
        method: 'POST',
        body: todoForm.value
      })
      showToastMsg('添加成功', 'success')
    }
    closeModal()
    await loadTodos()
  } catch (error) {
    console.error('[Todo] 保存失败:', error)
    showToastMsg('保存失败', 'error')
  }
}
</script>

<style lang="scss" scoped>
/* 页面主容器 */
.todo-page {
  min-height: 100vh;
  background: #FAFAFA;
  padding: 20px;
}

/* 页面头部 */
.header {
  margin-bottom: 20px;

  .title {
    font-size: 24px;
    font-weight: 600;
    color: #333;
    margin-bottom: 16px;
  }

  .filter-tabs {
    display: flex;
    gap: 16px;

    .tab {
      font-size: 14px;
      color: #999;
      padding-bottom: 4px;
      border-bottom: 2px solid transparent;

      &.active {
        color: #4A90E2;
        border-bottom-color: #4A90E2;
      }
    }
  }
}

/* 加载状态 */
.loading {
  display: flex;
  justify-content: center;
  padding: 60px 0;

  .loading-spinner {
    width: 40px;
    height: 40px;
    border: 3px solid #E8F4FD;
    border-top-color: #4A90E2;
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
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

/* 待办列表 */
.todo-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

/* 待办项 */
.todo-item {
  display: flex;
  align-items: center;
  background: #FFFFFF;
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  gap: 12px;

  &.completed {
    opacity: 0.6;

    .todo-title {
      text-decoration: line-through;
      color: #999;
    }
  }

  &.high {
    border-left: 3px solid #F44336;
  }

  .todo-checkbox {
    width: 24px;
    height: 24px;
    border: 2px solid #E0E0E0;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;

    .checkbox-icon {
      color: #4A90E2;
      font-size: 14px;
      font-weight: bold;
    }
  }

  .todo-content {
    flex: 1;
    min-width: 0;

    .todo-title {
      font-size: 15px;
      color: #333;
      display: block;
      margin-bottom: 4px;
    }

    .todo-meta {
      display: flex;
      gap: 8px;

      .todo-category {
        font-size: 12px;
        color: #999;
        background: #F5F5F5;
        padding: 2px 8px;
        border-radius: 4px;
      }

      .priority-tag {
        font-size: 10px;
        padding: 2px 6px;
        border-radius: 4px;

        &.high {
          background: #FFEBEE;
          color: #F44336;
        }

        &.low {
          background: #E8F5E9;
          color: #4CAF50;
        }
      }
    }
  }

  .todo-delete {
    width: 24px;
    height: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #CCC;
    font-size: 20px;
  }
}

/* 添加按钮 */
.add-btn {
  position: fixed;
  right: 20px;
  bottom: 80px;
  width: 56px;
  height: 56px;
  background: #4A90E2;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(74, 144, 226, 0.4);

  .add-icon {
    font-size: 32px;
    color: #FFFFFF;
    font-weight: 300;
  }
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

/* 优先级选择器 */
.priority-selector {
  display: flex;
  gap: 12px;

  .priority-option {
    flex: 1;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 8px;
    font-size: 14px;
    background: #F5F5F5;
    color: #666;

    &.selected {
      &.high {
        background: #FFEBEE;
        color: #F44336;
      }

      &.medium {
        background: #FFF8E1;
        color: #FF9800;
      }

      &.low {
        background: #E8F5E9;
        color: #4CAF50;
      }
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

  .btn-confirm {
    background: #4A90E2;
    color: #FFFFFF;
  }
}

/* Toast样式 */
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
</style>
