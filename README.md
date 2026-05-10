# 智能体商业系统 - HyperFrames集成增强版

## 🎯 项目概述

一个完整的智能体商业系统，集成了三种视频处理范式：
1. **生成模式** (Video-Use): AI生成视频，从零创建内容
2. **剪辑模式** (Wav2Lip): 音视频合成，对口型等后处理
3. **模板模式** (HyperFrames): HTML模板渲染，专业视频制作

### 📊 系统架构
```
智能体商业系统 v5.0.0
├── Video-Use (生成模式)    # AI生成视频
├── Wav2Lip (剪辑模式)      # 音视频合成
└── HyperFrames (模板模式)  # HTML模板渲染
    ├── 13个AI Agent技能
    ├── 50+预置组件
    └── 完整技能系统
```

## 🚀 快速开始

### 一键安装 (推荐)
```bash
# 克隆项目
git clone https://github.com/qscwzby7t6-svg/koubo-ai-system.git
cd koubo-ai-system

# 一键安装
chmod +x setup.sh
./setup.sh --full

# 配置API密钥
cp .env.example .env
# 编辑 .env 文件，填入API密钥

# 运行测试
python test_full_system.py

# 启动系统
python main_commercial_hyperframes.py
```

### Docker部署
```bash
# Docker部署
./setup.sh --docker

# 或使用Docker Compose
docker-compose up -d
```

### 手动安装
```bash
# 1. 安装系统依赖
sudo apt-get install python3-pip nodejs ffmpeg git

# 2. 安装Python依赖
pip3 install -r requirements_hyperframes.txt

# 3. 安装Node.js依赖
cd hyperframes-integration
npm install
cd ..

# 4. 运行测试
python3 test_full_system.py
```

## 📦 核心功能

### 1. HyperFrames技能系统 (13个AI Agent技能)
```
📋 核心技能:
  hyperframes           - 视频合成、动画、字幕
  hyperframes-cli       - 开发循环命令
  hyperframes-media     - TTS、转录、背景移除
  hyperframes-registry  - 50+预置块和组件

🎨 动画技能:
  gsap                  - GSAP动画参考
  animejs               - Anime.js动画
  css-animations        - CSS动画
  lottie                - Lottie动画集成
  three                 - Three.js 3D动画
  waapi                 - Web Animations API

🔄 转换技能:
  tailwind              - Tailwind CSS集成
  website-to-hyperframes - 网站转视频
  remotion-to-hyperframes - Remotion项目转换
```

### 2. 抖音链接处理工作流
```python
from main_commercial_hyperframes import CommercialHyperFramesSystem

# 处理抖音链接
system = CommercialHyperFramesSystem()
result = system.process_video(
    mode="template",
    input_data={
        "title": "请允许一切发生",
        "description": "我允许一切发生，一切发生终将有利于我",
        "author": "红丽",
        "type": "creative"
    },
    output_path="douyin_video.mp4"
)
```

### 3. 批量处理系统
```python
# 批量创建视频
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
```

## 📁 文件结构

```
koubo-ai-system/
├── 📄 核心系统文件
│   ├── main_commercial_hyperframes.py          # 主程序入口
│   ├── src/hyperframes/                        # HyperFrames核心模块
│   │   ├── render_engine.py                    # 渲染引擎
│   │   ├── skills_manager.py                   # 技能管理器 (13个技能)
│   │   └── __init__.py                         # 模块初始化
│   ├── src/material_hunter/                    # 素材获取模块
│   ├── src/video_generator/                    # 视频生成模块
│   └── src/publisher/                          # 发布模块
│
├── 📚 完整文档
│   ├── OPERATION_MANUAL.md                     # 操作手册（部署、配置、使用）
│   ├── QUICK_INSTALL.md                        # 快速安装指南
│   ├── README_HYPERFRAMES.md                   # HyperFrames技术文档
│   └── test_full_system.py                     # 完整测试脚本
│
├── ⚙️ 配置和工具
│   ├── config/hyperframes_config.json          # HyperFrames配置文件
│   ├── .env.example                            # 环境变量模板
│   ├── requirements_hyperframes.txt            # 完整依赖列表
│   ├── setup.sh                                # 一键安装脚本
│   └── deploy_to_github.sh                     # GitHub部署脚本
│
├── 🧪 测试和验证
│   ├── test_results/                           # 测试结果和配置
│   ├── outputs/                                # 输出文件目录
│   ├── logs/                                   # 系统日志
│   └── temp/                                   # 临时文件
│
├── 🎨 模板和示例
│   ├── skills/hyperframes/templates/           # HTML视频模板
│   └── examples/                               # 使用示例
│
└── 🐳 容器化部署
    ├── Dockerfile                              # Docker镜像构建
    └── docker-compose.yml                      # Docker Compose配置
```

## 🛠️ 使用指南

### 命令行使用
```bash
# 查看帮助
python main_commercial_hyperframes.py --help

# 列出所有技能
python main_commercial_hyperframes.py --list-skills

# 创建模板视频
python main_commercial_hyperframes.py --mode template --input 'html><h1>Hello</h1></html>'

# 执行技能
python main_commercial_hyperframes.py --skill hyperframes --input '{"html_path":"test.html"}'
```

### Python API使用
```python
from main_commercial_hyperframes import CommercialHyperFramesSystem

# 初始化系统
system = CommercialHyperFramesSystem()

# 查看系统状态
status = system.get_system_status()
print(f"技能数: {status['modules']['hyperframes']['skills_count']}")

# 创建自定义模板
result = system.create_custom_template({
    "name": "douyin_inspired",
    "type": "creative",
    "data": {
        "title": "请允许一切发生",
        "description": "我允许一切发生，一切发生终将有利于我",
        "author": "红丽"
    }
})
```

