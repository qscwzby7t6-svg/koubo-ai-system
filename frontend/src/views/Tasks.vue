<template>
  <div class="tasks-page fade-in">
    <div class="page-card">
      <div class="page-card-header">
        <h3>任务管理</h3>
        <div class="header-actions">
          <el-button @click="store.fetchTasks()" :loading="store.loading">
            <el-icon><Refresh /></el-icon> 刷新
          </el-button>
          <el-button type="primary" @click="$router.push('/create-task')">
            <el-icon><Plus /></el-icon> 创建任务
          </el-button>
        </div>
      </div>

      <!-- 筛选栏 -->
      <div class="filter-bar">
        <el-radio-group v-model="statusFilter" @change="handleFilterChange" size="small">
          <el-radio-button label="">全部</el-radio-button>
          <el-radio-button label="pending">待处理</el-radio-button>
          <el-radio-button label="processing">处理中</el-radio-button>
          <el-radio-button label="completed">已完成</el-radio-button>
          <el-radio-button label="failed">已失败</el-radio-button>
        </el-radio-group>

        <div class="filter-right">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索任务..."
            prefix-icon="Search"
            clearable
            size="small"
            style="width: 220px;"
            @input="handleSearch"
          />
        </div>
      </div>

      <!-- 任务列表 -->
      <el-table
        :data="store.filteredTasks"
        stripe
        v-loading="store.loading"
        style="width: 100%"
        @sort-change="handleSortChange"
      >
        <el-table-column prop="task_id" label="任务ID" width="140" show-overflow-tooltip />

        <el-table-column prop="title" label="任务名称" min-width="220" show-overflow-tooltip>
          <template #default="{ row }">
            <el-link type="primary" @click="viewDetail(row)">{{ row.title }}</el-link>
          </template>
        </el-table-column>

        <el-table-column prop="type" label="类型" width="90" align="center" sortable="custom">
          <template #default="{ row }">
            <el-tag :class="['type-tag', row.type]" size="small" effect="light">
              {{ typeLabels[row.type] || row.type }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="status" label="状态" width="100" align="center" sortable="custom">
          <template #default="{ row }">
            <el-tag :class="['status-tag', row.status]" size="small" effect="light">
              {{ statusLabels[row.status] || row.status }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="progress" label="进度" width="140">
          <template #default="{ row }">
            <el-progress
              :percentage="row.progress"
              :status="progressStatus(row.status)"
              :stroke-width="6"
            />
          </template>
        </el-table-column>

        <el-table-column prop="created_at" label="创建时间" width="170" sortable="custom">
          <template #default="{ row }">
            <span style="font-size: 0.85rem; color: #909399;">
              {{ formatTime(row.created_at) }}
            </span>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="180" align="center" fixed="right">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="viewDetail(row)">详情</el-button>
            <el-button
              v-if="row.status === 'processing'"
              text type="warning" size="small"
              @click="handleCancel(row)"
            >取消</el-button>
            <el-button
              v-if="row.status === 'completed'"
              text type="success" size="small"
              @click="handleDownload(row)"
            >下载</el-button>
            <el-button
              v-if="row.status === 'failed' || row.status === 'cancelled' || row.status === 'completed'"
              text type="danger" size="small"
              @click="handleDelete(row)"
            >删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="store.pagination.total"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </div>

    <!-- 任务详情对话框 -->
    <el-dialog
      v-model="detailVisible"
      :title="`任务详情 - ${detailData?.task_id || ''}`"
      width="680px"
      destroy-on-close
    >
      <div v-if="detailData" class="task-detail-dialog">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="任务ID" :span="2">{{ detailData.task_id }}</el-descriptions-item>
          <el-descriptions-item label="任务名称" :span="2">{{ detailData.title }}</el-descriptions-item>
          <el-descriptions-item label="类型">
            <el-tag :class="['type-tag', detailData.type]" size="small">
              {{ typeLabels[detailData.type] }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :class="['status-tag', detailData.status]" size="small">
              {{ statusLabels[detailData.status] }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="进度" :span="2">
            <el-progress :percentage="detailData.progress" :status="progressStatus(detailData.status)" />
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatTime(detailData.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="更新时间">{{ formatTime(detailData.updated_at) }}</el-descriptions-item>
        </el-descriptions>

        <!-- 任务结果 -->
        <div v-if="detailData.result" class="detail-section">
          <h4>任务结果</h4>
          <div class="result-content">
            <div v-if="detailData.result.script" class="script-preview">
              <label>提取的文案：</label>
              <p>{{ detailData.result.script }}</p>
            </div>
            <div v-if="detailData.result.video_url" class="video-preview">
              <label>生成视频：</label>
              <video controls :src="detailData.result.video_url" style="max-width: 100%; border-radius: 6px;" />
            </div>
            <el-input
              type="textarea"
              :model-value="JSON.stringify(detailData.result, null, 2)"
              :rows="6"
              readonly
            />
          </div>
        </div>

        <!-- 错误信息 -->
        <div v-if="detailData.error" class="detail-section">
          <h4>错误信息</h4>
          <el-alert :title="detailData.error" type="error" show-icon :closable="false" />
        </div>

        <!-- 操作按钮 -->
        <div class="detail-actions">
          <el-button
            v-if="detailData.status === 'completed'"
            type="success"
            @click="handleDownload(detailData)"
          >下载结果</el-button>
          <el-button
            v-if="detailData.status === 'failed'"
            type="primary"
            @click="handleRetry(detailData)"
          >重新执行</el-button>
          <el-button @click="detailVisible = false">关闭</el-button>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useTaskStore } from '@/store/task'

const store = useTaskStore()

const statusFilter = ref('')
const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = ref(20)

const detailVisible = ref(false)
const detailData = ref(null)

const typeLabels = { extract: '提取', rewrite: '仿写', video: '视频', batch: '批量' }
const statusLabels = {
  pending: '待处理', processing: '处理中',
  completed: '已完成', failed: '已失败', cancelled: '已取消'
}

const progressStatus = (status) => {
  switch (status) {
    case 'completed': return 'success'
    case 'failed': return 'exception'
    default: return undefined
  }
}

const formatTime = (t) => t ? new Date(t).toLocaleString('zh-CN') : '-'

const handleFilterChange = (val) => {
  store.setFilter('status', val)
}

const handleSearch = (val) => {
  store.setFilter('keyword', val)
}

const handleSortChange = ({ prop, order }) => {
  // 排序逻辑
}

const handlePageChange = (page) => {
  store.setPage(page)
}

const handleSizeChange = (size) => {
  pageSize.value = size
  store.setPage(1)
}

const viewDetail = (task) => {
  detailData.value = task
  detailVisible.value = true
}

const handleCancel = async (task) => {
  try {
    await ElMessageBox.confirm('确定要取消这个任务吗？', '取消任务', { type: 'warning' })
    await store.cancelTask(task.task_id)
    ElMessage.success('任务已取消')
  } catch {}
}

const handleDelete = async (task) => {
  try {
    await ElMessageBox.confirm('确定要删除这个任务吗？此操作不可恢复。', '删除任务', { type: 'warning' })
    await store.removeTask(task.task_id)
    ElMessage.success('任务已删除')
  } catch {}
}

const handleDownload = (task) => {
  ElMessage.success(`开始下载任务 ${task.task_id} 的结果`)
}

const handleRetry = (task) => {
  ElMessage.info('正在重新提交任务...')
}

onMounted(() => {
  store.fetchTasks()
})
</script>

<style lang="scss" scoped>
.filter-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}

.task-detail-dialog {
  .detail-section {
    margin-top: 20px;

    h4 {
      font-size: 0.95rem;
      color: #606266;
      margin-bottom: 10px;
    }
  }

  .detail-actions {
    margin-top: 24px;
    text-align: right;
  }
}
</style>