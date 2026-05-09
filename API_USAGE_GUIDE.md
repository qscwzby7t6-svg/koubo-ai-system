# AI口播智能体商业系统 - API使用指南

## 🌐 API基础信息
- **基础URL**: http://localhost:8000
- **版本**: 2.0.0
- **认证方式**: Bearer Token

## 🔑 认证流程
1. **获取Token**:
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

2. **使用Token**:
```bash
curl http://localhost:8000/api/v1/tasks \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## 🛠️ 核心API端点

### 1. 健康检查
```bash
curl http://localhost:8000/health
```

### 2. 文案提取（创建任务）
```bash
curl -X POST http://localhost:8000/api/v1/extract \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "url": "https://www.douyin.com/video/1234567890",
    "style": "casual",
    "auto_rewrite": true
  }'
```

### 3. 语义仿写
```bash
curl -X POST http://localhost:8000/api/v1/rewrite \
  -H "Content-Type: application/json" \
  -d '{
    "script": "这里是原始文案...",
    "style": "professional"
  }'
```

### 4. 语音合成
```bash
curl -X POST http://localhost:8000/api/v1/tts \
  -H "Content-Type: application/json" \
  -d '{
    "text": "需要合成的文本内容",
    "voice": "zh-CN-XiaoxiaoNeural"
  }'
```

### 5. 视频生成
```bash
curl -X POST http://localhost:8000/api/v1/video \
  -H "Content-Type: application/json" \
  -d '{
    "script": "完整的口播文案",
    "style": "casual",
    "voice": "zh-CN-XiaoxiaoNeural",
    "bgm_enabled": true,
    "subtitle_enabled": true
  }'
```

## 📊 任务管理

### 获取任务列表
```bash
curl http://localhost:8000/api/v1/tasks \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 获取任务详情
```bash
curl http://localhost:8000/api/v1/tasks/{task_id} \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 🎨 前端界面

### 访问前端
1. 打开浏览器访问: `file:///workspace/koubo-ai/frontend/index.html`
2. 或通过API服务访问静态文件

### 主要页面
- **仪表板**: 系统概览和统计
- **任务管理**: 查看和管理任务
- **创建任务**: 开始新的口播视频任务
- **发布审核**: 审核和发布完成的视频
- **系统设置**: 配置API密钥和系统设置

## 🔧 故障排除

### 1. API服务未响应
```bash
# 检查服务状态
ps aux | grep "python main_commercial.py"

# 重启服务
cd /workspace/koubo-ai
python main_commercial.py api --host 0.0.0.0 --port 8000
```

### 2. 认证失败
- 确保使用正确的用户名/密码: admin/admin123
- 检查Token是否过期（当前实现中Token长期有效）

### 3. 任务创建失败
- 检查视频URL格式是否正确
- 确认API密钥已正确配置在.env文件中
- 查看API日志获取详细信息

## 📁 文件结构
```
/workspace/koubo-ai/
├── .env                    # 环境变量配置
├── main_commercial.py     # 主入口程序
├── src/                   # 源代码
├── frontend/              # 前端文件
├── outputs/               # 输出文件
├── logs/                  # 系统日志
├── assets/                # 素材库
└── config/                # 配置文件
```

## 🔐 安全提醒
1. **保护API密钥**: 不要将.env文件提交到版本控制
2. **生产环境**: 配置HTTPS和更严格的认证
3. **访问控制**: 根据实际需求调整用户权限

## 📞 技术支持
- 查看系统日志: `tail -f logs/api.log`
- 检查服务健康: `curl http://localhost:8000/health`
- 测试连通性: `curl http://localhost:8000/`
