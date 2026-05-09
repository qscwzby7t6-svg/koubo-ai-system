import axios from 'axios'
import { ElMessage } from 'element-plus'

// 创建axios实例
const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器 - 添加认证token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// 响应拦截器 - 统一错误处理
apiClient.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const { response } = error
    if (response) {
      switch (response.status) {
        case 401:
          ElMessage.error('登录已过期，请重新登录')
          localStorage.removeItem('token')
          window.location.href = '/login'
          break
        case 403:
          ElMessage.error('没有权限执行此操作')
          break
        case 404:
          ElMessage.error('请求的资源不存在')
          break
        case 422:
          ElMessage.error('请求参数错误')
          break
        case 500:
          ElMessage.error('服务器内部错误，请稍后重试')
          break
        default:
          ElMessage.error(response.data?.detail || '请求失败')
      }
    } else {
      ElMessage.error('网络连接失败，请检查网络')
    }
    return Promise.reject(error)
  }
)

// ========== 任务相关 API ==========

/** 从视频提取文案 */
export function extractFromVideo(data) {
  return apiClient.post('/extract', data)
}

/** 文案仿写 */
export function rewriteScript(data) {
  return apiClient.post('/rewrite', data)
}

/** 生成视频 */
export function generateVideo(data) {
  return apiClient.post('/video', data)
}

/** 获取任务列表 */
export function getTasks(params) {
  return apiClient.get('/tasks', { params })
}

/** 获取任务详情 */
export function getTaskDetail(taskId) {
  return apiClient.get(`/tasks/${taskId}`)
}

/** 取消任务 */
export function cancelTask(taskId) {
  return apiClient.post(`/tasks/${taskId}/cancel`)
}

/** 删除任务 */
export function deleteTask(taskId) {
  return apiClient.delete(`/tasks/${taskId}`)
}

/** 批量创建任务 */
export function batchCreateTasks(data) {
  return apiClient.post('/batch', data)
}

// ========== 发布审核相关 API ==========

/** 获取待审核列表 */
export function getPendingReviews(params) {
  return apiClient.get('/publish/pending', { params })
}

/** 审核发布内容 */
export function reviewPublish(reviewId, data) {
  return apiClient.post(`/publish/review/${reviewId}`, data)
}

/** 批准发布 */
export function approvePublish(reviewId, comment) {
  return reviewPublish(reviewId, { action: 'approve', comment })
}

/** 拒绝发布 */
export function rejectPublish(reviewId, comment) {
  return reviewPublish(reviewId, { action: 'reject', comment })
}

// ========== 系统相关 API ==========

/** 健康检查 */
export function healthCheck() {
  return apiClient.get('/health')
}

/** 获取系统配置 */
export function getSettings() {
  return apiClient.get('/settings')
}

/** 更新系统配置 */
export function updateSettings(data) {
  return apiClient.put('/settings', data)
}

// ========== 认证相关 API ==========

/** 登录 */
export function login(credentials) {
  return apiClient.post('/auth/login', credentials)
}

/** 退出登录 */
export function logout() {
  return apiClient.post('/auth/logout')
}

export default apiClient