#!/bin/bash

# 情感匹配视频生成系统 - 环境配置脚本
# 版本: 1.0.0
# 日期: 2026-05-09

echo "========================================="
echo "情感匹配视频生成系统 - 环境配置"
echo "========================================="

# 检查操作系统
echo "[1/10] 检查系统环境..."
OS=$(uname -s)
echo "操作系统: $OS"
echo "内核版本: $(uname -r)"
echo "架构: $(uname -m)"

# 检查Python版本
echo "[2/10] 检查Python环境..."
python3 --version
pip3 --version

# 创建项目目录结构
echo "[3/10] 创建项目目录结构..."
mkdir -p /workspace/koubo-ai/{src,data,models,logs,tests}
mkdir -p /workspace/koubo-ai/data/{videos,music,subtitles,outputs}
mkdir -p /workspace/koubo-ai/models/{wav2lip,tts,emotion,video_classification}

# 安装系统依赖
echo "[4/10] 安装系统依赖..."
apt-get update
apt-get install -y \
    wget \
    curl \
    git \
    ffmpeg \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgl1-mesa-glx \
    python3-dev \
    python3-pip \
    python3-venv

# 创建Python虚拟环境
echo "[5/10] 创建Python虚拟环境..."
python3 -m venv /workspace/koubo-ai/venv
source /workspace/koubo-ai/venv/bin/activate

# 安装Python基础依赖
echo "[6/10] 安装Python基础依赖..."
pip install --upgrade pip

# 安装PyTorch和深度学习依赖
echo "[7/10] 安装PyTorch和深度学习依赖..."
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# 安装OpenCV和图像处理库
echo "[8/10] 安装OpenCV和图像处理库..."
pip install opencv-python opencv-python-headless
pip install pillow scikit-image imageio

# 安装视频处理库
echo "[9/10] 安装视频处理库..."
pip install moviepy
pip install ffmpeg-python
pip install pydub

# 安装AI/ML相关库
echo "[10/10] 安装AI/ML相关库..."
pip install numpy pandas scipy scikit-learn
pip install transformers
pip install snownlp
pip install jieba
pip install pypinyin

# 安装Web框架和API相关
pip install fastapi uvicorn
pip install requests httpx
pip install aiofiles

# 安装数据库和缓存
pip install sqlalchemy psycopg2-binary
pip install redis

# 安装开发工具
pip install black flake8 pylint
pip install pytest pytest-cov
pip install ipython notebook

echo "========================================="
echo "环境配置完成！"
echo "========================================="

# 显示配置摘要
echo ""
echo "配置摘要:"
echo "1. 项目目录: /workspace/koubo-ai/"
echo "2. Python虚拟环境: /workspace/koubo-ai/venv/"
echo "3. 数据目录: /workspace/koubo-ai/data/"
echo "4. 模型目录: /workspace/koubo-ai/models/"
echo ""
echo "激活虚拟环境: source /workspace/koubo-ai/venv/bin/activate"
echo "运行测试: python -m pytest tests/"
echo ""

# 创建基础配置文件
cat > /workspace/koubo-ai/config.py << 'EOF'
"""
情感匹配视频生成系统 - 配置文件
"""

import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent

# 数据目录
DATA_DIR = PROJECT_ROOT / "data"
VIDEO_DIR = DATA_DIR / "videos"
MUSIC_DIR = DATA_DIR / "music"
SUBTITLE_DIR = DATA_DIR / "subtitles"
OUTPUT_DIR = DATA_DIR / "outputs"

# 模型目录
MODEL_DIR = PROJECT_ROOT / "models"
WAV2LIP_MODEL_DIR = MODEL_DIR / "wav2lip"
TTS_MODEL_DIR = MODEL_DIR / "tts"
EMOTION_MODEL_DIR = MODEL_DIR / "emotion"
VIDEO_CLASSIFICATION_MODEL_DIR = MODEL_DIR / "video_classification"

# 日志目录
LOG_DIR = PROJECT_ROOT / "logs"

# 创建必要的目录
for directory in [
    VIDEO_DIR, MUSIC_DIR, SUBTITLE_DIR, OUTPUT_DIR,
    WAV2LIP_MODEL_DIR, TTS_MODEL_DIR, 
    EMOTION_MODEL_DIR, VIDEO_CLASSIFICATION_MODEL_DIR,
    LOG_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)

# 音乐配比配置
MUSIC_RATIO = {
    "happy_pop": 0.6,     # 开心流行音乐 60%
    "piano": 0.1,         # 钢琴曲 10%
    "symphony": 0.1,      # 交响乐 10%
    "neutral": 0.1,       # 中性音乐 10%
    "sad": 0.1            # 悲伤音乐 10%
}

