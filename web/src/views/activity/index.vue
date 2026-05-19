<template>
  <div class="activity-container">
    <!-- 顶部筛选栏 -->
    <div class="filter-bar">
      <div class="filter-left">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索用户手机号或昵称"
          class="search-input"
          @keyup.enter="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        
        <el-input
          v-model="filterUserId"
          type="number"
          placeholder="用户ID"
          class="user-id-input"
        />
        
        <el-date-picker
          v-model="filterDate"
          type="date"
          placeholder="选择日期"
          value-format="YYYY-MM-DD"
          class="date-picker"
        />
      </div>
      
      <div class="filter-right">
        <el-button type="primary" @click="handleSearch" class="search-btn">
          <el-icon><Search /></el-icon>
          查询
        </el-button>
        <el-button @click="handleReset" class="reset-btn">
          <el-icon><Refresh /></el-icon>
          重置
        </el-button>
        <el-button @click="handleExport" class="export-btn">
          <el-icon><Download /></el-icon>
          导出数据
        </el-button>
      </div>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon blue">
            <el-icon><User /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ totalUsers }}</span>
            <span class="stat-label">用户总数</span>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon green">
            <el-icon><UserFilled /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ onlineCount }}</span>
            <span class="stat-label">今日在线</span>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon orange">
            <el-icon><Checked /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ totalCheckins }}</span>
            <span class="stat-label">今日打卡</span>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon purple">
            <el-icon><Document /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ totalDiaries }}</span>
            <span class="stat-label">今日日记</span>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 用户行为列表 -->
    <div class="activity-list">
      <div class="list-header">
        <span class="list-title">用户行为记录</span>
        <span class="list-count">共 {{ activities.length }} 条记录</span>
      </div>
      
      <el-table
        :data="activities"
        :loading="loading"
        border
        class="activity-table"
        @row-click="handleRowClick"
      >
        <el-table-column prop="user_id" label="用户ID" width="80" />
        <el-table-column prop="user_phone" label="手机号" width="120" />
        <el-table-column prop="user_nickname" label="昵称" width="100" />
        <el-table-column label="登录状态" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.login_detail.login_status === 'online' ? 'success' : 'info'">
              {{ scope.row.login_detail.login_status === 'online' ? '在线' : '离线' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="登录时间" width="160">
          <template #default="scope">
            {{ formatDateTime(scope.row.login_detail.login_time) }}
          </template>
        </el-table-column>
        <el-table-column label="打卡次数" width="80">
          <template #default="scope">
            <span class="badge badge-checkin">{{ scope.row.checkins?.length || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column label="待办完成" width="100">
          <template #default="scope">
            <span class="badge badge-todo">{{ scope.row.completed_todos?.length || 0 }}/{{ scope.row.incomplete_todos?.length || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column label="日记数量" width="80">
          <template #default="scope">
            <span class="badge badge-diary">{{ scope.row.diaries?.length || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="scope">
            <el-button size="small" @click="viewDetail(scope.row)">查看详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          :current-page="currentPage"
          :page-size="pageSize"
          :total="totalCount"
          @current-change="handlePageChange"
          layout="prev, pager, next, jumper"
        />
      </div>
    </div>

    <!-- 用户详情弹窗 -->
    <el-dialog
      v-model="detailVisible"
      title="用户行为详情"
      width="800px"
      :close-on-click-modal="false"
    >
      <div v-if="selectedUser" class="detail-content">
        <!-- 用户基本信息 -->
        <div class="detail-section">
          <h3 class="section-title">
            <el-icon><User /></el-icon>
            用户信息
          </h3>
          <div class="info-grid">
            <div class="info-item">
              <span class="info-label">用户ID</span>
              <span class="info-value">{{ selectedUser.user_id }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">手机号</span>
              <span class="info-value">{{ selectedUser.user_phone }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">昵称</span>
              <span class="info-value">{{ selectedUser.user_nickname || '-' }}</span>
            </div>
          </div>
        </div>

        <!-- 登录状态 -->
        <div class="detail-section">
          <h3 class="section-title">
            <el-icon><Monitor /></el-icon>
            登录状态
          </h3>
          <div class="login-info">
            <div class="login-status">
              <el-tag :type="selectedUser.login_detail.login_status === 'online' ? 'success' : 'info'" size="large">
                {{ selectedUser.login_detail.login_status === 'online' ? '在线' : '离线' }}
              </el-tag>
            </div>
            <div class="login-details">
              <div class="detail-row">
                <span class="detail-label">登录时间：</span>
                <span>{{ formatDateTime(selectedUser.login_detail.login_time) }}</span>
              </div>
              <div class="detail-row">
                <span class="detail-label">登录IP：</span>
                <span>{{ selectedUser.login_detail.ip_address || '-' }}</span>
              </div>
              <div class="detail-row">
                <span class="detail-label">设备类型：</span>
                <span>{{ selectedUser.login_detail.device_type || '-' }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 打卡记录 -->
        <div class="detail-section">
          <h3 class="section-title">
            <el-icon><Checked /></el-icon>
            打卡记录
            <span class="section-count">({{ selectedUser.checkins?.length || 0 }})</span>
          </h3>
          <el-table v-if="selectedUser.checkins?.length" :data="selectedUser.checkins" border size="small">
            <el-table-column prop="habit_icon" label="图标" width="60" />
            <el-table-column prop="habit_name" label="习惯名称" width="120" />
            <el-table-column prop="checkin_date" label="日期" width="100" />
            <el-table-column prop="checkin_time" label="打卡时间" width="140">
              <template #default="scope">{{ formatDateTime(scope.row.checkin_time) }}</template>
            </el-table-column>
            <el-table-column prop="checkin_type" label="类型" width="80">
              <template #default="scope">
                <el-tag>{{ scope.row.checkin_type === 'normal' ? '正常' : '补卡' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="checkin_result" label="结果" width="80">
              <template #default="scope">
                <el-tag :type="scope.row.checkin_result === 'success' ? 'success' : 'warning'">
                  {{ scope.row.checkin_result === 'success' ? '成功' : '重复' }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
          <div v-else class="empty-tip">暂无打卡记录</div>
        </div>

        <!-- 待办事项 -->
        <div class="detail-section">
          <h3 class="section-title">
            <el-icon><List /></el-icon>
            待办事项
          </h3>
          
          <!-- 已完成 -->
          <div class="todo-group">
            <h4 class="todo-title">已完成 ({{ selectedUser.completed_todos?.length || 0 }})</h4>
            <div v-if="selectedUser.completed_todos?.length" class="todo-list">
              <div v-for="todo in selectedUser.completed_todos" :key="todo.id" class="todo-item completed">
                <el-icon class="todo-icon"><Pointer /></el-icon>
                <div class="todo-content">
                  <span class="todo-title">{{ todo.title }}</span>
                  <span class="todo-meta">
                    <span :class="'priority-tag priority-' + todo.priority">{{ getPriorityText(todo.priority) }}</span>
                    <span class="complete-time">完成于 {{ formatDateTime(todo.completed_at) }}</span>
                  </span>
                </div>
              </div>
            </div>
            <div v-else class="empty-tip">暂无已完成待办</div>
          </div>

          <!-- 未完成 -->
          <div class="todo-group">
            <h4 class="todo-title">未完成 ({{ selectedUser.incomplete_todos?.length || 0 }})</h4>
            <div v-if="selectedUser.incomplete_todos?.length" class="todo-list">
              <div v-for="todo in selectedUser.incomplete_todos" :key="todo.id" class="todo-item">
                <el-icon class="todo-icon"><CirclePlus /></el-icon>
                <div class="todo-content">
                  <span class="todo-title">{{ todo.title }}</span>
                  <span class="todo-meta">
                    <span :class="'priority-tag priority-' + todo.priority">{{ getPriorityText(todo.priority) }}</span>
                    <span class="create-time">创建于 {{ formatDateTime(todo.created_at) }}</span>
                  </span>
                </div>
              </div>
            </div>
            <div v-else class="empty-tip">暂无未完成待办</div>
          </div>
        </div>

        <!-- 日记记录 -->
        <div class="detail-section">
          <h3 class="section-title">
            <el-icon><Document /></el-icon>
            日记记录
            <span class="section-count">({{ selectedUser.diaries?.length || 0 }})</span>
          </h3>
          <div v-if="selectedUser.diaries?.length" class="diary-list">
            <div v-for="diary in selectedUser.diaries" :key="diary.id" class="diary-item">
              <div class="diary-header">
                <span class="diary-date">{{ diary.diary_date }}</span>
                <span :class="'mood-tag mood-' + diary.mood">{{ getMoodText(diary.mood) }}</span>
              </div>
              <div class="diary-content">
                <p class="diary-summary">{{ diary.content_summary }}</p>
                <span class="diary-time">{{ formatDateTime(diary.created_at) }}</span>
              </div>
            </div>
          </div>
          <div v-else class="empty-tip">暂无日记记录</div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">import { ref, reactive, computed, onMounted, onUnmounted } from 'vue';
import { Search, Refresh, Download, User, UserFilled, Checked, Document, Monitor, List, Pointer, CirclePlus } from '@element-plus/icons-vue';
import { api } from '../../stores/user';
interface UserLoginDetail {
 login_time?: string;
 ip_address?: string;
 device_type?: string;
 login_status: string;
}
interface UserCheckinDetail {
 id: number;
 habit_name: string;
 habit_icon: string;
 checkin_date: string;
 checkin_time?: string;
 checkin_type: string;
 checkin_result: string;
}
interface UserTodoDetail {
 id: number;
 title: string;
 description?: string;
 priority: string;
 is_completed: boolean;
 completed_at?: string;
 created_at?: string;
}
interface UserDiaryDetail {
 id: number;
 diary_date: string;
 content: string;
 content_summary: string;
 mood: string;
 created_at?: string;
}
interface UserDailyActivity {
 user_id: number;
 user_nickname: string;
 user_phone: string;
 login_detail: UserLoginDetail;
 checkins: UserCheckinDetail[];
 completed_todos: UserTodoDetail[];
 incomplete_todos: UserTodoDetail[];
 diaries: UserDiaryDetail[];
}
interface ActivityResponse {
 total_users: number;
 activities: UserDailyActivity[];
}
// 响应式数据
const loading = ref(false);
const searchKeyword = ref('');
const filterUserId = ref<number | null>(null);
const filterDate = ref('');
const currentPage = ref(1);
const pageSize = ref(10);
const totalCount = ref(0);
const activities = ref<UserDailyActivity[]>([]);
const detailVisible = ref(false);
const selectedUser = ref<UserDailyActivity | null>(null);
let refreshTimer: number | null = null;
// 计算属性
const totalUsers = computed(() => activities.value.length);
const onlineCount = computed(() => activities.value.filter(a => a.login_detail.login_status === 'online').length);
const totalCheckins = computed(() => activities.value.reduce((sum, a) => sum + (a.checkins?.length || 0), 0));
const totalDiaries = computed(() => activities.value.reduce((sum, a) => sum + (a.diaries?.length || 0), 0));
// 格式化日期时间
function formatDateTime(dateStr?: string): string {
 if (!dateStr)
 return '-';
 try {
 const date = new Date(dateStr);
 return date.toLocaleString('zh-CN', {
 month: '2-digit',
 day: '2-digit',
 hour: '2-digit',
 minute: '2-digit',
 second: '2-digit'
 });
 }
 catch {
 return dateStr;
 }
}
// 获取优先级文本
function getPriorityText(priority: string): string {
 const map: Record<string, string> = {
 high: '高',
 medium: '中',
 low: '低'
 };
 return map[priority] || priority;
}
// 获取心情文本
function getMoodText(mood: string): string {
 const map: Record<string, string> = {
 happy: '开心',
 normal: '一般',
 sad: '难过'
 };
 return map[mood] || mood;
}
// 加载数据
async function loadData() {
 loading.value = true;
 try {
 const params: Record<string, any> = {
 skip: (currentPage.value - 1) * pageSize.value,
 limit: pageSize.value
 };
 if (searchKeyword.value) {
 params.search_keyword = searchKeyword.value;
 }
 if (filterUserId.value) {
 params.user_id = filterUserId.value;
 }
 if (filterDate.value) {
 params.start_date = filterDate.value;
 }
 const result: ActivityResponse = await api.get('/admin/users/activity', { params });
 activities.value = result.activities || [];
 totalCount.value = result.total_users || 0;
 }
 catch (error) {
 console.error('加载用户行为数据失败:', error);
 }
 finally {
 loading.value = false;
 }
}
// 搜索
function handleSearch() {
 currentPage.value = 1;
 loadData();
}
// 重置筛选条件
function handleReset() {
 searchKeyword.value = '';
 filterUserId.value = null;
 filterDate.value = '';
 currentPage.value = 1;
 loadData();
}
// 导出数据
async function handleExport() {
 try {
 const params: Record<string, any> = {};
 if (searchKeyword.value) {
 params.search_keyword = searchKeyword.value;
 }
 if (filterUserId.value) {
 params.user_id = filterUserId.value;
 }
 if (filterDate.value) {
 params.start_date = filterDate.value;
 }
 const url = `/api/v1/admin/users/activity/export?${new URLSearchParams(params).toString()}`;
 const link = document.createElement('a');
 link.href = url;
 link.download = `user_activity_${filterDate.value || new Date().toISOString().split('T')[0]}.csv`;
 document.body.appendChild(link);
 link.click();
 document.body.removeChild(link);
 }
 catch (error) {
 console.error('导出数据失败:', error);
 }
}
// 分页改变
function handlePageChange(page: number) {
 currentPage.value = page;
 loadData();
}
// 行点击
function handleRowClick(row: UserDailyActivity) {
 selectedUser.value = row;
 detailVisible.value = true;
}
// 查看详情
function viewDetail(row: UserDailyActivity) {
 selectedUser.value = row;
 detailVisible.value = true;
}
// 初始化
onMounted(() => {
 loadData();
 // 设置定时刷新（每30秒）
 refreshTimer = window.setInterval(() => {
 loadData();
 }, 30000);
});
// 清理
onUnmounted(() => {
 if (refreshTimer) {
 clearInterval(refreshTimer);
 }
});
</script>

<style lang="scss" scoped>
.activity-container {
  padding: 20px;
  background: var(--bg-primary);
  min-height: 100vh;
}

/* 筛选栏 */
.filter-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: var(--bg-card);
  padding: 20px 24px;
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-light);
  margin-bottom: 24px;
  transition: all var(--transition-normal);

  &:hover {
    box-shadow: var(--shadow-hover);
  }

  .filter-left {
    display: flex;
    gap: 16px;
    align-items: center;
    flex-wrap: wrap;
  }

  .search-input {
    width: 280px;

    :deep(.el-input__wrapper) {
      background-color: var(--bg-primary);
      border: 1px solid transparent;
      border-radius: var(--radius-md);
      transition: all var(--transition-fast);

      &:hover {
        border-color: var(--accent-color);
      }

      &.is-focus {
        border-color: var(--accent-dark);
        background-color: var(--bg-card);
      }
    }
  }

  .user-id-input {
    width: 120px;

    :deep(.el-input__wrapper) {
      background-color: var(--bg-primary);
      border-radius: var(--radius-md);
    }
  }

  .date-picker {
    width: 180px;

    :deep(.el-input__wrapper) {
      background-color: var(--bg-primary);
      border-radius: var(--radius-md);
    }
  }

  .filter-right {
    display: flex;
    gap: 12px;
  }

  .search-btn {
    background: linear-gradient(135deg, var(--accent-color) 0%, var(--accent-dark) 100%);
    border: none;
    border-radius: var(--radius-md);
    padding: 0 20px;
    font-weight: 500;
    transition: all var(--transition-fast);

    &:hover:not(:disabled) {
      transform: translateY(-2px);
      box-shadow: 0 4px 12px rgba(129, 212, 250, 0.4);
    }
  }

  .reset-btn,
  .export-btn {
    border-radius: var(--radius-md);
    padding: 0 20px;
    transition: all var(--transition-fast);

    &:hover:not(:disabled) {
      background-color: var(--bg-secondary);
    }
  }
}

/* 统计卡片 */
.stats-row {
  margin-bottom: 24px;

  .stat-card {
    background: var(--bg-card);
    border-radius: var(--radius-lg);
    padding: 24px;
    display: flex;
    align-items: center;
    gap: 20px;
    box-shadow: var(--shadow-light);
    transition: all var(--transition-normal);
    position: relative;
    overflow: hidden;

    &::before {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      width: 4px;
      height: 100%;
      background: linear-gradient(180deg, var(--accent-color) 0%, var(--accent-dark) 100%);
      border-radius: var(--radius-lg) 0 0 var(--radius-lg);
    }

    &:hover {
      transform: translateY(-4px);
      box-shadow: var(--shadow-hover);
    }

    .stat-icon {
      width: 64px;
      height: 64px;
      border-radius: var(--radius-md);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 28px;
      color: white;
      flex-shrink: 0;
      transition: transform var(--transition-fast);

      &:hover {
        transform: scale(1.05);
      }

      &.blue {
        background: linear-gradient(135deg, var(--accent-color) 0%, var(--accent-dark) 100%);
      }

      &.green {
        background: linear-gradient(135deg, #81C784 0%, #4CAF50 100%);
      }

      &.orange {
        background: linear-gradient(135deg, #FFB74D 0%, #FF9800 100%);
      }

      &.purple {
        background: linear-gradient(135deg, #CE93D8 0%, #9C27B0 100%);
      }
    }

    .stat-info {
      display: flex;
      flex-direction: column;
      gap: 4px;

      .stat-value {
        font-size: 32px;
        font-weight: 700;
        color: var(--text-primary);
        line-height: 1.2;
      }

      .stat-label {
        font-size: 14px;
        color: var(--text-muted);
        letter-spacing: 0.5px;
      }
    }
  }
}

/* 活动列表 */
.activity-list {
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-light);
  overflow: hidden;
  transition: all var(--transition-normal);

  &:hover {
    box-shadow: var(--shadow-hover);
  }

  .list-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px 24px;
    background: linear-gradient(135deg, var(--bg-secondary) 0%, var(--bg-card) 100%);
    border-bottom: none;

    .list-title {
      font-size: 18px;
      font-weight: 600;
      color: var(--text-primary);
      letter-spacing: 1px;
    }

    .list-count {
      font-size: 14px;
      color: var(--text-muted);
    }
  }

  .activity-table {
    width: 100%;

    :deep(.el-table__header) {
      th {
        background-color: var(--bg-secondary) !important;
        color: var(--text-secondary);
        font-weight: 600;
        border-bottom: 1px solid var(--bg-secondary);
      }
    }

    :deep(.el-table__body) {
      tr {
        transition: all var(--transition-fast);
        cursor: pointer;

        &:hover {
          background-color: rgba(129, 212, 250, 0.08);
        }
      }

      td {
        color: var(--text-primary);
        border-bottom: 1px solid rgba(0, 0, 0, 0.03);
      }
    }
  }

  .badge {
    display: inline-block;
    padding: 4px 10px;
    border-radius: var(--radius-sm);
    font-size: 12px;
    font-weight: 500;

    &.badge-checkin {
      background: rgba(76, 175, 80, 0.1);
      color: #4CAF50;
    }

    &.badge-todo {
      background: rgba(255, 152, 0, 0.1);
      color: #FF9800;
    }

    &.badge-diary {
      background: rgba(129, 212, 250, 0.2);
      color: #4FC3F7;
    }
  }
}

/* 分页 */
.pagination-container {
  display: flex;
  justify-content: center;
  padding: 20px;
  border-top: 1px solid var(--bg-secondary);

  :deep(.el-pagination) {
    --el-pagination-button-bg-color: var(--bg-card);
    --el-pagination-button-text-color: var(--text-secondary);
    --el-pagination-button-active-bg-color: var(--accent-color);
    --el-pagination-button-active-text-color: #fff;
  }

  :deep(.el-pagination__item) {
    border-radius: var(--radius-sm);
    margin: 0 4px;
    transition: all var(--transition-fast);

    &:hover:not(.is-disabled) {
      background-color: var(--bg-secondary);
    }
  }
}

/* 详情弹窗 */
:deep(.el-dialog) {
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-hover);
  overflow: hidden;
}

:deep(.el-dialog__header) {
  background: linear-gradient(135deg, var(--bg-secondary) 0%, var(--bg-card) 100%);
  border-bottom: none;
  padding: 24px;
}

:deep(.el-dialog__title) {
  color: var(--text-primary);
  font-weight: 600;
  font-size: 18px;
}

.detail-content {
  max-height: 600px;
  overflow-y: auto;
  padding: 8px 0;
}

.detail-section {
  margin-bottom: 24px;
  padding-bottom: 24px;
  border-bottom: 1px solid var(--bg-secondary);

  &:last-child {
    border-bottom: none;
    margin-bottom: 0;
    padding-bottom: 0;
  }

  .section-title {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    gap: 8px;

    .section-count {
      font-size: 14px;
      font-weight: normal;
      color: var(--text-muted);
    }
  }
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;

  .info-item {
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding: 12px;
    background: var(--bg-primary);
    border-radius: var(--radius-md);

    .info-label {
      font-size: 13px;
      color: var(--text-muted);
    }

    .info-value {
      font-size: 15px;
      font-weight: 500;
      color: var(--text-primary);
    }
  }
}

.login-info {
  display: flex;
  align-items: flex-start;
  gap: 20px;

  .login-status {
    flex-shrink: 0;

    :deep(.el-tag) {
      border-radius: var(--radius-md);
      padding: 6px 16px;
      font-size: 14px;
      font-weight: 500;

      &.el-tag--success {
        background: rgba(76, 175, 80, 0.1);
        border-color: rgba(76, 175, 80, 0.2);
        color: #4CAF50;
      }

      &.el-tag--info {
        background: rgba(129, 212, 250, 0.2);
        border-color: rgba(79, 195, 247, 0.3);
        color: #4FC3F7;
      }
    }
  }

  .login-details {
    flex: 1;

    .detail-row {
      font-size: 14px;
      color: var(--text-secondary);
      margin-bottom: 10px;

      .detail-label {
        color: var(--text-muted);
      }
    }
  }
}

.todo-group {
  margin-bottom: 20px;

  &:last-child {
    margin-bottom: 0;
  }

  .todo-title {
    font-size: 14px;
    font-weight: 600;
    color: var(--text-secondary);
    margin-bottom: 14px;
    padding: 8px 12px;
    background: var(--bg-secondary);
    border-radius: var(--radius-sm);
    display: inline-block;
  }

  .todo-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .todo-item {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    padding: 14px;
    background: var(--bg-primary);
    border-radius: var(--radius-md);
    transition: all var(--transition-fast);

    &:hover {
      background: var(--bg-secondary);
    }

    &.completed {
      opacity: 0.7;

      .todo-title {
        text-decoration: line-through;
      }
    }

    .todo-icon {
      font-size: 18px;
      color: var(--accent-color);
      flex-shrink: 0;
      margin-top: 2px;
    }

    .todo-content {
      flex: 1;

      .todo-title {
        font-size: 14px;
        color: var(--text-primary);
        display: block;
        margin-bottom: 6px;
        padding: 0;
        background: none;
        border-radius: 0;
        font-weight: 500;
      }

      .todo-meta {
        display: flex;
        gap: 12px;
        font-size: 12px;
        color: var(--text-muted);
      }
    }
  }
}

.priority-tag {
  padding: 3px 8px;
  border-radius: var(--radius-sm);
  font-size: 12px;
  font-weight: 500;

  &.priority-high {
    background: rgba(239, 83, 80, 0.1);
    color: #EF5350;
  }

  &.priority-medium {
    background: rgba(255, 152, 0, 0.1);
    color: #FF9800;
  }

  &.priority-low {
    background: rgba(76, 175, 80, 0.1);
    color: #4CAF50;
  }
}

.diary-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.diary-item {
  padding: 18px;
  background: var(--bg-primary);
  border-radius: var(--radius-md);
  transition: all var(--transition-fast);

  &:hover {
    background: var(--bg-secondary);
  }

  .diary-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;

    .diary-date {
      font-size: 14px;
      color: var(--text-secondary);
      font-weight: 500;
    }
  }

  .diary-content {
    .diary-summary {
      font-size: 14px;
      color: var(--text-primary);
      line-height: 1.6;
      margin-bottom: 10px;
    }

    .diary-time {
      font-size: 12px;
      color: var(--text-muted);
    }
  }
}

.mood-tag {
  padding: 5px 14px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;

  &.mood-happy {
    background: rgba(76, 175, 80, 0.15);
    color: #4CAF50;
  }

  &.mood-normal {
    background: rgba(255, 152, 0, 0.15);
    color: #FF9800;
  }

  &.mood-sad {
    background: rgba(79, 195, 247, 0.2);
    color: #4FC3F7;
  }
}

.empty-tip {
  text-align: center;
  color: var(--text-muted);
  padding: 30px;
  background: var(--bg-primary);
  border-radius: var(--radius-md);
}

@media (max-width: 768px) {
  .activity-container {
    padding: 12px;
  }

  .filter-bar {
    flex-wrap: wrap;
    gap: 12px;

    .filter-left {
      width: 100%;
      order: 2;
    }

    .filter-right {
      width: 100%;
      order: 1;
      justify-content: flex-end;
    }

    .search-input {
      width: 100%;
    }
  }
}
</style>