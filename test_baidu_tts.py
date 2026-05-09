#!/usr/bin/env python3
"""测试百度智能云语音合成"""
import os
import sys
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(project_root, 'src'))

print("🧪 测试百度智能云语音合成")
print("=" * 60)

# 检查API密钥
api_key = os.getenv("BAIDU_API_KEY")
secret_key = os.getenv("BAIDU_SECRET_KEY")

print(f"1. 检查API密钥...")
print(f"   API Key: {'✅ 已设置' if api_key else '❌ 未设置'}")
print(f"   Secret Key: {'✅ 已设置' if secret_key else '❌ 未设置'}")

if not api_key or not secret_key:
    print("❌ API密钥不完整，无法测试")
    sys.exit(1)

# 测试获取access_token
print(f"\n2. 测试获取access_token...")
try:
    import requests
    
    token_url = "https://aip.baidubce.com/oauth/2.0/token"
    token_params = {
        "grant_type": "client_credentials",
        "client_id": api_key,
        "client_secret": secret_key
    }
    
    response = requests.get(token_url, params=token_params, timeout=30)
    print(f"   状态码: {response.status_code}")
    
    if response.status_code == 200:
        token_data = response.json()
        access_token = token_data.get("access_token")
        if access_token:
            print(f"   ✅ 获取access_token成功: {access_token[:30]}...")
        else:
            print(f"   ❌ 获取access_token失败: {token_data}")
    else:
        print(f"   ❌ HTTP错误: {response.text[:200]}")
        
except Exception as e:
    print(f"   ❌ 获取token失败: {e}")

# 测试语音合成
print(f"\n3. 测试语音合成...")
try:
    # 使用我们修改后的TTS客户端
    from audio_processor.tts_client import TTSClient
    
    tts = TTSClient(provider="baidu")
    print(f"   ✅ TTS客户端初始化成功: {tts.provider}")
    
    test_text = "这是一个测试语音合成的句子，用于验证百度智能云API是否工作正常。"
    output_path = "/tmp/test_baidu_tts.mp3"
    
    print(f"   合成文本: {test_text}")
    print(f"   输出路径: {output_path}")
    
    success = tts.synthesize(test_text, output_path)
    
    if success:
        if os.path.exists(output_path):
            file_size = os.path.getsize(output_path)
            print(f"   ✅ 语音合成成功！文件大小: {file_size} 字节")
            
            # 尝试播放（如果环境支持）
            import platform
            if platform.system() == "Linux":
                print(f"   🎵 尝试播放音频...")
                os.system(f"ffplay -nodisp -autoexit {output_path} 2>/dev/null || echo 'ffplay不可用'")
        else:
            print(f"   ❌ 文件未生成")
    else:
        print(f"   ❌ 语音合成失败")
        
except Exception as e:
    print(f"   ❌ 语音合成测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("✅ 百度TTS测试完成")
print("=" * 60)