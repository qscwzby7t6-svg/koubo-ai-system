#!/usr/bin/env python3
"""测试DeepSeek API余额"""
import os
import sys
import requests
import json
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

print("🧪 测试DeepSeek API余额")
print("=" * 60)

# 检查API密钥
api_key = os.getenv("DEEPSEEK_API_KEY")
print(f"API Key: {'✅' if api_key else '❌'} {api_key[:8]}..." if api_key else '❌ 未设置')

if not api_key:
    print("❌ DeepSeek API密钥未设置")
    sys.exit(1)

# 测试API调用
print("\n1. 测试DeepSeek API连接...")
try:
    url = "https://api.deepseek.com/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": "koubo-ai-test/1.0"
    }
    
    # 测试请求
    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "你是一个测试助手"},
            {"role": "user", "content": "请回复'API测试成功'，不要添加其他内容。"}
        ],
        "max_tokens": 20,
        "temperature": 0.1
    }
    
    print(f"   请求URL: {url}")
    print(f"   请求模型: {data['model']}")
    
    response = requests.post(url, headers=headers, json=data, timeout=30)
    print(f"   状态码: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        if "choices" in result and len(result["choices"]) > 0:
            reply = result["choices"][0]["message"]["content"]
            print(f"   ✅ API测试成功！")
            print(f"   响应: {reply}")
            
            # 显示token使用情况
            if "usage" in result:
                usage = result["usage"]
                print(f"\n   📊 Token使用情况:")
                print(f"     提示token: {usage.get('prompt_tokens', 'N/A')}")
                print(f"     完成token: {usage.get('completion_tokens', 'N/A')}")
                print(f"     总token: {usage.get('total_tokens', 'N/A')}")
                
        else:
            print(f"   ❌ 响应格式异常: {result}")
            
    elif response.status_code == 402:
        print(f"   ❌ 余额不足 (HTTP 402)")
        print(f"   请登录 https://platform.deepseek.com/ 充值")
        print(f"   响应: {response.text[:200]}")
    elif response.status_code == 401:
        print(f"   ❌ API密钥无效 (HTTP 401)")
        print(f"   响应: {response.text[:200]}")
    elif response.status_code == 429:
        print(f"   ⚠️  请求频率限制 (HTTP 429)")
        print(f"   响应: {response.text[:200]}")
    else:
        print(f"   ❌ HTTP错误: {response.status_code}")
        print(f"   响应: {response.text[:200]}")
        
except requests.exceptions.Timeout:
    print(f"   ❌ 请求超时")
except requests.exceptions.ConnectionError:
    print(f"   ❌ 连接错误")
except Exception as e:
    print(f"   ❌ API调用异常: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("✅ DeepSeek API测试完成")
print("=" * 60)