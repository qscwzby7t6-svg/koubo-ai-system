<template>
  <div class="dashboard fade-in">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :xs="12" :sm="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: #ecf5ff; color: #409eff;">
            <el-icon :size="24"><List /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">总任务数</div>
            <div class="stat-value">{{ store.totalTasks }}</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: #f0f9eb; color: #67c23a;">
            <el-icon :size="24"><CircleCheck /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">已完成</div>
            <div class="stat-value">{{ store.completedCount }} ({{ completionRate }}%)</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: #fdf6ec; color: #e6a23c;">
            <el-icon :size="24"><Clock /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">进行中</div>
            <div class="stat-value">{{ store.processingCount + store.pendingCount }}</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: #fef0f0; color: #f56c6c;">
            <el-icon :size="24"><WarningFilled /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">失败任务</div>
            <div class="stat-value">{{ store.failedCount }}</div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <!-- 最近任务 -->
      <el-col :span="16">
        <div class="page-card">
          <div class="page-card-header">
            <h3>最近任务</h3>
            <el-button text type="primary" @click="$router.push('/tasks')">
              查看全部 <el-icon><ArrowRight /></el-icon>
            </el-button>
          </div>

          <el-table :data="recentTasks" stripe style="width: 100%">
            <el-table-column prop="title" label="任务名称" min-width="200">
              <template #default="{ row }">
                <div class="task-name-cell">
                  <span>{{ row.title }}</span>
                </div>
              </template>
            </el-table-column>

            <el-table-column prop="type" label="类型" width="100" align="center">
              <template #default="{ row }">
                <el-tag :class="['type-tag', row.type]" size="small" effect="light">
                  {{ typeLabels[row.type] || row.type }}
                </el-tag>
              </template>
            </el-table-column>

            <el-table-column prop="status" label="状态" width="100" align="center">
              <template #default="{ row }">
                <el-tag :class="['status-tag', row.status]" size="small" effect="light">
                  {{ statusLabels[row.status] || row.status }}
                </el-tag>
              </template>
            </el-table-column>

            <el-table-column prop="progress" label="进度" width="150">
              <template #default="{ row }">
                <el-progress
                  :percentage="row.progress"
                  :status="progressStatus(row.status)"
                  :stroke-width="6"
                />
              </template>
            </el-table-column>

            <el-table-column prop="created_at" label="创建时间" width="170">
              <template #default="{ row }">
                <span style="font-size: 0.85rem; color: #909399;">
                  {{ formatTime(row.created_at) }}
                </span>
              </template>
            </el-table-column>

            <el-table-column label="操作" width="80" align="center">
              <template #default="{ row }">
                <el-button text type="primary" size="small" @click="viewDetail(row)">
                  详情
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>

      <!-- 待审核 & 快捷操作 -->
      <el-col :span="8">
        <!-- 快捷操作 -->
        <div class="page-card">
          <div class="page-card-header">
            <h3>快捷操作</h3>
          </div>
          <div class="quick-actions">
            <el-button type="primary" @click="$router.push('/create-task')" class="action-btn">
              <el-icon :size="20"><VideoCamera /></el-icon>
              <span>从视频提取文案</span>
            </el-button>
            <el-button type="success" @click="quickRewrite" class="action-btn">
              <el-icon :size="20"><EditPen /></el-icon>
              <span>文案仿写</span>
            </el-button>
            <el-button type="warning" @click="quickVideo" class="action-btn">
              <el-icon :size="20"><Film /></el-icon>
              <span>生成视频</span>
            </el-button>
            <el-button type="info" @click="quickBatch" class="action-btn">
              <el-icon :size="20"><Files /></el-icon>
              <span>批量处理</span>
            </el-button>
          </div>
        </div>

        <!-- 待审核 -->
        <div class="page-card">
          <div class="page-card-header">
            <h3>待审核内容</h3>
            <el-badge :value="store.pendingReviews.length" type="warning" />
          </div>

          <div v-if="store.pendingReviews.length === 0" class="empty-state">
            <el-icon><CircleCheckFilled /></el-icon>
            <p>暂无待审核内容</p>
          </div>

          <div v-else class="review-list">
            <div
              v-for="review in store.pendingReviews.slice(0, 5)"
              :key="review.id"
              class="review-item"
            >
              <div class="review-info">
                <div class="review-title">{{ review.title }}</div>
                <div class="review-meta">
                  <el-tag size="small" effect="plain">
                    {{ review.platform === 'douyin' ? '抖音' : review.platform === 'bilibili' ? 'B站' : review.platform }}
                  </el-tag>
                  <span>{{ review.duration }}</span>
                </div>
              </div>
              <el-button text type="primary" size="small" @click="goReview(review)">
                审核
              </el-button>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 任务详情对话框 -->
    <el-dialog v-model="detailVisible" :title="`任务详情 - ${detailData?.task_id || ''}`" width="640px">
      <div v-if="detailData" class="task-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="任务名称" :span="2">{{ detailData.title }}</el-descriptions-item>
          <el-descriptions-item label="类型">
            <el-tag :class="['type-tag', detailData.type]" size="small">{{ typeLabels[detailData.type] }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :class="['status-tag', detailData.status]" size="small">{{ statusLabels[detailData.status] }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="进度" :span="2">
            <el-progress :percentage="detailData.progress" :status="progressStatus(detailData.status)" />
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatTime(detailData.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="更新时间">{{ formatTime(detailData.updated_at) }}</el-descriptions-item>
        </el-descriptions>

        <div v-if="detailData.result" class="result-section">
          <h4>任务结果</h4>
          <el-input
            type="textarea"
            :model-value="JSON.stringify(detailData.result, null, 2)"
            :rows="6"
            readonly
          />
        </div>

        <div v-if="detailData.error" class="error-section">
          <h4>错误信息</h4>
          <el-alert :title="detailData.error" type="error" show-icon :closable="false" />
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useTaskStore } from '@/store/task'

const router = useRouter()
const store = useTaskStore()

const detailVisible = ref(false)
const detailData = ref(null)

const typeLabels = { extract: '提取', rewrite: '仿写', video: '视频', batch: '批量' }
const statusLabels = {
  pending: '待处理', processing: '处理中',
  completed: '已完成', failed: '已失败', cancelled: '已取消'
}

const recentTasks = computed(() => store.tasks.slice(0, 8))

const completionRate = computed(() => {
  if (store.totalTasks === 0) return 0
  return Math.round((store.completedCount / store.totalTasks) * 100)
})

const progressStatus = (status) => {
  switch (status) {
    case 'completed': return 'success'
    case 'failed': return 'exception'
    case 'processing': return undefined
    default: return undefined
  }
}

const formatTime = (t) => {
  if (!t) return '-'
  return new Date(t).toLocaleString('zh-CN')
}

const viewDetail = (task) => {
  detailData.value = task
  detailVisible.value = true
}

const quickRewrite = () => router.push({ path: '/create-task', query: { type: 'rewrite' } })
const quickVideo = () => router.push({ path: '/create-task', query: { type: 'video' } })
const quickBatch = () => router.push({ path: '/create-task', query: { type: 'batch' } })

const goReview = (review) => {
  router.push({ path: '/publish-review', query: { id: review.id } })
}

onMounted(() => {
  store.fetchTasks()
  store.fetchPendingReviews()
})
</script>

<style lang="scss" scoped>
.stats-row {
  margin-bottom: 20px;
}

.quick-actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.action-btn {
  height: auto;
  padding: 16px 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  border-radius: 8px;

  span {
    font-size: 0.85rem;
  }
}

.review-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.review-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px;
  background: #f7fafc;
  border-radius: 6px;
  border-left: 3px solid #e6a23c;
}

.review-title {
  font-weight: 500;
  margin-bottom: 4px;
  font-size: 0.9rem;
}

.review-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.8rem;
  color: #909399;
}

.task-detail {
  h4 {
    margin: 16px 0 8px;
    font-size: 0.95rem;
    color: #606266;
  }
}

.result-section, .error-section {
  margin-top: 16px;
}
</style>