### 抖音链接处理示例
基于抖音链接 `https://v.douyin.com/Pizs-DswPvU/`（红丽的作品）：
```python
# 抖音处理工作流
workflow = {
    "source_url": "https://v.douyin.com/Pizs-DswPvU/",
    "workflow": [
        "解析抖音链接 → 获取视频信息",
        "提取文案脚本 → 分析内容情感", 
        "创建视频模板 → 制作专业动画",
        "渲染输出 → 适配多平台格式",
        "准备发布 → 生成元数据"
    ],
    "output": {
        "formats": ["mp4", "mov"],
        "resolutions": ["1920x1080", "1080x1920"],
        "platforms": ["抖音", "小红书", "视频号"]
    }
}
```

## ⚙️ 配置说明

### 必需配置 (.env)
```bash
# API密钥
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
DOUYIN_COOKIE=your_douyin_cookie_here  # 可选，用于抖音解析

# 路径配置
HYPERFRAMES_PATH=/path/to/hyperframes-integration
FFMPEG_PATH=/usr/bin/ffmpeg

# 性能配置
MAX_CONCURRENT_RENDERERS=2
MEMORY_LIMIT_MB=2048
```

### HyperFrames配置 (config/hyperframes_config.json)
```json
{
  "mode": "development",
  "output_dir": "./outputs/hyperframes",
  "hyperframes_path": "./hyperframes-integration",
  "quality": "high",
  "default_resolution": "1920x1080",
  "skills": {
    "hyperframes": {"enabled": true},
    "hyperframes-cli": {"enabled": true}
  }
}
```

## 🔧 故障排除

### 常见问题
1. **Node.js版本过低**: 需要Node.js 22+
   ```bash
   # 使用nvm升级
   nvm install 22
   nvm use 22
   ```

2. **FFmpeg缺失**:
   ```bash
   # Ubuntu/Debian
   sudo apt-get install ffmpeg
   
   # macOS
   brew install ffmpeg
   ```

3. **依赖安装失败**:
   ```bash
   # 使用国内镜像
   pip install -r requirements_hyperframes.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
   
   # 清理npm缓存
   cd hyperframes-integration
   rm -rf node_modules package-lock.json
   npm install
   ```

4. **抖音解析失败**:
   - 需要配置抖音cookie
   - 设置环境变量: `export DOUYIN_COOKIE="your_cookie"`
   - 或编辑 `.env` 文件

### 性能优化
```bash
# 调整系统限制 (Linux)
sudo sysctl -w fs.file-max=100000
sudo sysctl -w vm.max_map_count=262144

# 调整Node.js内存限制
export NODE_OPTIONS="--max-old-space-size=4096"

# 启用缓存
export CACHE_ENABLED=true
export CACHE_TTL=3600
```

## 🚢 生产部署

### Docker部署
```bash
# 使用Docker Compose
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

### Kubernetes部署 (示例)
```yaml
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
        image: your-repo/koubo-ai-system:latest
        env:
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: openai-key
```

## 📈 系统特性

### 技术优势
- **HTML作为视频描述语言**: 通过 `data-*` 属性控制时间轴、轨道、动画
- **帧适配器模式**: 支持GSAP、Anime.js、CSS Animations、Lottie等多种动画运行时
- **确定渲染管线**: HTML → Puppeteer逐帧捕获 → FFmpeg编码 → MP4输出
- **无构建步骤**: 相比Remotion的React组件，使用纯HTML+CSS+GSAP，无需构建

### 生产效率提升
| 维度 | 传统方式 | HyperFrames集成 |
|------|----------|-----------------|
| **开发周期** | 天级 | 分钟级 |
| **组件复用** | 低 | 50+预置组件 |
| **动画制作** | 复杂代码 | HTML + data属性 |
| **AI集成** | 手动 | 原生Agent技能 |

## 🔄 版本历史

### v5.0.0 (2024-05-10) - HyperFrames集成增强版
- ✅ 集成HyperFrames三种视频处理范式
- ✅ 新增13个AI Agent技能系统
- ✅ 完整的操作手册和安装文档
- ✅ 一键安装脚本和Docker支持
- ✅ 抖音链接处理工作流
- ✅ 批量处理和性能优化

### v4.0.0 (2024-05-09) - Video-Use集成
- 集成Video-Use AI视频生成
- 完善的情感分析系统
- 多平台发布支持

### v3.0.0 (2024-05-08) - 全自动化流水线
- 全自动抖音内容处理
- 多平台自动发布
- 完整的测试套件

## 📞 技术支持

### 获取帮助
1. **文档**: 查看 `OPERATION_MANUAL.md` 和 `QUICK_INSTALL.md`
2. **测试**: 运行 `python test_full_system.py` 进行完整测试
3. **日志**: 查看 `outputs/hyperframes/logs/` 目录下的日志文件
4. **GitHub**: 提交Issue到项目仓库

### 紧急联系方式
```bash
# 查看当前日志
tail -f outputs/hyperframes/logs/system_*.log

# 运行诊断工具
python -m src.diagnostics.system_check

# 重置系统（谨慎使用）
./setup.sh --reset
```

## 📄 许可证

本项目仅供学习和研究使用，商业使用请联系作者。

---

**版本**: v5.0.0 (HyperFrames集成增强版)  
**创建时间**: 2024年5月  
**最后更新**: 2024-05-10  
**维护者**: 智能体商业系统开发团队  
**GitHub仓库**: https://github.com/qscwzby7t6-svg/koubo-ai-system  

**欢迎贡献和反馈！** 🎉