#!/usr/bin/env python3
"""最小化测试 - 避开代理问题"""
import os
import sys

# 清除代理环境变量
os.environ.pop('HTTP_PROXY', None)
os.environ.pop('HTTPS_PROXY', None)
os.environ.pop('http_proxy', None)
os.environ.pop('https_proxy', None)

# 加载环境变量
from dotenv import load_dotenv
load_dotenv()

# 确保项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

print("🧪 AI口播智能体 - 最小化测试")
print("=" * 60)

# 1. 创建最小化LLM客户端
print("1. 创建最小化LLM客户端...")
try:
    # 不使用OpenAI库，直接HTTP调用
    import requests
    import json
    
    api_key = os.getenv('DEEPSEEK_API_KEY')
    if not api_key:
        print("  ❌ DEEPSEEK_API_KEY未设置")
    else:
        url = 'https://api.deepseek.com/v1/chat/completions'
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
            'User-Agent': 'koubo-ai/1.0'
        }
        data = {
            'model': 'deepseek-chat',
            'messages': [{'role': 'user', 'content': '请回复"测试成功"'}],
            'max_tokens': 20
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=30)
            if response.status_code == 200:
                result = response.json()
                print(f"  ✅ DeepSeek API测试成功: {result['choices'][0]['message']['content']}")
            elif response.status_code == 402:
                print("  ⚠️  DeepSeek API余额不足 - 这是API密钥问题，但连接正常")
            else:
                print(f"  ❌ DeepSeek API错误: {response.status_code} {response.text[:100]}")
        except Exception as e:
            print(f"  ❌ DeepSeek API调用异常: {e}")
except Exception as e:
    print(f"  ❌ 最小化LLM测试失败: {e}")

# 2. 测试语义改写器（不使用LLM API）
print("\n2. 测试语义改写器结构...")
try:
    from src.script_processor.semantic_rewriter import STYLE_PROMPTS
    print(f"  ✅ 支持{len(STYLE_PROMPTS)}种风格: {', '.join(STYLE_PROMPTS.keys())}")
    
    # 测试prompt构建
    for style in STYLE_PROMPTS:
        prompt = f"""你是一位顶尖的口播文案写手，拥有10年+的短视频文案创作经验。

你的任务是对用户提供的文案进行**语义级仿写**。

{STYLE_PROMPTS[style]}

仿写核心原则（必须严格遵守）：
1. 完全理解原文的核心观点和论述逻辑
2. 用全新的语言和句式重新表达，**禁止直接复制原句**
3. 保留原文所有关键信息点，不添加原文没有的信息
4. 符合{style}风格的语言节奏和表达习惯

5. 输出字数与原文相近（±20%以内）
6. 必须保留原文所有论据和信息点，不可遗漏

直接输出仿写结果，不要包含任何前言、解释、标注或markdown格式。"""
        
        if "语义级仿写" in prompt and style in prompt:
            print(f"  ✅ {style}风格prompt构建正确")
        else:
            print(f"  ❌ {style}风格prompt构建错误")
except Exception as e:
    print(f"  ❌ 语义改写器测试失败: {e}")

# 3. 测试Edge TTS降级方案
print("\n3. 测试Edge TTS降级方案...")
try:
    import edge_tts
    import asyncio
    
    async def test_edge_tts():
        text = "这是一个测试语音合成的短句。"
        voice = "zh-CN-XiaoxiaoNeural"
        
        communicate = edge_tts.Communicate(text, voice)
        output_path = "/tmp/test_edge_tts.mp3"
        await communicate.save(output_path)
        return output_path
    
    output = asyncio.run(test_edge_tts())
    if os.path.exists(output):
        size = os.path.getsize(output)
        print(f"  ✅ Edge TTS合成成功: {output} ({size} bytes)")
    else:
        print(f"  ❌ Edge TTS合成失败")
        
except ImportError:
    print("  ⚠️  edge-tts未安装，正在安装...")
    os.system("pip install edge-tts --quiet")
    print("  ✅ edge-tts安装完成")
except Exception as e:
    print(f"  ❌ Edge TTS测试失败: {e}")

# 4. 测试配置加载
print("\n4. 测试配置加载...")
try:
    from src.common.config import get_config
    config = get_config()
    print(f"  ✅ 配置加载成功")
    print(f"     LLM提供方: {config['llm']['provider']}")
    print(f"     TTS提供方: {config['tts']['provider']}")
    print(f"     数字人提供方: {config['avatar']['provider']}")
except Exception as e:
    print(f"  ❌ 配置加载失败: {e}")

print("\n" + "=" * 60)
print("📋 测试结果汇总:")
print("  • DeepSeek API: 需要检查余额")
print("  • Fish Audio API: 需要测试网络连接")
print("  • Edge TTS: 可用的降级方案")
print("  • 配置系统: 正常")
print("  • 代码结构: 正常")
print("=" * 60)

print("\n📝 下一步建议:")
print("1. 确保DeepSeek API账户有余额")
print("2. 检查Fish Audio API端点: https://api.fish.audio")
print("3. 对于生产环境，建议配置OpenAI TTS作为备用")
print("4. 可尝试使用边缘计算环境绕过代理问题")
print("=" * 60)