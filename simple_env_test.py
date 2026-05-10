#!/usr/bin/env python3
"""
简易环境测试脚本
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

def main():
    print("=" * 50)
    print("简易环境测试 - 验证核心依赖")
    print("=" * 50)
    
    # 测试Python版本
    print(f"Python版本: {sys.version}")
    
    # 测试基本模块
    modules_to_test = [
        "torch",
        "cv2",
        "numpy",
        "pandas",
        "moviepy",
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
        path = Path(directory)
        if path.exists() and path.is_dir():
            results.append((True, f"✅ 目录 {directory} 存在"))
        else:
            results.append((False, f"❌ 目录 {directory} 不存在"))
    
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