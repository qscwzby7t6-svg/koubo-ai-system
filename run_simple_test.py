#!/usr/bin/env python3
"""简单集成测试"""
import os
import sys

# 加载环境变量
from dotenv import load_dotenv
load_dotenv()

# 确保项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

print("🧪 AI口播智能体 - 简单集成测试")
print("=" * 60)

# 1. 检查环境变量
print("1. 检查环境变量...")
keys = ["DEEPSEEK_API_KEY", "FISH_AUDIO_API_KEY", "HEYGEN_API_KEY"]
for key in keys:
    value = os.getenv(key)
    if value:
        masked = value[:8] + "..." + value[-8:] if len(value) > 16 else "***"
        print(f"  ✅ {key}: {masked}")
    else:
        print(f"  ❌ {key}: 未设置")

# 2. 测试LLM客户端
print("\n2. 测试LLM客户端...")
try:
    from src.common.llm_client import LLMClient
    llm = LLMClient(provider="deepseek")
    print(f"  ✅ LLM客户端初始化成功: {llm.provider}")
    
    # 测试API连接
    print("  ⏳ 测试DeepSeek API连接...")
    try:
        # 发送简单的测试请求
        test_response = llm.chat_simple("请回复'测试成功'")
        print(f"  ✅ API连接成功: {test_response[:50]}...")
    except Exception as e:
        print(f"  ❌ API连接失败: {e}")
        
except Exception as e:
    print(f"  ❌ LLM客户端初始化失败: {e}")

# 3. 测试语义改写器
print("\n3. 测试语义改写器...")
try:
    from src.script_processor.semantic_rewriter import SemanticRewriter
    rewriter = SemanticRewriter()
    print(f"  ✅ 语义改写器初始化成功")
    
    # 测试短文本改写
    test_text = "今天天气真好，适合出去玩。"
    print(f"  ⏳ 测试文案改写: '{test_text}'")
    
    try:
        result = rewriter.rewrite(test_text, style="casual")
        print(f"  ✅ 文案改写成功")
        print(f"     原文: {result['original']}")
        print(f"     改写后: {result['rewritten'][:50]}...")
        print(f"     长度: {result['original_length']} → {result['rewritten_length']}")
    except Exception as e:
        print(f"  ❌ 文案改写失败: {e}")
        
except Exception as e:
    print(f"  ❌ 语义改写器初始化失败: {e}")

# 4. 测试TTS客户端
print("\n4. 测试TTS客户端...")
try:
    from src.audio_processor.tts_client import TTSClient
    tts = TTSClient(provider="fish_audio")
    print(f"  ✅ TTS客户端初始化成功: {tts.provider}")
    
    # 测试TTS合成
    test_text = "这是一个测试语音合成的短句。"
    output_path = "/tmp/test_tts.mp3"
    print(f"  ⏳ 测试语音合成: '{test_text}'")
    
    try:
        success = tts.synthesize(test_text, output_path)
        if success and os.path.exists(output_path):
            size = os.path.getsize(output_path)
            print(f"  ✅ 语音合成成功: {output_path} ({size} bytes)")
        else:
            print(f"  ⚠️  语音合成降级到edge-tts")
    except Exception as e:
        print(f"  ❌ 语音合成失败: {e}")
        
except Exception as e:
    print(f"  ❌ TTS客户端初始化失败: {e}")

print("\n" + "=" * 60)
print("✅ 简单集成测试完成")
print("=" * 60)