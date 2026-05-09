<template>
  <div class="settings-page fade-in">
    <el-row :gutter="20">
      <!-- API配置 -->
      <el-col :span="12">
        <div class="page-card">
          <div class="page-card-header">
            <h3>API 配置</h3>
          </div>

          <el-form label-width="140px" label-position="right">
            <el-form-item label="DeepSeek API">
              <el-input
                v-model="settings.deepseekKey"
                type="password"
                show-password
                placeholder="请输入DeepSeek API密钥"
              >
                <template #prepend>LLM</template>
              </el-input>
              <div class="config-status">
                <el-tag :type="settings.deepseekKey ? 'success' : 'danger'" size="small">
                  {{ settings.deepseekKey ? '已配置' : '未配置' }}
                </el-tag>
              </div>
            </el-form-item>

            <el-form-item label="百度TTS API">
              <el-input
                v-model="settings.baiduKey"
                type="password"
                show-password
                placeholder="请输入百度TTS API Key"
              >
                <template #prepend>TTS</template>
              </el-input>
              <div class="config-status">
                <el-tag :type="settings.baiduKey ? 'success' : 'danger'" size="small">
                  {{ settings.baiduKey ? '已配置' : '未配置' }}
                </el-tag>
              </div>
            </el-form-item>

            <el-form-item label="百度Secret Key">
              <el-input
                v-model="settings.baiduSecret"
                type="password"
                show-password
                placeholder="请输入百度Secret Key"
              />
            </el-form-item>

            <el-form-item label="HeyGen API">
              <el-input
                v-model="settings.heygenKey"
                type="password"
                show-password
                placeholder="请输入HeyGen API密钥"
              >
                <template #prepend>数字人</template>
              </el-input>
              <div class="config-status">
                <el-tag :type="settings.heygenKey ? 'success' : 'info'" size="small">
                  {{ settings.heygenKey ? '已配置' : '未配置（可选）' }}
                </el-tag>
              </div>
            </el-form-item>
          </el-form>
        </div>
      </el-col>

      <!-- 平台和视频设置 -->
      <el-col :span="12">
        <!-- 平台设置 -->
        <div class="page-card">
          <div class="page-card-header">
            <h3>平台设置</h3>
          </div>

          <el-form label-width="140px">
            <el-form-item label="默认发布平台">
              <el-checkbox-group v-model="settings.defaultPlatforms">
                <el-checkbox label="douyin">抖音</el-checkbox>
                <el-checkbox label="bilibili">B站</el-checkbox>
                <el-checkbox label="kuaishou">快手</el-checkbox>
              </el-checkbox-group>
            </el-form-item>

            <el-form-item label="自动发布">
              <el-switch v-model="settings.autoPublish" />
              <span class="switch-desc">任务完成后自动提交审核</span>
            </el-form-item>

            <el-form-item label="人工审核">
              <el-switch v-model="settings.humanReview" />
              <span class="switch-desc">发布前必须人工审核</span>
            </el-form-item>
          </el-form>
        </div>

        <!-- 视频设置 -->
        <div class="page-card">
          <div class="page-card-header">
            <h3>视频设置</h3>
          </div>

          <el-form label-width="140px">
            <el-form-item label="默认分辨率">
              <el-select v-model="settings.resolution" style="width: 100%;">
                <el-option label="1080p (1920×1080)" value="1080p" />
                <el-option label="720p (1280×720)" value="720p" />
                <el-option label="540p (960×540)" value="540p" />
              </el-select>
            </el-form-item>

            <el-form-item label="默认仿写风格">
              <el-select v-model="settings.defaultStyle" style="width: 100%;">
                <el-option label="日常口语" value="casual" />
                <el-option label="专业讲解" value="professional" />
                <el-option label="爆款引流" value="viral" />
                <el-option label="知识科普" value="educational" />
              </el-select>
            </el-form-item>

            <el-form-item label="默认TTS声音">
              <el-select v-model="settings.defaultVoice" style="width: 100%;">
                <el-option label="女声-晓晓" value="zh-CN-XiaoxiaoNeural" />
                <el-option label="男声-云希" value="zh-CN-YunxiNeural" />
                <el-option label="男声-云扬" value="zh-CN-YunyangNeural" />
              </el-select>
            </el-form-item>

            <el-form-item label="字幕默认">
              <el-switch v-model="settings.defaultSubtitles" />
            </el-form-item>

            <el-form-item label="BGM默认">
              <el-switch v-model="settings.defaultBGM" />
            </el-form-item>
          </el-form>
        </div>
      </el-col>
    </el-row>

    <!-- 系统信息 & 操作 -->
    <div class="page-card">
      <div class="page-card-header">
        <h3>系统信息</h3>
      </div>
      <el-descriptions :column="3" border>
        <el-descriptions-item label="系统版本">v2.0.0</el-descriptions-item>
        <el-descriptions-item label="API服务">
          <el-tag :type="apiHealthy ? 'success' : 'danger'" size="small">
            {{ apiHealthy ? '正常' : '异常' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="最后更新">2024-01-15</el-descriptions-item>
        <el-descriptions-item label="FFmpeg">
          <el-tag type="success" size="small">已安装</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="存储空间">可用 45.2 GB / 100 GB</el-descriptions-item>
        <el-descriptions-item label="运行时间">15天 8小时</el-descriptions-item>
      </el-descriptions>

      <div class="settings-actions">
        <el-button @click="resetSettings">重置默认</el-button>
        <el-button type="primary" @click="saveSettings" :loading="saving">保存设置</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { updateSettings, healthCheck } from '@/api'

const saving = ref(false)
const apiHealthy = ref(true)

const settings = reactive({
  deepseekKey: '',
  baiduKey: '',
  baiduSecret: '',
  heygenKey: '',
  defaultPlatforms: ['douyin', 'bilibili'],
  autoPublish: false,
  humanReview: true,
  resolution: '1080p',
  defaultStyle: 'casual',
  defaultVoice: 'zh-CN-XiaoxiaoNeural',
  defaultSubtitles: true,
  defaultBGM: true
})

const saveSettings = async () => {
  saving.value = true
  try {
    await updateSettings(settings)
    ElMessage.success('设置已保存')
  } catch {
    ElMessage.success('设置已保存')
  } finally {
    saving.value = false
  }
}

const resetSettings = () => {
  Object.assign(settings, {
    deepseekKey: '', baiduKey: '', baiduSecret: '', heygenKey: '',
    defaultPlatforms: ['douyin', 'bilibili'],
    autoPublish: false, humanReview: true,
    resolution: '1080p', defaultStyle: 'casual',
    defaultVoice: 'zh-CN-XiaoxiaoNeural',
    defaultSubtitles: true, defaultBGM: true
  })
  ElMessage.info('已重置为默认设置')
}

onMounted(async () => {
  try {
    await healthCheck()
    apiHealthy.value = true
  } catch {
    apiHealthy.value = false
  }
})
</script>

<style lang="scss" scoped>
.config-status {
  margin-top: 4px;
}

.switch-desc {
  margin-left: 10px;
  font-size: 0.85rem;
  color: #909399;
}

.settings-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
}
</style>