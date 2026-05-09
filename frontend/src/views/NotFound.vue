<template>
  <div class="not-found-page">
    <div class="not-found-content">
      <h1>404</h1>
      <h2>页面不存在</h2>
      <p>你访问的页面不存在或已被移除</p>
      <el-button type="primary" size="large" @click="$router.push('/dashboard')">
        返回首页
      </el-button>
    </div>
  </div>
</template>

<script setup>
</script>

<style lang="scss" scoped>
.not-found-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
}

.not-found-content {
  text-align: center;

  h1 {
    font-size: 8rem;
    font-weight: 700;
    color: #409eff;
    line-height: 1;
    margin-bottom: 16px;
  }

  h2 {
    font-size: 1.5rem;
    color: #303133;
    margin-bottom: 8px;
  }

  p {
    color: #909399;
    margin-bottom: 32px;
  }
}
</style>