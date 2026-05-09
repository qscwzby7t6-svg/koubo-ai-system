# 全自动化AI口播系统

**从抖音链接到多平台发布的完整自动化流程**

## 🚀 核心功能

1. **抖音链接解析** - 自动识别多种格式的抖音链接
2. **视频下载** - 下载原始视频文件（支持yt-dlp/直接下载）
3. **文案提取** - 语音识别转文字（支持OpenAI Whisper/本地模型）
4. **文案优化** - AI智能优化文案风格（爆款/专业/轻松/幽默）
5. **音频生成** - 文字转语音（支持百度TTS/本地TTS）
6. **视频制作** - 自动剪辑+字幕合成+背景音乐匹配（MoviePy）
7. **发布准备** - 生成多平台发布指南（抖音/B站/小红书/快手/视频号）

## 📋 系统架构

```
输入抖音链接 → 解析链接 → 下载视频 → 提取文案 → 优化文案 → 生成音频 → 制作视频 → 准备发布
```

## 🔧 安装指南

### 基础安装
```bash
# 克隆项目
git clone https://github.com/qscwzby7t6-svg/koubo-ai.git
cd koubo-ai

# 安装依赖
pip install -r requirements-full-auto.txt

# 安装Chrome驱动（可选，用于自动发布测试）
pip install chromedriver-autoinstaller
```

### 环境配置
```bash
# 复制环境变量文件
cp .env.example .env

# 编辑.env文件，添加以下配置：
# DEEPSEEK_API_KEY=你的DeepSeek API密钥
# OPENAI_API_KEY=你的OpenAI API密钥（可选，用于Whisper）
# BAIDU_TTS_API_KEY=百度TTS API密钥（可选）
# BAIDU_TTS_SECRET_KEY=百度TTS Secret密钥（可选）
```

### 素材库准备
```bash
# 下载示例素材（可选）
./download_sample_assets.sh
```

## 🎯 快速开始

### 方法1：交互模式（推荐）
```bash
python main_full_auto.py
```

按照提示：
1. 选择"运行完整流程"
2. 输入抖音链接
3. 选择发布平台
4. 选择文案和视频风格
5. 等待流程完成
6. 按照指南手动发布

### 方法2：命令行模式
```bash
# 基础用法
python main_full_auto.py --url "https://v.douyin.com/iLxY123456/"

# 指定平台和风格
python main_full_auto.py --url "抖音链接" \
  --platforms douyin,bilibili,xiaohongshu \
  --style viral \
  --video-style modern

# 测试系统
python main_full_auto.py --test

# 检查依赖
python main_full_auto.py --check-deps
```

### 方法3：Python代码调用
```python
from src.full_auto_pipeline import run_full_auto_pipeline

# 运行完整流程
result = run_full_auto_pipeline(
    douyin_url="https://v.douyin.com/iLxY123456/",
    target_platforms=["douyin", "bilibili", "xiaohongshu"],
    style="viral",
    video_style="modern"
)

if result["status"] == "completed":
    print(f"流程完成！输出目录: {result['work_dir']}")
    print(f"最终视频: {result['final_outputs']['final_video']}")
```

## 📁 输出结构

```
outputs/
├── run_20250101_120000/          # 运行目录
│   ├── input/                    # 输入文件
│   │   └── original_video.mp4    # 下载的原始视频
│   ├── output/                   # 输出文件
│   │   ├── optimized_script.txt  # 优化后的文案
│   │   ├── audio.mp3             # 生成的音频
│   │   ├── final_video.mp4       # 最终视频（带字幕和背景音乐）
│   │   └── publish_package/      # 发布包
│   │       ├── final_video.mp4   # 发布用视频
│   │       ├── publish_metadata.json  # 发布元数据
│   │       ├── publish_assistant.py   # 发布辅助脚本
│   │       └── publish_report.md      # 发布报告
│   └── cache/                    # 临时缓存
├── logs/                         # 日志文件
└── assets/                       # 素材库
    ├── music/                    # 背景音乐
    ├── video_clips/              # 视频素材
    ├── images/                   # 背景图片
    └── fonts/                    # 字体文件
```

## 🎨 功能详解

### 1. 抖音链接解析
- 支持多种格式：分享链接、视频链接、抖音口令
- 自动提取视频ID和元数据（标题、作者、点赞数等）
- 智能处理重定向和特殊格式

### 2. 视频下载
- 优先使用yt-dlp（支持加密视频）
- 备选方案：直接下载、pytube
- 支持断点续传和缓存

### 3. 文案提取
- **方案A**：OpenAI Whisper API（准确率高，需要API Key）
- **方案B**：本地Whisper模型（离线可用，速度较慢）
- **方案C**：从视频元数据提取描述（备用）

### 4. 文案优化
- **爆款风格**：适合抖音快手，吸引力强
- **专业风格**：适合B站知识区，信息密度高
- **轻松风格**：日常分享，口语化
- **幽默风格**：搞笑内容，增加趣味性

### 5. 视频制作
- **背景选择**：纯色背景、图片背景、视频背景
- **字幕合成**：自动分段、智能排版、字体优化
- **背景音乐**：智能匹配、音量调节、淡入淡出
- **分辨率适配**：自动适配各平台要求

