<template>
  <div class="login-page">
    <div class="login-container">
      <div class="login-left">
        <div class="brand">
          <el-icon :size="48" color="#409EFF"><VideoCamera /></el-icon>
          <h1>AI口播智能体</h1>
          <p>商业管理系统 v2.0</p>
        </div>
        <div class="features">
          <div class="feature-item">
            <el-icon :size="20"><VideoCamera /></el-icon>
            <span>一键提取视频文案</span>
          </div>
          <div class="feature-item">
            <el-icon :size="20"><EditPen /></el-icon>
            <span>智能语义仿写引擎</span>
          </div>
          <div class="feature-item">
            <el-icon :size="20"><Film /></el-icon>
            <span>自动化视频合成</span>
          </div>
          <div class="feature-item">
            <el-icon :size="20"><Check /></el-icon>
            <span>半自动平台发布</span>
          </div>
        </div>
      </div>

      <div class="login-right">
        <div class="login-form-wrapper">
          <h2>欢迎回来</h2>
          <p class="login-subtitle">请登录你的账号</p>

          <el-form
            ref="loginFormRef"
            :model="loginForm"
            :rules="loginRules"
            size="large"
          >
            <el-form-item prop="username">
              <el-input
                v-model="loginForm.username"
                placeholder="用户名"
                prefix-icon="User"
              />
            </el-form-item>

            <el-form-item prop="password">
              <el-input
                v-model="loginForm.password"
                type="password"
                placeholder="密码"
                prefix-icon="Lock"
                show-password
                @keyup.enter="handleLogin"
              />
            </el-form-item>

            <el-form-item>
              <div class="login-options">
                <el-checkbox v-model="loginForm.remember">记住我</el-checkbox>
              </div>
            </el-form-item>

            <el-form-item>
              <el-button
                type="primary"
                style="width: 100%;"
                @click="handleLogin"
                :loading="loading"
              >
                登录
              </el-button>
            </el-form-item>
          </el-form>

          <div class="login-footer">
            <p>默认账号: admin / admin123</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { login } from '@/api'

const router = useRouter()
const loginFormRef = ref(null)
const loading = ref(false)

const loginForm = reactive({
  username: '',
  password: '',
  remember: false
})

const loginRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const handleLogin = async () => {
  if (loginFormRef.value) {
    try {
      await loginFormRef.value.validate()
    } catch {
      return
    }
  }

  loading.value = true
  try {
    // 尝试API登录
    const data = await login({
      username: loginForm.username,
      password: loginForm.password
    })
    if (data.token) {
      localStorage.setItem('token', data.token)
    }
    router.push('/dashboard')
  } catch {
    // 降级: 简单验证
    if (loginForm.username === 'admin' && loginForm.password === 'admin123') {
      localStorage.setItem('token', 'demo-token-' + Date.now())
      ElMessage.success('登录成功')
      router.push('/dashboard')
    } else {
      ElMessage.error('用户名或密码错误')
    }
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss" scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-container {
  display: flex;
  width: 900px;
  max-width: 95%;
  background: #fff;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
}

.login-left {
  width: 400px;
  background: linear-gradient(135deg, #1a202c 0%, #2d3748 100%);
  color: #fff;
  padding: 60px 40px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.brand {
  text-align: center;
  margin-bottom: 50px;

  h1 {
    font-size: 1.8rem;
    margin-top: 16px;
    font-weight: 600;
  }

  p {
    color: #a0aec0;
    margin-top: 8px;
    font-size: 0.9rem;
  }
}

.features {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 0.95rem;
  color: #cbd5e0;

  .el-icon {
    color: #4299e1;
  }
}

.login-right {
  flex: 1;
  padding: 60px 50px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.login-form-wrapper {
  width: 100%;
  max-width: 340px;

  h2 {
    font-size: 1.6rem;
    font-weight: 600;
    color: #303133;
    margin-bottom: 8px;
  }

  .login-subtitle {
    color: #909399;
    margin-bottom: 32px;
  }
}

.login-options {
  display: flex;
  justify-content: space-between;
  width: 100%;
}

.login-footer {
  text-align: center;
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;

  p {
    font-size: 0.8rem;
    color: #c0c4cc;
  }
}
</style>