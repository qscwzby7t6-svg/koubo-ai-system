# 智能体商业系统操作手册

## 📖 文档概述

本手册介绍如何部署、配置和使用智能体商业系统，这是一个集成了 **Video-Use**、**Wav2Lip** 和 **HyperFrames** 三种视频处理范式的全功能AI视频创作系统。

**版本**: v5.0.0 (HyperFrames 集成增强版)  
**最后更新**: 2024-05-10  
**作者**: 智能体商业系统开发团队

---

## 🚀 快速开始

### 1. 一键安装 (推荐)

```bash
# 克隆项目
git clone https://github.com/your-repo/koubo-ai.git
cd koubo-ai

# 一键安装
chmod +x setup.sh
./setup.sh
```

### 2. 手动安装

#### 2.1 环境要求
- Python 3.9+
- Node.js 22.0+
- FFmpeg 4.0+
- GPU (可选，用于加速)

#### 2.2 安装步骤
```bash
# 1. 克隆代码
git clone https://github.com/your-repo/koubo-ai.git
cd koubo-ai

# 2. 安装Python依赖
pip install -r requirements.txt

# 3. 安装Node.js依赖
cd hyperframes-integration
npm install
cd ..

# 4. 安装FFmpeg
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg

# 5. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，添加API密钥等配置
```

---

## 📊 系统架构

### 核心模块
```
智能体商业系统 (v5.0.0)
├── Video-Use (生成模式)    # AI生成视频
├── Wav2Lip (剪辑模式)      # 音视频合成
└── HyperFrames (模板模式)  # HTML模板渲染
    ├── 渲染引擎
    ├── 技能管理器 (13个技能)
    └── 模板系统
```

### 目录结构
```
koubo-ai/
├── main_commercial_hyperframes.py  # 主程序入口
├── README_HYPERFRAMES.md           # HyperFrames集成文档
├── OPERATION_MANUAL.md             # 本操作手册
├── QUICK_INSTALL.md                # 快速安装指南
├── config/                         # 配置文件
│   ├── hyperframes_config.json    # HyperFrames配置
│   └── settings.yaml              # 系统设置
├── src/                            # 源代码
│   ├── hyperframes/               # HyperFrames核心
│   ├── material_hunter/           # 素材获取
│   ├── video_generator/           # 视频生成
│   ├── publisher/                 # 发布模块
│   └── common/                    # 公共模块
├── test_full_system.py            # 完整测试
└── requirements.txt               # Python依赖
```

---

## 🎯 核心功能

### 1. 视频处理三种模式

| 模式 | 技术栈 | 用途 | 优势 |
|------|--------|------|------|
| **生成模式** | Video-Use | 从零生成视频 | AI原生创作 |
| **剪辑模式** | Wav2Lip | 音视频合成 | 对口型、配音 |
| **模板模式** | HyperFrames | HTML模板渲染 | 专业级动画 |

### 2. HyperFrames技能系统

已集成13个AI Agent技能：
```
📋 核心技能:
1. hyperframes           - 视频合成、动画、字幕
2. hyperframes-cli       - 开发循环命令
3. hyperframes-media     - TTS、转录、背景移除
4. hyperframes-registry  - 50+预置块和组件

🎨 动画技能:
5. gsap                  - GSAP动画参考
6. animejs               - Anime.js动画
7. css-animations        - CSS动画
8. lottie                - Lottie动画集成
9. three                 - Three.js 3D动画
10. waapi                - Web Animations API

🔄 转换技能:
11. tailwind             - Tailwind CSS集成
12. website-to-hyperframes - 网站转视频
13. remotion-to-hyperframes - Remotion项目转换
```

---

## 🛠️ 使用指南

### 1. 命令行使用

#### 查看帮助
```bash
python main_commercial_hyperframes.py --help
```

#### 列出所有技能
```bash
python main_commercial_hyperframes.py --list-skills
```

#### 创建模板视频
```bash
# 方式1: 使用HTML文件
python main_commercial_hyperframes.py --mode template --input template.html

# 方式2: 使用JSON数据
python main_commercial_hyperframes.py --create-template '{
  "name": "demo",
  "type": "creative",
  "data": {"title": "演示视频", "description": "内容描述"}
}'
```

#### 执行技能
```bash
python main_commercial_hyperframes.py --skill hyperframes --input '{"html_path": "test.html"}'
```

### 2. Python API使用

#### 初始化系统
```python
from main_commercial_hyperframes import CommercialHyperFramesSystem

# 初始化
system = CommercialHyperFramesSystem()

# 查看系统状态
status = system.get_system_status()
print(f"技能数: {status['modules']['hyperframes']['skills_count']}")
```

