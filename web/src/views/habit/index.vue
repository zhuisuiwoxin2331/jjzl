<template>
  <div class="habits-page">
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span class="title">习惯模板列表</span>
          <el-button type="primary" @click="showAddDialog">
            添加模板
          </el-button>
        </div>
      </template>

      <el-table :data="templates" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="习惯名称" min-width="120">
          <template #default="{ row }">
            <span class="habit-name">
              <span class="habit-icon">{{ row.icon }}</span>
              {{ row.name }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="icon" label="图标" width="100">
          <template #default="{ row }">
            <span class="icon-display">{{ row.icon }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="color" label="颜色" width="120">
          <template #default="{ row }">
            <div class="color-display">
              <span class="color-dot" :style="{ backgroundColor: row.color }"></span>
              <span>{{ row.color }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="frequency" label="频率" width="100">
          <template #default="{ row }">
            {{ row.frequency === 'daily' ? '每日' : '每周' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="editTemplate(row)">
              编辑
            </el-button>
            <el-button type="danger" size="small" @click="deleteTemplate(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑模板' : '添加模板'"
      width="500px"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="习惯名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入习惯名称" maxlength="20" />
        </el-form-item>
        <el-form-item label="图标" prop="icon">
          <div class="icon-selector">
            <span
              v-for="icon in iconOptions"
              :key="icon"
              class="icon-option"
              :class="{ selected: form.icon === icon }"
              @click="form.icon = icon"
            >{{ icon }}</span>
          </div>
        </el-form-item>
        <el-form-item label="颜色" prop="color">
          <div class="color-selector">
            <span
              v-for="c in colorOptions"
              :key="c"
              class="color-option"
              :class="{ selected: form.color === c }"
              :style="{ backgroundColor: c }"
              @click="form.color = c"
            ></span>
          </div>
        </el-form-item>
        <el-form-item label="频率" prop="frequency">
          <el-radio-group v-model="form.frequency">
            <el-radio value="daily">每日</el-radio>
            <el-radio value="weekly">每周</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '../../stores/user'

interface Template {
  id: number
  name: string
  icon: string
  color: string
  frequency: string
}

const loading = ref(false)
const templates = ref<Template[]>([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref<number | null>(null)
const formRef = ref()

const iconOptions = ['📌', '🌅', '💧', '🏃', '📚', '🌙', '🎯', '💪', '🧘', '✍️', '🎨', '🎵']
const colorOptions = ['#4A90E2', '#FF9800', '#4CAF50', '#9C27B0', '#673AB7', '#E91E63', '#00BCD4', '#FF5722']

const form = reactive({
  name: '',
  icon: '📌',
  color: '#4A90E2',
  frequency: 'daily'
})

const rules = {
  name: [{ required: true, message: '请输入习惯名称', trigger: 'blur' }]
}

onMounted(() => {
  loadTemplates()
})

async function loadTemplates() {
  loading.value = true
  try {
    templates.value = await api.get('/admin/habits/templates')
  } catch (error) {
    console.error('加载模板失败:', error)
  } finally {
    loading.value = false
  }
}

function showAddDialog() {
  isEdit.value = false
  editingId.value = null
  form.name = ''
  form.icon = '📌'
  form.color = '#4A90E2'
  form.frequency = 'daily'
  dialogVisible.value = true
}

function editTemplate(template: Template) {
  isEdit.value = true
  editingId.value = template.id
  form.name = template.name
  form.icon = template.icon
  form.color = template.color
  form.frequency = template.frequency || 'daily'
  dialogVisible.value = true
}

async function submitForm() {
  if (!formRef.value) return
  await formRef.value.validate(async (valid: boolean) => {
    if (valid) {
      try {
        if (isEdit.value && editingId.value) {
          await api.put(`/admin/habits/templates/${editingId.value}`, {
            name: form.name,
            icon: form.icon,
            color: form.color,
            frequency: form.frequency
          })
          ElMessage.success('更新成功')
        } else {
          await api.post('/admin/habits/templates', {
            name: form.name,
            icon: form.icon,
            color: form.color,
            frequency: form.frequency
          })
          ElMessage.success('添加成功')
        }
        dialogVisible.value = false
        await loadTemplates()
      } catch (error: any) {
        ElMessage.error(error.message || '操作失败')
      }
    }
  })
}

async function deleteTemplate(template: Template) {
  try {
    await ElMessageBox.confirm(`确定要删除习惯 "${template.name}" 吗？`, '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await api.delete(`/admin/habits/templates/${template.id}`)
    ElMessage.success('删除成功')
    await loadTemplates()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '删除失败')
    }
  }
}
</script>

<style lang="scss" scoped>
.habits-page {
  padding: 20px;
  background: var(--bg-primary);
  min-height: 100vh;

  .table-card {
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow-light);
    border: none;
    background: var(--bg-card);
    overflow: hidden;
    transition: all var(--transition-normal);

    &:hover {
      box-shadow: var(--shadow-hover);
    }

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 20px 24px;
      background: linear-gradient(135deg, var(--bg-secondary) 0%, var(--bg-card) 100%);
      border-bottom: none;

      .title {
        font-size: 18px;
        font-weight: 600;
        color: var(--text-primary);
        letter-spacing: 1px;
      }

      :deep(.el-button) {
        background: linear-gradient(135deg, var(--accent-color) 0%, var(--accent-dark) 100%);
        border: none;
        border-radius: var(--radius-md);
        font-weight: 500;
        transition: all var(--transition-fast);

        &:hover:not(:disabled) {
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(129, 212, 250, 0.4);
        }
      }
    }

    :deep(.el-card__body) {
      padding: 0;
    }

    :deep(.el-table) {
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

      :deep(.el-button) {
        border-radius: var(--radius-sm);
        transition: all var(--transition-fast);

        &:hover:not(:disabled) {
          transform: translateY(-1px);
        }

        &.el-button--primary {
          background: linear-gradient(135deg, var(--accent-color) 0%, var(--accent-dark) 100%);
          border: none;
        }

        &.el-button--danger {
          background: linear-gradient(135deg, #FFCDD2 0%, #EF5350 100%);
          border: none;
        }
      }
    }
  }

  .habit-name {
    display: flex;
    align-items: center;
    gap: 10px;

    .habit-icon {
      font-size: 20px;
    }
  }

  .icon-display {
    font-size: 26px;
  }

  .color-display {
    display: flex;
    align-items: center;
    gap: 10px;

    .color-dot {
      width: 22px;
      height: 22px;
      border-radius: 50%;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    }
  }
}

.icon-selector {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;

  .icon-option {
    width: 44px;
    height: 44px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    border-radius: var(--radius-md);
    background: var(--bg-primary);
    cursor: pointer;
    transition: all var(--transition-fast);

    &:hover {
      background: var(--bg-secondary);
      transform: translateY(-2px);
    }

    &.selected {
      background: var(--bg-secondary);
      box-shadow: 0 0 0 2px var(--accent-color);
      transform: translateY(-2px);
    }
  }
}

.color-selector {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;

  .color-option {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    cursor: pointer;
    border: 3px solid transparent;
    transition: all var(--transition-fast);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);

    &:hover {
      transform: scale(1.15);
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }

    &.selected {
      border-color: var(--text-primary);
      transform: scale(1.15);
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }
  }
}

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

:deep(.el-dialog__footer) {
  padding: 16px 24px;
  border-top: 1px solid var(--bg-secondary);

  :deep(.el-button) {
    border-radius: var(--radius-md);
    transition: all var(--transition-fast);

    &.el-button--primary {
      background: linear-gradient(135deg, var(--accent-color) 0%, var(--accent-dark) 100%);
      border: none;

      &:hover:not(:disabled) {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(129, 212, 250, 0.4);
      }
    }
  }
}

:deep(.el-form) {
  :deep(.el-form-item) {
    margin-bottom: 20px;

    label {
      color: var(--text-muted);
      font-weight: 500;
    }

    :deep(.el-input__wrapper) {
      background-color: var(--bg-primary);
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
}

:deep(.el-radio-group) {
  :deep(.el-radio) {
    margin-right: 24px;
    margin-bottom: 8px;

    :deep(.el-radio__input) {
      :deep(.el-radio__inner) {
        border-color: var(--accent-color);
      }

      &.is-checked {
        :deep(.el-radio__inner) {
          background: var(--accent-color);
          border-color: var(--accent-color);
        }
      }
    }

    :deep(.el-radio__label) {
      color: var(--text-secondary);
    }
  }
}

@media (max-width: 768px) {
  .habits-page {
    padding: 12px;
  }
}
</style>