### 6. 发布准备
- **抖音**：详细上传步骤、黄金3秒法则、热门话题建议
- **B站**：分区选择、标题格式、标签建议
- **小红书**：封面要求、文案格式、话题标签
- **快手**：发布技巧、时间建议
- **视频号**：操作指南、注意事项

## ⚙️ 配置说明

### 配置文件位置
- `src/common/config.py` - 核心配置
- `.env` - 环境变量
- `assets/config/` - 素材库配置

### 关键配置项
```python
# 抖音解析配置
DOUYIN_PARSER = {
    "timeout": 30,
    "max_retries": 3,
    "use_proxy": False
}

# 视频生成配置
VIDEO_GENERATION = {
    "resolution": (1080, 1920),  # 竖屏
    "fps": 24,
    "background_types": ["color", "image", "video"],
    "default_style": "modern"
}

# 发布配置
PUBLISH_CONFIG = {
    "platforms": ["douyin", "bilibili", "xiaohongshu"],
    "auto_publish": False,  # 自动发布风险高，建议手动
    "generate_guides": True
}
```

## 🔍 故障排除

### 常见问题

**Q1: 抖音链接解析失败**
```
原因：链接格式不正确或视频已删除
解决：
1. 确认链接包含"douyin.com"或"v.douyin.com"
2. 尝试在浏览器中打开链接
3. 使用抖音APP的分享功能获取标准链接
```

**Q2: 视频下载失败**
```
原因：网络问题或视频加密
解决：
1. 检查网络连接
2. 尝试使用代理
3. 安装yt-dlp: pip install yt-dlp
4. 手动下载视频后使用本地路径
```

**Q3: 语音识别失败**
```
原因：Whisper未安装或API Key无效
解决：
1. 安装本地Whisper: pip install openai-whisper
2. 或配置OpenAI API Key
3. 或使用文案增强模式（不使用语音识别）
```

**Q4: 视频生成失败**
```
原因：MoviePy依赖问题
解决：
1. 安装ffmpeg: sudo apt install ffmpeg
2. 安装ImageMagick: sudo apt install imagemagick
3. 检查权限: chmod +x /usr/bin/ffmpeg
```

**Q5: 发布包生成失败**
```
原因：文件权限或路径问题
解决：
1. 检查输出目录权限
2. 确保磁盘空间充足
3. 检查文件路径是否包含中文或特殊字符
```

### 日志查看
```bash
# 查看最新日志
tail -f logs/full_auto_$(date +%Y%m%d).log

# 搜索错误信息
grep -i "error\|failed\|exception" logs/*.log

# 查看详细调试信息
export LOG_LEVEL=DEBUG
python main_full_auto.py --url "抖音链接"
```

## 📈 性能优化

### 硬件要求
- **最低配置**：4GB RAM，双核CPU，10GB存储
- **推荐配置**：8GB RAM，四核CPU，SSD存储，独立显卡
- **网络要求**：稳定宽带连接（视频下载需要）

### 速度优化
1. **启用缓存**：避免重复下载相同视频
2. **使用本地模型**：减少API调用延迟
3. **并行处理**：同时处理多个步骤（高级功能）
4. **素材预加载**：提前加载常用素材

### 质量优化
1. **文案优化**：调整LLM温度参数（0.7-1.0）
2. **视频质量**：调整码率和分辨率
3. **字幕效果**：调整字体大小和背景透明度
4. **背景音乐**：根据视频风格选择合适音乐

## 🔄 更新维护

### 版本更新
```bash
# 拉取最新代码
git pull origin main

# 更新依赖
pip install -r requirements-full-auto.txt --upgrade

# 更新素材库
./update_assets.sh
```

### 数据备份
```bash
# 备份配置文件
cp -r config/ backup/config_$(date +%Y%m%d)/

# 备份素材库
tar -czf backup/assets_$(date +%Y%m%d).tar.gz assets/

# 备份输出文件
rsync -av outputs/ backup/outputs_$(date +%Y%m%d)/
```

### 系统监控
```bash
# 查看系统状态
./monitor_system.sh

# 检查磁盘空间
df -h

# 查看进程状态
ps aux | grep python
```

## 🤝 贡献指南

### 代码贡献
1. Fork项目
2. 创建功能分支：`git checkout -b feature/your-feature`
3. 提交更改：`git commit -m 'Add some feature'`
4. 推送到分支：`git push origin feature/your-feature`
5. 提交Pull Request

### 问题反馈
- **GitHub Issues**：报告Bug或请求功能
- **讨论区**：交流使用经验
- **邮件**：项目维护者邮箱

### 开发环境
```bash
# 设置开发环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

pip install -r requirements-dev.txt
pre-commit install
```

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- **MoviePy**：强大的视频编辑库
- **OpenAI Whisper**：准确的语音识别
- **yt-dlp**：万能视频下载器
- **Selenium**：浏览器自动化
- **DeepSeek**：优秀的LLM API

## 📞 联系方式

- **GitHub**: [qscwzby7t6-svg/koubo-ai](https://github.com/qscwzby7t6-svg/koubo-ai)
- **Issues**: [问题反馈](https://github.com/qscwzby7t6-svg/koubo-ai/issues)
- **Wiki**: [使用文档](https://github.com/qscwzby7t6-svg/koubo-ai/wiki)

---

**免责声明**：本工具仅供学习和研究使用。请遵守各平台的使用条款，不要用于自动化发布或批量操作，以免触发风控机制。发布前请确保内容符合平台规定和法律法规。