# 视频配比配置
VIDEO_RATIO = {
    "happy_funny": 0.7,   # 开心搞笑视频 70%
    "unhappy": 0.15,      # 不开心视频 15%
    "neutral": 0.15       # 中性视频 15%
}

# 视频参数配置
VIDEO_CONFIG = {
    "resolution": (1920, 1080),  # 分辨率
    "fps": 30,                   # 帧率
    "codec": "libx264",          # 视频编码
    "audio_codec": "aac",        # 音频编码
    "audio_sample_rate": 44100,  # 采样率
    "audio_bitrate": "128k"      # 音频比特率
}

# 口型同步配置
LIP_SYNC_CONFIG = {
    "max_duration": 300,         # 最大时长（秒）
    "min_duration": 5,           # 最小时长（秒）
    "target_fps": 25,            # 目标帧率
    "face_detection_threshold": 0.5,  # 人脸检测阈值
    "sync_tolerance": 0.1        # 同步容差（秒）
}

# 语速配置
SPEECH_SPEED_CONFIG = {
    "min_words_per_minute": 120,  # 最小语速（字/分钟）
    "max_words_per_minute": 200,  # 最大语速（字/分钟）
    "default_words_per_minute": 150,  # 默认语速
    "speed_adjustment_step": 0.1  # 语速调整步长
}

# 字幕配置
SUBTITLE_CONFIG = {
    "font_name": "SimHei",       # 字体
    "font_size": 48,             # 字体大小
    "font_color": "white",       # 字体颜色
    "background_color": "black", # 背景颜色
    "background_opacity": 0.5,   # 背景透明度
    "margin": 10,                # 边距
    "outline": 2,                # 描边宽度
    "outline_color": "black"     # 描边颜色
}

# API配置
API_CONFIG = {
    "host": "0.0.0.0",
    "port": 8000,
    "debug": True,
    "workers": 4,
    "timeout": 300
}

# 日志配置
LOG_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "date_format": "%Y-%m-%d %H:%M:%S",
    "max_file_size": 10485760,  # 10MB
    "backup_count": 5
}

print("✅ 配置文件加载成功")
EOF

echo "配置文件创建完成: /workspace/koubo-ai/config.py"

# 创建测试脚本
cat > /workspace/koubo-ai/test_environment.py << 'EOF'
#!/usr/bin/env python3
"""
环境测试脚本
"""

import sys
import importlib
from pathlib import Path

def test_import(module_name):
    """测试模块导入"""
    try:
        importlib.import_module(module_name)
        return True, f"✅ {module_name} 导入成功"
    except ImportError as e:
        return False, f"❌ {module_name} 导入失败: {e}"

def test_directory(directory_path):
    """测试目录是否存在"""
    path = Path(directory_path)
    if path.exists() and path.is_dir():
        return True, f"✅ 目录 {directory_path} 存在"
    else:
        return False, f"❌ 目录 {directory_path} 不存在"

def main():
    print("=" * 50)
    print("环境测试")
    print("=" * 50)
    
    # 测试Python版本
    print(f"Python版本: {sys.version}")
    
    # 测试基本模块
    modules_to_test = [
        "torch",
        "cv2",
        "numpy",
        "pandas",
        "fastapi",
        "moviepy",
        "ffmpeg",
        "snownlp",
        "jieba"
    ]
    
    results = []
    for module in modules_to_test:
        success, message = test_import(module)
        results.append((success, message))
    
    # 测试目录
    directories_to_test = [
        "/workspace/koubo-ai",
        "/workspace/koubo-ai/data",
        "/workspace/koubo-ai/data/videos",
        "/workspace/koubo-ai/data/music",
        "/workspace/koubo-ai/models"
    ]
    
    for directory in directories_to_test:
        success, message = test_directory(directory)
        results.append((success, message))
    
    # 显示结果
    print("\n测试结果:")
    print("-" * 50)
    
    all_passed = True
    for success, message in results:
        print(message)
        if not success:
            all_passed = False
    
    print("-" * 50)
    if all_passed:
        print("✅ 所有测试通过！环境配置成功。")
        return 0
    else:
        print("⚠️  部分测试失败，请检查环境配置。")
        return 1

if __name__ == "__main__":
    sys.exit(main())
EOF

chmod +x /workspace/koubo-ai/test_environment.py

echo "测试脚本创建完成: /workspace/koubo-ai/test_environment.py"
echo ""
echo "运行测试: python /workspace/koubo-ai/test_environment.py"
echo "激活环境: source /workspace/koubo-ai/venv/bin/activate"
echo ""
echo "环境配置完成！可以开始项目开发。"