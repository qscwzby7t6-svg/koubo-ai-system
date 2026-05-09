#!/usr/bin/env python3
"""测试环境变量加载"""
import os
import sys

# 添加dotenv支持
try:
    from dotenv import load_dotenv
    print("✅ 导入dotenv成功")
    
    # 加载.env文件
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    print(f"📄 加载.env文件: {env_path}")
    
    result = load_dotenv(env_path)
    print(f"📋 dotenv加载结果: {result}")
    
    # 检查环境变量
    print("\n🔍 检查环境变量:")
    keys_to_check = [
        "DEEPSEEK_API_KEY",
        "FISH_AUDIO_API_KEY", 
        "HEYGEN_API_KEY"
    ]
    
    for key in keys_to_check:
        value = os.getenv(key)
        if value:
            # 显示部分密钥（保护隐私）
            masked = value[:8] + "..." + value[-8:] if len(value) > 16 else "***"
            print(f"  ✅ {key}: {masked}")
        else:
            print(f"  ❌ {key}: 未设置")
    
    # 测试系统环境
    print(f"\n📂 当前工作目录: {os.getcwd()}")
    print(f"🐍 Python路径: {sys.executable}")
    
except ImportError:
    print("❌ dotenv未安装，请安装: pip install python-dotenv")
    
    # 直接读取.env文件
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    if os.path.exists(env_path):
        print(f"📄 直接读取.env文件: {env_path}")
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    if '=' in line:
                        key, value = line.split('=', 1)
                        os.environ[key] = value
                        print(f"  📝 设置环境变量: {key}")
        
        # 检查设置结果
        print("\n🔍 检查环境变量:")
        for key in ["DEEPSEEK_API_KEY", "FISH_AUDIO_API_KEY", "HEYGEN_API_KEY"]:
            if os.getenv(key):
                value = os.getenv(key)
                masked = value[:8] + "..." + value[-8:] if len(value) > 16 else "***"
                print(f"  ✅ {key}: {masked}")
            else:
                print(f"  ❌ {key}: 未设置")
    else:
        print(f"❌ .env文件不存在: {env_path}")