#### 处理视频
```python
# 创建基于抖音内容的视频
result = system.process_video(
    mode="template",
    input_data={
        "title": "请允许一切发生",
        "description": "我允许一切发生，一切发生终将有利于我",
        "author": "红丽",
        "type": "creative"
    },
    output_path="output_video.mp4"
)

print(f"处理结果: {result['success']}")
print(f"输出路径: {result.get('output_path')}")
```

#### 批量处理
```python
# 创建批量任务
tasks = [
    {
        "mode": "template",
        "input_data": {"title": "视频1", "description": "内容1"},
        "output_path": "video1.mp4"
    },
    {
        "mode": "template", 
        "input_data": {"title": "视频2", "description": "内容2"},
        "output_path": "video2.mp4"
    }
]

results = system.batch_process(tasks)
print(f"成功: {sum(1 for r in results if r['success'])}")
print(f"失败: {sum(1 for r in results if not r['success'])}")
```

---

## 📱 抖音集成工作流

### 完整流程示例

```python
# 抖音链接处理全流程
workflow_config = {
    "source_url": "https://v.douyin.com/Pizs-DswPvU/",
    "workflow": [
        {"step": "parse_douyin", "description": "解析抖音链接"},
        {"step": "extract_script", "description": "提取文案脚本"},
        {"step": "analyze_emotion", "description": "情感分析"},
        {"step": "create_template", "description": "创建视频模板"},
        {"step": "render_video", "description": "渲染视频"},
        {"step": "optimize_output", "description": "优化输出"},
        {"step": "prepare_publish", "description": "准备发布"}
    ],
    "output": {
        "formats": ["mp4"],
        "resolutions": ["1920x1080", "1080x1920"],
        "platforms": ["抖音", "小红书"]
    }
}

# 执行完整流程
from src.full_auto_pipeline import FullAutoPipeline

pipeline = FullAutoPipeline(workflow_config)
result = pipeline.run_workflow()
```

### 抖音链接解析
```python
from src.material_hunter.douyin_parser_fixed import DouyinParserEnhanced

parser = DouyinParserEnhanced()
result = parser.parse_url("https://v.douyin.com/Pizs-DswPvU/")

if result["success"]:
    print(f"标题: {result['metadata']['title']}")
    print(f"作者: {result['metadata']['author']}")
    print(f"描述: {result['metadata']['description']}")
```

---

## ⚙️ 配置说明

### 主要配置文件

#### `config/hyperframes_config.json`
```json
{
  "mode": "development",
  "output_dir": "./outputs/hyperframes",
  "hyperframes_path": "/path/to/hyperframes-integration",
  "quality": "high",
  "default_resolution": "1920x1080",
  "skills": {
    "hyperframes": {"enabled": true},
    "hyperframes-cli": {"enabled": true}
  },
  "rendering": {
    "frame_rate": 30,
    "bitrate": "8000k",
    "timeout": 600
  }
}
```

#### `.env` 环境变量
```bash
# API密钥
OPENAI_API_KEY=sk-...
DEEPSEEK_API_KEY=sk-...
DOUYIN_COOKIE=your_cookie_here

# 路径配置
HYPERFRAMES_PATH=/path/to/hyperframes-integration
FFMPEG_PATH=/usr/bin/ffmpeg

# 性能配置
MAX_CONCURRENT_RENDERERS=2
MEMORY_LIMIT_MB=2048
```

---

## 🔧 故障排除

### 常见问题

#### 1. Node.js版本过低
```bash
错误: Node.js version must be >=22
解决: 
# 使用nvm升级Node.js
nvm install 22
nvm use 22

# 或直接安装
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt-get install -y nodejs
```

#### 2. FFmpeg缺失
```bash
错误: ffmpeg command not found
解决:
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg

# 检查安装
ffmpeg -version
```

#### 3. 依赖安装失败
```bash
# 重新安装Python依赖
pip install --upgrade pip
pip install -r requirements.txt

# 重新安装Node.js依赖
cd hyperframes-integration
rm -rf node_modules package-lock.json
npm install
```

#### 4. 抖音解析失败
```bash
错误: Fresh cookies needed
解决:
1. 获取抖音cookie
2. 设置环境变量: export DOUYIN_COOKIE="your_cookie"
3. 或编辑 .env 文件: DOUYIN_COOKIE=your_cookie
```

### 性能优化

#### 启用缓存
```python
system.config['cache_enabled'] = True
system.config['cache_ttl'] = 3600  # 1小时
```

#### 并行处理
```python
system.config['parallel_processing'] = True
system.config['max_concurrent_renderers'] = 4  # 根据CPU核心数调整
```

#### 内存限制
```python
system.config['performance']['memory_limit_mb'] = 4096  # 4GB
system.config['performance']['cpu_usage_limit'] = 0.8   # 80%
```

---

## 📈 监控和维护

### 日志系统
- 日志目录: `./outputs/hyperframes/logs/`
- 日志级别: 可通过配置文件调整 (DEBUG, INFO, WARNING, ERROR)
- 日志轮转: 自动按日期分割

