import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import {
  getTasks,
  getTaskDetail,
  cancelTask as apiCancelTask,
  deleteTask as apiDeleteTask,
  getPendingReviews
} from '@/api'

export const useTaskStore = defineStore('task', () => {
  // 状态
  const tasks = ref([])
  const currentTask = ref(null)
  const pendingReviews = ref([])
  const loading = ref(false)
  const error = ref(null)
  const pagination = ref({
    page: 1,
    pageSize: 20,
    total: 0
  })

  // 筛选条件
  const filters = ref({
    status: '',
    type: '',
    keyword: ''
  })

  // 计算属性
  const pendingCount = computed(() =>
    tasks.value.filter(t => t.status === 'pending').length
  )

  const processingCount = computed(() =>
    tasks.value.filter(t => t.status === 'processing').length
  )

  const completedCount = computed(() =>
    tasks.value.filter(t => t.status === 'completed').length
  )

  const failedCount = computed(() =>
    tasks.value.filter(t => t.status === 'failed').length
  )

  const totalTasks = computed(() => tasks.value.length)

  const filteredTasks = computed(() => {
    let result = tasks.value

    if (filters.value.status) {
      result = result.filter(t => t.status === filters.value.status)
    }

    if (filters.value.type) {
      result = result.filter(t => t.type === filters.value.type)
    }

    if (filters.value.keyword) {
      const kw = filters.value.keyword.toLowerCase()
      result = result.filter(t =>
        t.title?.toLowerCase().includes(kw) ||
        t.task_id?.toLowerCase().includes(kw)
      )
    }

    return result
  })

  // 方法
  async function fetchTasks() {
    loading.value = true
    error.value = null
    try {
      const data = await getTasks({
        page: pagination.value.page,
        page_size: pagination.value.pageSize,
        status: filters.value.status || undefined,
        type: filters.value.type || undefined
      })
      tasks.value = data.tasks || []
      pagination.value.total = data.total || tasks.value.length
    } catch (err) {
      error.value = err.message
      // 使用模拟数据作为降级
      tasks.value = getMockTasks()
    } finally {
      loading.value = false
    }
  }

  async function fetchTaskDetail(taskId) {
    loading.value = true
    try {
      const data = await getTaskDetail(taskId)
      currentTask.value = data
      return data
    } catch (err) {
      error.value = err.message
      return null
    } finally {
      loading.value = false
    }
  }

  async function cancelTask(taskId) {
    try {
      await apiCancelTask(taskId)
      const task = tasks.value.find(t => t.task_id === taskId)
      if (task) task.status = 'cancelled'
    } catch (err) {
      error.value = err.message
    }
  }

  async function removeTask(taskId) {
    try {
      await apiDeleteTask(taskId)
      tasks.value = tasks.value.filter(t => t.task_id !== taskId)
    } catch (err) {
      error.value = err.message
    }
  }

  async function fetchPendingReviews() {
    try {
      const data = await getPendingReviews()
      pendingReviews.value = data.reviews || []
    } catch (err) {
      pendingReviews.value = getMockReviews()
    }
  }

  function setFilter(key, value) {
    filters.value[key] = value
  }

  function resetFilters() {
    filters.value = { status: '', type: '', keyword: '' }
  }

  function setPage(page) {
    pagination.value.page = page
    fetchTasks()
  }

  return {
    // 状态
    tasks,
    currentTask,
    pendingReviews,
    loading,
    error,
    pagination,
    filters,
    // 计算属性
    pendingCount,
    processingCount,
    completedCount,
    failedCount,
    totalTasks,
    filteredTasks,
    // 方法
    fetchTasks,
    fetchTaskDetail,
    cancelTask,
    removeTask,
    fetchPendingReviews,
    setFilter,
    resetFilters,
    setPage
  }
})

// 模拟数据 - 用于API不可用时的降级展示
function getMockTasks() {
  return [
    {
      task_id: 'task_001',
      title: '从抖音视频提取文案 - AI技术解析',
      type: 'extract',
      status: 'completed',
      progress: 100,
      created_at: '2024-01-15 14:30:00',
      updated_at: '2024-01-15 14:35:00',
      result: { script: '人工智能正在改变我们的生活方式...', platform: 'douyin' }
    },
    {
      task_id: 'task_002',
      title: '科技类文案仿写 - 深度学习入门',
      type: 'rewrite',
      status: 'processing',
      progress: 65,
      created_at: '2024-01-15 15:45:00',
      updated_at: '2024-01-15 15:50:00'
    },
    {
      task_id: 'task_003',
      title: '生成健身教程口播视频',
      type: 'video',
      status: 'pending',
      progress: 0,
      created_at: '2024-01-15 16:20:00',
      updated_at: '2024-01-15 16:20:00'
    },
    {
      task_id: 'task_004',
      title: '批量处理10个短视频',
      type: 'batch',
      status: 'failed',
      progress: 30,
      created_at: '2024-01-15 17:10:00',
      updated_at: '2024-01-15 17:25:00',
      error: '下载失败: 网络超时'
    },
    {
      task_id: 'task_005',
      title: '美食类文案仿写 - 家常菜教学',
      type: 'rewrite',
      status: 'completed',
      progress: 100,
      created_at: '2024-01-14 10:00:00',
      updated_at: '2024-01-14 10:05:00'
    },
    {
      task_id: 'task_006',
      title: '从B站提取编程教程文案',
      type: 'extract',
      status: 'processing',
      progress: 40,
      created_at: '2024-01-15 18:00:00',
      updated_at: '2024-01-15 18:05:00'
    }
  ]
}

function getMockReviews() {
  return [
    {
      id: 'review_001',
      title: 'AI技术未来趋势分析',
      platform: 'douyin',
      duration: '2:15',
      created_at: '2024-01-15 14:00:00',
      quality_score: 95,
      script_preview: '人工智能技术正在深刻改变我们的工作方式...',
      video_url: '/static/videos/sample1.mp4'
    },
    {
      id: 'review_002',
      title: 'Python编程入门教程',
      platform: 'bilibili',
      duration: '5:30',
      created_at: '2024-01-15 16:00:00',
      quality_score: 88,
      script_preview: 'Python是目前最流行的编程语言之一...',
      video_url: '/static/videos/sample2.mp4'
    },
    {
      id: 'review_003',
      title: '健康饮食小知识',
      platform: 'douyin',
      duration: '1:00',
      created_at: '2024-01-15 18:30:00',
      quality_score: 92,
      script_preview: '你知道吗？每天喝八杯水其实并不科学...',
      video_url: '/static/videos/sample3.mp4'
    }
  ]
}