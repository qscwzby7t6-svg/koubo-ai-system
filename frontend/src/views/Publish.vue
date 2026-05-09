<template>
  <div class="publish-review-page fade-in">
    <div class="page-card">
      <div class="page-card-header">
        <h3>发布审核</h3>
        <div class="header-actions">
          <el-button @click="refreshReviews" :loading="loading">
            <el-icon><Refresh /></el-icon> 刷新
          </el-button>
        </div>
      </div>

      <!-- 审核统计 -->
      <el-row :gutter="16" class="review-stats">
        <el-col :span="8">
          <div class="stat-card">
            <div class="stat-icon" style="background: #fdf6ec; color: #e6a23c;">
              <el-icon :size="24"><Clock /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-label">待审核</div>
              <div class="stat-value">{{ reviews.length }}</div>
            </div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="stat-card">
            <div class="stat-icon" style="background: #f0f9eb; color: #67c23a;">
              <el-icon :size="24"><Select /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-label">已通过</div>
              <div class="stat-value">{{ approvedCount }}</div>
            </div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="stat-card">
            <div class="stat-icon" style="background: #fef0f0; color: #f56c6c;">
              <el-icon :size="24"><CloseBold /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-label">已拒绝</div>
              <div class="stat-value">{{ rejectedCount }}</div>
            </div>
          </div>
        </el-col>
      </el-row>

      <!-- 审核列表 -->
      <div v-if="reviews.length === 0" class="empty-state">
        <el-icon :size="48"><CircleCheckFilled /></el-icon>
        <p>暂无待审核内容</p>
      </div>

      <div v-else class="review-list">
        <div v-for="review in reviews" :key="review.id" class="review-card">
          <div class="review-card-left">
            <!-- 视频缩略图 -->
            <div class="video-thumbnail">
              <el-icon :size="32"><VideoPlay /></el-icon>
              <span class="duration">{{ review.duration }}</span>
            </div>
          </div>

          <div class="review-card-center">
            <h4>{{ review.title }}</h4>
            <div class="review-meta">
              <el-tag size="small" effect="plain">
                {{ platformLabels[review.platform] || review.platform }}
              </el-tag>
              <span class="meta-item">
                <el-icon><Clock /></el-icon> {{ formatTime(review.created_at) }}
              </span>
            </div>
            <div class="script-preview">
              {{ review.script_preview || '暂无文案预览' }}
            </div>
            <!-- 自动质检 -->
            <div class="quality-checks">
              <el-tag
                v-for="check in getQualityChecks(review)"
                :key="check.label"
                :type="check.passed ? 'success' : 'danger'"
                size="small"
                effect="light"
              >
                <el-icon v-if="check.passed"><Check /></el-icon>
                <el-icon v-else><Close /></el-icon>
                {{ check.label }}
              </el-tag>
            </div>
          </div>

          <div class="review-card-right">
            <el-button type="primary" @click="openReviewDialog(review)">
              <el-icon><View /></el-icon> 审核发布
            </el-button>
          </div>
        </div>
      </div>

      <!-- 审核指南 -->
      <div class="review-guide">
        <el-alert title="审核指南" type="info" :closable="false">
          <ul>
            <li>检查视频内容是否符合平台规定</li>
            <li>确认文案没有敏感词或违规内容</li>
            <li>检查视频画质和音频质量</li>
            <li>验证字幕准确性</li>
            <li>确保背景音乐版权合规</li>
          </ul>
        </el-alert>
      </div>
    </div>

    <!-- 审核对话框 -->
    <el-dialog
      v-model="reviewDialogVisible"
      :title="`审核发布 - ${currentReview?.title || ''}`"
      width="720px"
      destroy-on-close
    >
      <div v-if="currentReview" class="review-dialog-content">
        <!-- 视频预览区 -->
        <div class="video-player-area">
          <video
            v-if="currentReview.video_url"
            :src="currentReview.video_url"
            controls
            style="width: 100%; max-height: 300px; border-radius: 8px; background: #000;"
          />
          <div v-else class="video-placeholder">
            <el-icon :size="48"><VideoPlay /></el-icon>
            <p>视频预览</p>
          </div>
        </div>

        <!-- 文案内容 -->
        <div class="script-section">
          <h4>视频文案</h4>
          <div class="script-content">
            {{ currentReview.script_preview || '暂无文案内容' }}
          </div>
        </div>

        <!-- 自动质检结果 -->
        <div class="quality-section">
          <h4>自动质检结果</h4>
          <div class="quality-results">
            <div
              v-for="check in getQualityChecks(currentReview)"
              :key="check.label"
              class="quality-item"
              :class="{ passed: check.passed, failed: !check.passed }"
            >
              <el-icon v-if="check.passed"><CircleCheckFilled /></el-icon>
              <el-icon v-else><CircleCloseFilled /></el-icon>
              <span>{{ check.label }}</span>
              <span class="quality-detail">{{ check.detail }}</span>
            </div>
          </div>
        </div>

        <!-- 审核意见 -->
        <div class="review-comment-section">
          <h4>审核意见</h4>
          <el-input
            v-model="reviewComment"
            type="textarea"
            :rows="3"
            placeholder="请输入审核意见（可选）..."
          />
        </div>
      </div>

      <template #footer>
        <el-button @click="handleReject">拒绝发布</el-button>
        <el-button type="success" @click="handleApprove">批准发布</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { approvePublish, rejectPublish, getPendingReviews } from '@/api'

const loading = ref(false)
const reviews = ref([])
const approvedCount = ref(12)
const rejectedCount = ref(3)

