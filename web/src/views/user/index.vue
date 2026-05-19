<template>
  <div class="users-page">
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span class="title">👥 用户列表</span>
        </div>
      </template>

      <el-table :data="users" v-loading="loading" stripe class="user-table">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="nickname" label="昵称" min-width="120" />
        <el-table-column prop="phone" label="手机号" width="130">
          <template #default="{ row }">
            {{ formatPhone(row.phone) }}
          </template>
        </el-table-column>
        <el-table-column prop="role" label="角色" width="100">
          <template #default="{ row }">
            <el-tag :type="row.role === 'admin' ? 'danger' : 'success'" size="small" class="role-tag">
              {{ row.role === 'admin' ? '管理员' : '普通用户' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="is_active" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'" size="small" class="status-tag">
              {{ row.is_active ? '正常' : '已禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="注册时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button
              :type="row.is_active ? 'warning' : 'success'"
              size="small"
              @click="toggleUserStatus(row)"
              :disabled="row.role === 'admin'"
              class="action-btn toggle-btn"
            >
              {{ row.is_active ? '禁用' : '启用' }}
            </el-button>
            <el-button
              type="danger"
              size="small"
              @click="deleteUser(row)"
              :disabled="row.role === 'admin'"
              class="action-btn delete-btn"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          layout="total, prev, pager, next"
          @current-change="loadUsers"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '../../stores/user'

interface User {
  id: number
  phone: string
  nickname: string
  role: string
  is_active: boolean
  created_at: string
}

const loading = ref(false)
const users = ref<User[]>([])
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

onMounted(() => {
  loadUsers()
})

async function loadUsers() {
  loading.value = true
  try {
    const skip = (currentPage.value - 1) * pageSize.value
    const data: User[] = await api.get(`/admin/users?skip=${skip}&limit=${pageSize.value}`)
    users.value = data
    total.value = data.length
  } catch (error) {
    console.error('加载用户失败:', error)
  } finally {
    loading.value = false
  }
}

async function toggleUserStatus(user: User) {
  try {
    await api.put(`/admin/users/${user.id}/toggle-active`)
    ElMessage.success(user.is_active ? '已禁用' : '已启用')
    await loadUsers()
  } catch (error: any) {
    ElMessage.error(error.message || '操作失败')
  }
}

async function deleteUser(user: User) {
  try {
    await ElMessageBox.confirm(`确定要删除用户 "${user.nickname}" 吗？此操作不可恢复。`, '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await api.delete(`/admin/users/${user.id}`)
    ElMessage.success('删除成功')
    await loadUsers()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '删除失败')
    }
  }
}

function formatPhone(phone: string | null) {
  if (!phone) return '未绑定'
  return phone.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2')
}

function formatDate(dateStr: string) {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN')
}
</script>

<style lang="scss" scoped>
.users-page {
  .table-card {
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow-light);
    border: none;
    overflow: hidden;
    transition: all var(--transition-normal);

    &:hover {
      box-shadow: var(--shadow-hover);
    }

    .card-header {
      background: linear-gradient(135deg, var(--bg-secondary) 0%, var(--bg-card) 100%);
      padding: 20px 24px;
      border-bottom: none;

      .title {
        font-size: 18px;
        font-weight: 600;
        color: var(--text-primary);
        letter-spacing: 1px;
      }
    }
  }

  .user-table {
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

        &:hover {
          background-color: rgba(129, 212, 250, 0.08);
        }
      }

      td {
        color: var(--text-primary);
        border-bottom: 1px solid rgba(0, 0, 0, 0.03);
      }
    }

    :deep(.el-table--border) {
      border: none;
    }
  }

  .role-tag {
    border-radius: var(--radius-sm);
    font-weight: 500;

    :deep(.el-tag--success) {
      background-color: rgba(129, 199, 132, 0.15);
      border-color: rgba(76, 175, 80, 0.3);
      color: #4CAF50;
    }

    :deep(.el-tag--danger) {
      background-color: rgba(239, 83, 80, 0.1);
      border-color: rgba(239, 83, 80, 0.2);
      color: #EF5350;
    }
  }

  .status-tag {
    border-radius: var(--radius-sm);
    font-weight: 500;

    :deep(.el-tag--success) {
      background-color: rgba(76, 175, 80, 0.1);
      border-color: rgba(76, 175, 80, 0.2);
      color: #4CAF50;
    }

    :deep(.el-tag--danger) {
      background-color: rgba(239, 83, 80, 0.1);
      border-color: rgba(239, 83, 80, 0.2);
      color: #EF5350;
    }
  }

  .action-btn {
    margin-right: 8px;
    border-radius: var(--radius-sm);
    transition: all var(--transition-fast);

    &:hover:not(:disabled) {
      transform: translateY(-1px);
    }

    &.toggle-btn {
      :deep(.el-button--warning) {
        background: linear-gradient(135deg, #FFB74D 0%, #FF9800 100%);
        border: none;
      }

      :deep(.el-button--success) {
        background: linear-gradient(135deg, #81C784 0%, #4CAF50 100%);
        border: none;
      }
    }

    &.delete-btn {
      :deep(.el-button--danger) {
        background: linear-gradient(135deg, #FFCDD2 0%, #EF5350 100%);
        border: none;
      }
    }
  }

  .pagination {
    margin-top: 24px;
    display: flex;
    justify-content: flex-end;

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

  @media (max-width: 768px) {
    .table-card {
      .card-header {
        padding: 16px 20px;

        .title {
          font-size: 16px;
        }
      }
    }
  }
}
</style>
