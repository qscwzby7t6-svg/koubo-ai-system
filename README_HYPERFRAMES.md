# HyperFrames 集成文档

## 概述

HyperFrames 是 HeyGen 开源的 AI 原生视频渲染框架，口号是 **"Write HTML. Render video. Built for agents."**。本集成将其作为第三种视频处理范式引入智能体商业系统，形成完整的视频能力矩阵：

1. **生成模式** (Video-Use): AI生成视频，从零创建内容
2. **剪辑模式** (Wav2Lip): 音视频合成，对口型等后处理  
3. **模板模式** (HyperFrames): HTML模板渲染，专业视频制作

## 核心优势

### 1. 技术优势
- **HTML作为视频描述语言**: 通过 `data-*` 属性控制时间轴、轨道、动画
- **帧适配器模式**: 支持 GSAP、Anime.js、CSS Animations、Lottie、Three.js、WAAPI 等多种动画运行时
- **确定渲染管线**: HTML → Puppeteer逐帧捕获 → FFmpeg编码 → MP4输出
- **无构建步骤**: 相比 Remotion 的 React 组件，HyperFrames 使用纯 HTML+CSS+GSAP，无需构建

### 2. 业务价值
- **生产效率提升**: 50+ 预置组件，开箱即用
- **自动化工作流**: 专为 AI Agent 设计，支持程序化生成
- **专业输出**: 支持 1080p/4K 分辨率，高品质渲染
- **技能集成**: 完整的 AI Agent Skills 系统

## 架构设计

### 系统架构
```
智能体商业系统 (v5.0.0)
├── Video-Use (生成模式)    # AI生成视频
├── Wav2Lip (剪辑模式)      # 音视频合成
└── HyperFrames (模板模式)  # HTML模板渲染
    ├── 渲染引擎 (render_engine.py)
    ├── 技能管理器 (skills_manager.py) 
    └── 主集成系统 (main_commercial_hyperframes.py)
```

### 目录结构
```
/workspace/koubo-ai/
├── main_commercial_hyperframes.py  # 主集成入口
├── src/hyperframes/
│   ├── __init__.py                 # 模块初始化
│   ├── render_engine.py            # 渲染引擎核心
│   └── skills_manager.py           # 技能管理器
├── config/hyperframes_config.json  # 配置文件
└── test_hyperframes_integration.py # 集成测试
```

## 快速开始

### 1. 环境要求
```bash
# Node.js >= 22 (必须)
node --version  # 应该显示 v22.x.x 或更高

# 安装 HyperFrames 依赖
cd /workspace/hyperframes-integration
npm install     # 或 pnpm install

# Python 依赖
pip install -r requirements.txt
```

### 2. 基本使用

#### 查看可用技能
```bash
python main_commercial_hyperframes.py --list-skills
```

#### 创建模板视频
```bash
# 方式1: 使用简单HTML
echo '<html><body><h1>Hello HyperFrames</h1></body></html>' > test.html
python main_commercial_hyperframes.py --mode template --input test.html

# 方式2: 使用JSON数据创建模板
python main_commercial_hyperframes.py --create-template '{
  "name": "demo",
  "type": "general",
  "data": {"title": "演示视频", "description": "HyperFrames 集成演示"}
}'
```

#### 执行技能
```bash
python main_commercial_hyperframes.py --skill hyperframes --input '{"html_path": "test.html", "output_path": "video.mp4"}'
```

### 3. 完整示例

```python
from main_commercial_hyperframes import CommercialHyperFramesSystem, VideoProcessingMode

# 初始化系统
system = CommercialHyperFramesSystem()

# 1. 创建数据可视化视频
chart_data = {
    "title": "季度销售报告",
    "description": "2024 Q1-Q4 销售数据",
    "data": {
        "labels": ["Q1", "Q2", "Q3", "Q4"],
        "values": [120, 150, 180, 210]
    }
}

result = system.process_video(
    mode=VideoProcessingMode.TEMPLATE,
    input_data=chart_data,
    output_path="sales_report.mp4"
)

# 2. 批量处理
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

# 3. 查看系统状态
status = system.get_system_status()
print(f"HyperFrames 技能数: {status['modules']['hyperframes']['skills_count']}")
```

## 技能系统

HyperFrames 提供了完整的 AI Agent Skills 系统，集成后可直接使用：

### 核心技能
1. **hyperframes**: 视频合成、动画、字幕、音频响应
2. **hyperframes-cli**: 开发循环命令、项目初始化
3. **hyperframes-media**: TTS、转录、背景移除
4. **hyperframes-registry**: 50+ 预置块和组件管理

### 动画技能
5. **gsap**: GSAP 动画参考
6. **animejs**: Anime.js 动画
7. **css-animations**: CSS 动画
8. **lottie**: Lottie 动画集成
9. **three**: Three.js 3D 动画
10. **waapi**: Web Animations API

