#!/usr/bin/env python3
"""测试HeyGen数字人生成"""
import os
import sys
import requests
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

print("🧪 测试HeyGen数字人API")
print("=" * 60)

# 检查API密钥
api_key = os.getenv("HEYGEN_API_KEY")
print(f"API Key: {'✅' if api_key else '❌'} {api_key[:8]}..." if api_key else '❌ 未设置')

if not api_key:
    print("❌ HeyGen API密钥未设置")
    sys.exit(1)

# 测试HeyGen API连接
print("\n1. 测试HeyGen API连接...")
try:
    # 测试获取数字人形象列表
    url = "https://api.heygen.com/v1/avatar.list"
    headers = {"X-Api-Key": api_key}
    
    response = requests.get(url, headers=headers, timeout=30)
    print(f"   状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        avatars = data.get("data", {}).get("avatars", [])
        print(f"   ✅ API连接成功！")
        print(f"   获取到 {len(avatars)} 个数字人形象")
        
        if avatars:
            print(f"\n   👥 可用的数字人形象:")
            for i, avatar in enumerate(avatars[:5]):  # 显示前5个
                avatar_id = avatar.get("avatar_id", "N/A")
                name = avatar.get("name", "未命名")
                gender = avatar.get("gender", "未知")
                print(f"     {i+1}. {name} (ID: {avatar_id[:8]}..., 性别: {gender})")
            
            # 选择第一个可用avatar
            first_avatar = avatars[0]
            avatar_id = first_avatar.get("avatar_id")
            print(f"\n   🎯 测试将使用: {first_avatar.get('name')} (ID: {avatar_id[:8]}...)")
            
            # 测试生成短视频
            print(f"\n2. 测试数字人视频生成...")
            test_text = "大家好，我是AI数字人。这是一个测试视频，用于验证HeyGen API是否工作正常。"
            
            generate_url = "https://api.heygen.com/v2/video/generate"
            headers = {
                "X-Api-Key": api_key,
                "Content-Type": "application/json"
            }
            
            payload = {
                "test": True,  # 测试模式，不扣费
                "video_inputs": [{
                    "character": {
                        "type": "avatar",
                        "avatar_id": avatar_id,
                        "avatar_style": "normal"
                    },
                    "voice": {
                        "type": "text",
                        "input_text": test_text,
                        "voice_id": "2b8ba6a6-1c85-4bab-8f5c-507f1a8cwriterG",  # 默认中文女声
                    }
                }],
                "dimension": {"width": 720, "height": 1280}
            }
            
            print(f"   生成文本: {test_text}")
            print(f"   Avatar ID: {avatar_id}")
            
            response = requests.post(generate_url, headers=headers, json=payload, timeout=60)
            print(f"   状态码: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                video_id = data.get("data", {}).get("video_id")
                print(f"   ✅ 视频创建成功！")
                print(f"   视频ID: {video_id}")
                
                # 检查视频状态
                print(f"\n3. 等待视频生成完成...")
                status_url = "https://api.heygen.com/v1/video_status.get"
                params = {"video_id": video_id}
                
                import time
                max_wait = 180  # 最多等待3分钟
                wait_time = 0
                
                while wait_time < max_wait:
                    status_response = requests.get(status_url, headers=headers, params=params, timeout=30)
                    
                    if status_response.status_code == 200:
                        status_data = status_response.json().get("data", {})
                        status = status_data.get("status")
                        progress = status_data.get("progress", 0)
                        
                        if status == "completed":
                            video_url = status_data.get("video_url")
                            print(f"   ✅ 视频生成完成！")
                            print(f"   视频URL: {video_url[:50]}...")
                            break
                        elif status == "failed":
                            error = status_data.get("error", "未知错误")
                            print(f"   ❌ 视频生成失败: {error}")
                            break
                        else:
                            print(f"   ⏳ 生成中... 状态: {status}, 进度: {progress}%")
                    
                    time.sleep(10)  # 每10秒检查一次
                    wait_time += 10
                
                if wait_time >= max_wait:
                    print(f"   ⚠️  视频生成超时（{max_wait}秒）")
                    
            elif response.status_code == 400:
                error_data = response.json()
                print(f"   ❌ 请求错误: {error_data}")
            elif response.status_code == 401:
                print(f"   ❌ API密钥无效")
            elif response.status_code == 429:
                print(f"   ⚠️  请求频率限制")
            else:
                print(f"   ❌ HTTP错误: {response.status_code}")
                print(f"   响应: {response.text[:200]}")
                
        else:
            print(f"   ⚠️  未获取到数字人形象，可能API权限问题")
            
    elif response.status_code == 401:
        print(f"   ❌ API密钥无效 (HTTP 401)")
    elif response.status_code == 403:
        print(f"   ❌ 权限不足 (HTTP 403)")
    elif response.status_code == 429:
        print(f"   ⚠️  请求频率限制 (HTTP 429)")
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
print("✅ HeyGen API测试完成")
print("=" * 60)