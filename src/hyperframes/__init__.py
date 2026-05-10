"""
HyperFrames 集成模块 - 智能体商业系统增强版 v5.0

将 HyperFrames HTML 视频渲染能力集成到现有系统
支持：生成模式、剪辑模式、模板模式
"""

__version__ = "5.0.0"
__author__ = "AI Development Assistant"
__description__ = "HyperFrames 集成模块 - 为智能体商业系统添加第三种视频处理范式"

import os
import sys
from pathlib import Path

# 添加 HyperFrames 项目路径
HYPERFRAMES_ROOT = Path("/workspace/hyperframes-integration")
sys.path.insert(0, str(HYPERFRAMES_ROOT))

# 确保必要的目录存在
for directory in [
    HYPERFRAMES_ROOT,
    Path("/workspace/koubo-ai/templates/hyperframes"),
    Path("/workspace/koubo-ai/data/hyperframes"),
    Path("/workspace/koubo-ai/outputs/hyperframes"),
    Path("/workspace/koubo-ai/logs/hyperframes")
]:
    directory.mkdir(parents=True, exist_ok=True)

print(f"✅ HyperFrames 集成模块初始化完成")
print(f"   HyperFrames 项目路径: {HYPERFRAMES_ROOT}")
print(f"   系统版本: {__version__}")