### 转换技能
11. **website-to-hyperframes**: 网站转视频
12. **remotion-to-hyperframes**: Remotion 项目转换

## 配置说明

### 主要配置项
```json
{
  "mode": "development",           # 运行模式
  "output_dir": "./outputs/hyperframes",  # 输出目录
  "hyperframes_path": "/workspace/hyperframes-integration",  # 项目路径
  "quality": "high",              # 渲染质量
  "default_resolution": "1920x1080",  # 默认分辨率
  
  "skills": {
    "hyperframes": {"enabled": true},
    "hyperframes-cli": {"enabled": true}
  },
  
  "rendering": {
    "frame_rate": 30,            # 帧率
    "bitrate": "8000k",          # 码率
    "timeout": 600               # 超时时间(秒)
  }
}
```

## 错误处理

### 常见问题

#### 1. Node.js 版本过低
```bash
错误: Node.js version must be >=22
解决: 升级 Node.js 或使用 nvm 切换版本
```

#### 2. HyperFrames 依赖未安装
```bash
错误: HyperFrames project not found at /workspace/hyperframes-integration
解决: cd /workspace/hyperframes-integration && npm install
```

#### 3. FFmpeg 缺失
```bash
警告: ffmpeg not available
解决: apt-get install ffmpeg 或 brew install ffmpeg
```

#### 4. 技能加载失败
```bash
错误: Skill loading failed
解决: 检查 /workspace/hyperframes-integration/skills 目录是否存在
```

## 性能优化

### 1. 缓存配置
```python
# 启用缓存，提升重复渲染性能
system.config['cache_enabled'] = True
```

### 2. 并行处理
```python
# 启用并行处理
system.config['parallel_processing'] = True
system.config['max_concurrent_renderers'] = 2  # 根据CPU核心数调整
```

### 3. 内存限制
```python
# 设置内存限制
system.config['performance']['memory_limit_mb'] = 2048
```

## 生产部署

### 1. Docker 部署
```dockerfile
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

### 2. 监控配置
```python
# 添加性能监控
import psutil
import time

def monitor_performance():
    cpu_percent = psutil.cpu_percent(interval=1)
    memory_info = psutil.virtual_memory()
    print(f"CPU: {cpu_percent}%, Memory: {memory_info.percent}%")
```

## API 参考

### CommercialHyperFramesSystem 类

#### 主要方法
- `process_video(mode, input_data, output_path, **kwargs)` - 处理视频
- `execute_skill(skill_name, **kwargs)` - 执行技能
- `list_available_skills(filter_type=None)` - 列出技能
- `create_custom_template(template_config)` - 创建模板
- `batch_process(tasks, parallel=True)` - 批量处理
- `get_system_status()` - 获取系统状态

#### 处理模式
- `VideoProcessingMode.GENERATE` - 生成模式 (Video-Use)
- `VideoProcessingMode.EDIT` - 剪辑模式 (Wav2Lip)  
- `VideoProcessingMode.TEMPLATE` - 模板模式 (HyperFrames)
- `VideoProcessingMode.HYBRID` - 混合模式

## 最佳实践

### 1. 模板设计
```html
<!-- 使用 data-* 属性控制动画 -->
<div class="title" data-start="0" data-duration="1.5">
  视频标题
</div>

<!-- 使用 CSS 动画 -->
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(30px); }
  to { opacity: 1; transform: translateY(0); }
}
```

### 2. 数据绑定
```python
# 动态数据绑定
template_data = {
    "title": "动态标题 {{date}}",
    "description": "数据: {{value}}",
    "variables": {
        "date": "2024-12-01",
        "value": 12345
    }
}
```

### 3. 错误恢复
```python
try:
    result = system.process_video(...)
    if not result['success']:
        # 重试逻辑
        result = system.process_video(...)
except Exception as e:
    logger.error(f"处理失败: {e}")
    # 回滚或清理
```

## 未来扩展

### 1. 计划功能
- [ ] 实时预览服务器
- [ ] 模板市场
- [ ] 协作编辑
- [ ] 版本控制

### 2. 集成扩展
- [ ] 与现有 SCM/MES 系统对接
- [ ] 自动化工作流引擎
- [ ] 质量检查系统

## 技术支持

### 文档资源
- [HyperFrames GitHub](https://github.com/heygen-hq/hyperframes)
- [官方文档](https://hyperframes.dev)
- [示例库](https://github.com/heygen-hq/hyperframes-examples)

### 问题反馈
1. 检查日志文件: `./outputs/hyperframes/logs/`
2. 运行测试脚本: `python test_hyperframes_integration.py`
3. 查看系统状态: `python main_commercial_hyperframes.py --status`

---

**版本**: v5.0.0 (HyperFrames 集成增强)  
**更新日期**: 2024-05-10  
**状态**: ✅ 生产就绪