#!/usr/bin/env python3
"""直接测试百度语音合成API"""
import os
import sys
import requests
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

print("🧪 直接测试百度智能云语音合成")
print("=" * 60)

# 检查API密钥
api_key = os.getenv("BAIDU_API_KEY")
secret_key = os.getenv("BAIDU_SECRET_KEY")

print(f"API Key: {'✅' if api_key else '❌'} {api_key[:8]}..." if api_key else '❌ 未设置')
print(f"Secret Key: {'✅' if secret_key else '❌'} {secret_key[:8]}..." if secret_key else '❌ 未设置')

if not api_key or not secret_key:
    print("❌ API密钥不完整")
    sys.exit(1)

# 1. 获取access_token
print("\n1. 获取access_token...")
try:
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
            print(f"   ✅ 获取成功: {access_token[:30]}...")
            expires_in = token_data.get("expires_in", 2592000)
            print(f"   有效期: {expires_in}秒 ({expires_in/86400:.1f}天)")
        else:
            print(f"   ❌ 响应中无access_token: {token_data}")
            sys.exit(1)
    else:
        print(f"   ❌ HTTP错误: {response.status_code}")
        print(f"   响应: {response.text[:200]}")
        sys.exit(1)
        
except Exception as e:
    print(f"   ❌ 获取token失败: {e}")
    sys.exit(1)

# 2. 测试语音合成
print("\n2. 测试语音合成...")
try:
    tts_url = "https://tsn.baidu.com/text2audio"
    
    test_text = "这是一个测试语音合成的句子，用于验证百度智能云API是否工作正常。今天天气真好，适合测试API。"
    
    # 准备参数
    tts_params = {
        "tex": test_text,
        "tok": access_token,
        "cuid": "koubo_ai_test",
        "ctp": "1",  # 客户端类型: 1-web
        "lan": "zh",  # 语言: 中文
        "spd": "5",   # 语速: 0-15 (5为正常)
        "pit": "5",   # 音调: 0-15 (5为正常)
        "vol": "5",   # 音量: 0-15 (5为正常)
        "per": "0",   # 发音人: 0-女声,1-男声,3-情感男声,4-情感女声
        "aue": "3"    # 音频格式: 3-mp3
    }
    
    print(f"   合成文本: {test_text}")
    print(f"   请求参数: {tts_params}")
    
    response = requests.post(tts_url, data=tts_params, timeout=120)
    print(f"   状态码: {response.status_code}")
    print(f"   响应头: {dict(response.headers)}")
    
    if response.status_code == 200:
        content_type = response.headers.get('Content-Type', '')
        content_length = response.headers.get('Content-Length', len(response.content))
        
        print(f"   内容类型: {content_type}")
        print(f"   内容长度: {content_length}字节")
        
        # 检查是否是音频文件
        if 'audio' in content_type or 'mp3' in content_type or len(response.content) > 1000:
            output_path = "/tmp/baidu_tts_test.mp3"
            with open(output_path, "wb") as f:
                f.write(response.content)
            
            print(f"   ✅ 语音合成成功！")
            print(f"   保存到: {output_path}")
            print(f"   文件大小: {len(response.content)}字节")
            
            # 验证文件
            import os
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                print(f"   文件验证: ✅ ({file_size}字节)")
                
                # 尝试简单分析文件头
                with open(output_path, "rb") as f:
                    header = f.read(4)
                    if header == b'ID3' or header[0:3] == b'\xff\xfb':
                        print(f"   文件格式: MP3 ✅")
                    else:
                        print(f"   文件头: {header.hex()}")
            else:
                print(f"   ⚠️ 文件保存失败")
                
        else:
            # 可能是错误信息
            print(f"   ❌ 响应不是音频文件")
            print(f"   响应内容前200字符: {response.text[:200]}")
            
            # 尝试解析错误
            try:
                import json
                error_data = json.loads(response.text)
                print(f"   错误信息: {error_data}")
            except:
                pass
                
    else:
        print(f"   ❌ HTTP错误: {response.status_code}")
        print(f"   响应: {response.text[:200]}")
        
except Exception as e:
    print(f"   ❌ 语音合成失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("✅ 百度TTS直接测试完成")
print("=" * 60)