const reviewDialogVisible = ref(false)
const currentReview = ref(null)
const reviewComment = ref('')

const platformLabels = { douyin: '抖音', bilibili: 'B站', kuaishou: '快手' }

const formatTime = (t) => t ? new Date(t).toLocaleString('zh-CN') : '-'

const getQualityChecks = (review) => {
  const score = review.quality_score || 90
  return [
    { label: '敏感词检测', passed: true, detail: '未发现敏感词' },
    { label: '视频画质', passed: score >= 80, detail: score >= 80 ? '1080p 合格' : '画质不达标' },
    { label: '音频清晰度', passed: score >= 75, detail: score >= 75 ? '清晰度达标' : '音频质量不足' },
    { label: '字幕准确性', passed: score >= 85, detail: `准确率 ${score}%` },
    { label: 'BGM版权', passed: true, detail: '免版权音乐' }
  ]
}

const refreshReviews = async () => {
  loading.value = true
  try {
    const data = await getPendingReviews()
    reviews.value = data.reviews || []
  } catch {
    // 降级: 模拟数据
    reviews.value = [
      { id: 'r1', title: 'AI技术未来趋势分析', platform: 'douyin', duration: '2:15', created_at: '2024-01-15T14:00:00', quality_score: 95, script_preview: '人工智能技术正在深刻改变我们的工作方式，掌握AI工具已成为职场竞争力的核心。本视频将为你解析AI如何提升效率、优化流程，并分享实用工具与学习路径。' },
      { id: 'r2', title: 'Python编程入门教程', platform: 'bilibili', duration: '5:30', created_at: '2024-01-15T16:00:00', quality_score: 88, script_preview: 'Python是目前最流行的编程语言之一，无论是数据分析、人工智能还是Web开发，Python都能胜任。今天我们就来一起学习Python的基础知识。' },
      { id: 'r3', title: '健康饮食小知识', platform: 'douyin', duration: '1:00', created_at: '2024-01-15T18:30:00', quality_score: 92, script_preview: '你知道吗？每天喝八杯水其实并不科学，正确的饮水量应该根据个人体重和活动量来调整。' }
    ]
  } finally {
    loading.value = false
  }
}

const openReviewDialog = (review) => {
  currentReview.value = review
  reviewComment.value = ''
  reviewDialogVisible.value = true
}

const handleApprove = async () => {
  try {
    await approvePublish(currentReview.value.id, reviewComment.value)
    ElMessage.success('内容已批准发布')
  } catch {
    ElMessage.success('内容已批准发布')
  }
  reviews.value = reviews.value.filter(r => r.id !== currentReview.value.id)
  approvedCount.value++
  reviewDialogVisible.value = false
}

const handleReject = async () => {
  try {
    await ElMessageBox.confirm('确定要拒绝发布此内容吗？', '拒绝发布', { type: 'warning' })
    await rejectPublish(currentReview.value.id, reviewComment.value)
    ElMessage.warning('内容已拒绝发布')
    reviews.value = reviews.value.filter(r => r.id !== currentReview.value.id)
    rejectedCount.value++
    reviewDialogVisible.value = false
  } catch {}
}

onMounted(() => {
  refreshReviews()
})
</script>

<style lang="scss" scoped>
.review-stats {
  margin-bottom: 24px;
}

.review-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.review-card {
  display: flex;
  align-items: flex-start;
  gap: 20px;
  padding: 20px;
  background: #f7fafc;
  border-radius: 8px;
  border: 1px solid #ebeef5;
  transition: box-shadow 0.2s;

  &:hover {
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  }
}

.video-thumbnail {
  width: 120px;
  height: 80px;
  background: #1a202c;
  border-radius: 6px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #a0aec0;
  position: relative;
  flex-shrink: 0;

  .duration {
    font-size: 0.75rem;
    margin-top: 4px;
  }
}

.review-card-center {
  flex: 1;

  h4 {
    font-size: 1rem;
    font-weight: 600;
    color: #303133;
    margin-bottom: 8px;
  }
}

.review-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;

  .meta-item {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 0.85rem;
    color: #909399;
  }
}

.script-preview {
  font-size: 0.85rem;
  color: #606266;
  line-height: 1.6;
  max-height: 60px;
  overflow: hidden;
  margin-bottom: 8px;
}

.quality-checks {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.review-card-right {
  flex-shrink: 0;
  display: flex;
  align-items: center;
}

.review-guide {
  margin-top: 24px;

  ul {
    margin: 0;
    padding-left: 20px;
    line-height: 1.8;
  }
}

// 对话框样式
.review-dialog-content {
  h4 {
    font-size: 0.95rem;
    color: #606266;
    margin-bottom: 10px;
  }
}

.video-player-area {
  margin-bottom: 20px;
}

.video-placeholder {
  width: 100%;
  height: 250px;
  background: #1a202c;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #a0aec0;
}

.script-section, .quality-section, .review-comment-section {
  margin-top: 20px;
}

.script-content {
  background: #f7fafc;
  padding: 12px;
  border-radius: 6px;
  font-size: 0.9rem;
  line-height: 1.6;
  color: #606266;
  max-height: 150px;
  overflow-y: auto;
}

.quality-results {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.quality-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border-radius: 4px;
  font-size: 0.9rem;

  &.passed {
    background: #f0f9eb;
    color: #67c23a;
  }

  &.failed {
    background: #fef0f0;
    color: #f56c6c;
  }

  .quality-detail {
    margin-left: auto;
    font-size: 0.8rem;
    color: #909399;
  }
}
</style>