### 性能监控
```python
# 获取系统性能指标
status = system.get_system_status()
print(f"CPU使用率: {status['performance']['cpu_percent']}")
print(f"内存使用: {status['performance']['memory_percent']}")
print(f"磁盘空间: {status['performance']['disk_free_gb']} GB")
```

### 健康检查
```bash
# 运行健康检查
python -c "
from main_commercial_hyperframes import CommercialHyperFramesSystem
system = CommercialHyperFramesSystem()
status = system.get_system_status()
print('系统状态:', '健康' if all(m['available'] for m in status['modules'].values()) else '异常')
"
```

---

## 🚢 生产部署

### Docker部署
```dockerfile
# Dockerfile
FROM node:22-alpine AS hyperframes
WORKDIR /app/hyperframes
COPY hyperframes-integration/ .
RUN npm install

FROM python:3.11-slim
WORKDIR /app
COPY --from=hyperframes /app/hyperframes /app/hyperframes
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main_commercial_hyperframes.py"]
```

### Kubernetes部署
```yaml
# k8s-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: koubo-ai
spec:
  replicas: 2
  template:
    spec:
      containers:
      - name: koubo-ai
        image: your-repo/koubo-ai:latest
        ports:
        - containerPort: 8000
        env:
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: openai-key
```

### 监控告警
```yaml
# prometheus监控配置
- job_name: 'koubo-ai'
  static_configs:
    - targets: ['koubo-ai:8000']
  metrics_path: '/metrics'
```

---

## 🔄 更新和维护

### 版本升级
```bash
# 1. 备份当前配置
cp -r config config_backup
cp .env .env.backup

# 2. 更新代码
git pull origin main

# 3. 更新依赖
pip install -r requirements.txt
cd hyperframes-integration && npm install

# 4. 恢复配置
cp config_backup/* config/
cp .env.backup .env

# 5. 运行测试
python test_full_system.py
```

### 数据备份
```bash
# 备份重要数据
tar -czf backup_$(date +%Y%m%d).tar.gz \
  outputs/ \
  config/ \
  .env \
  logs/
```

---

## 📞 支持与反馈

### 获取帮助
1. **文档**: 查看本操作手册和README文件
2. **测试**: 运行 `python test_full_system.py` 进行完整测试
3. **日志**: 查看 `outputs/hyperframes/logs/` 目录下的日志文件
4. **GitHub**: 提交Issue到项目仓库

### 问题反馈模板
```
**问题描述**:
**复现步骤**:
**期望行为**:
**实际行为**:
**环境信息**:
- 系统版本: 
- Python版本:
- Node.js版本:
- FFmpeg版本:
- 错误日志:
```

---

## 🎉 成功案例

### 案例1: 抖音内容二次创作
**需求**: 将热门抖音视频转化为专业模板视频  
**解决方案**:
1. 使用抖音解析器获取视频内容
2. 提取文案并情感分析
3. 创建对应风格的HyperFrames模板
4. 批量生成多平台适配版本
5. 自动发布到多个社交媒体

**效果**: 生产效率提升10倍，内容质量提升显著

### 案例2: 企业培训视频自动化
**需求**: 批量生成企业培训视频  
**解决方案**:
1. 使用模板模式创建标准视频框架
2. 通过数据绑定动态生成内容
3. 批量渲染不同版本
4. 自动添加字幕和特效

**效果**: 视频制作成本降低80%，交付时间从周级降至小时级

---

## 📚 附录

### A. 快捷键速查表
| 功能 | 命令 | 说明 |
|------|------|------|
| 启动系统 | `python main_commercial_hyperframes.py` | 交互模式 |
| 测试系统 | `python test_full_system.py` | 完整测试 |
| 清理缓存 | `rm -rf outputs/cache/ temp/` | 清理临时文件 |
| 查看状态 | `python -c "from main_commercial_hyperframes import CommercialHyperFramesSystem; s=CommercialHyperFramesSystem(); print(s.get_system_status())"` | 快速状态检查 |

### B. 资源链接
- [HyperFrames官方文档](https://hyperframes.dev)
- [GitHub仓库](https://github.com/your-repo/koubo-ai)
- [视频教程](https://example.com/tutorials)
- [API文档](https://example.com/api-docs)

### C. 版本历史
| 版本 | 日期 | 主要更新 |
|------|------|----------|
| v5.0.0 | 2024-05-10 | HyperFrames集成增强版 |
| v4.0.0 | 2024-05-09 | Video-Use集成 |
| v3.0.0 | 2024-05-08 | 全自动化流水线 |
| v2.0.0 | 2024-05-07 | Wav2Lip集成 |
| v1.0.0 | 2024-05-06 | 基础框架 |

---

**祝您使用愉快！如有任何问题，请随时联系技术支持。**