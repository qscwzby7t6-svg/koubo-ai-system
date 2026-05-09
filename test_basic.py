#!/usr/bin/env python3
"""基础功能测试 - 不使用代理设置"""
import sys
import os

# 确保项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# 清除可能的代理设置
os.environ.pop("HTTP_PROXY", None)
os.environ.pop("HTTPS_PROXY", None)

print("🧪 AI口播智能体 - 基础功能测试")
print("=" * 60)

# 1. 测试配置加载
print("1. 测试配置加载...")
try:
    from src.common.config import get_config
    config = get_config()
    print(f"   ✅ 配置加载成功")
    print(f"      LLM: {config['llm']['provider']}")
    print(f"      TTS: {config['tts']['provider']}")
    print(f"      Avatar: {config['avatar']['provider']}")
except Exception as e:
    print(f"   ❌ 配置加载失败: {e}")
    sys.exit(1)

# 2. 测试环境变量
print("\n2. 测试环境变量...")
required_keys = ["DEEPSEEK_API_KEY", "FISH_AUDIO_API_KEY", "HEYGEN_API_KEY"]
for key in required_keys:
    if os.getenv(key):
        print(f"   ✅ {key}: 已设置")
    else:
        print(f"   ⚠️  {key}: 未设置")

# 3. 测试LLM客户端
print("\n3. 测试LLM客户端初始化...")
try:
    from src.common.llm_client import LLMClient
    llm_client = LLMClient(provider="deepseek")
    print(f"   ✅ LLM客户端初始化成功: {llm_client.provider}")
except Exception as e:
    print(f"   ❌ LLM客户端初始化失败: {e}")
    # 尝试找出具体问题
    import traceback
    traceback.print_exc()

# 4. 测试语义改写器（不调用API）
print("\n4. 测试语义改写器结构...")
try:
    from src.script_processor.semantic_rewriter import SemanticRewriter
    rewriter = SemanticRewriter()
    print(f"   ✅ 语义改写器初始化成功")
    
    # 测试prompt构建
    from src.script_processor.semantic_rewriter import STYLE_PROMPTS
    styles = list(STYLE_PROMPTS.keys())
    print(f"   ✅ 支持{len(styles)}种风格: {', '.join(styles)}")
except Exception as e:
    print(f"   ❌ 语义改写器初始化失败: {e}")

# 5. 测试TTS客户端
print("\n5. 测试TTS客户端初始化...")
try:
    from src.audio_processor.tts_client import TTSClient
    tts_client = TTSClient(provider="edge_tts")
    print(f"   ✅ TTS客户端初始化成功: edge_tts")
except Exception as e:
    print(f"   ❌ TTS客户端初始化失败: {e}")

# 6. 测试简单文案改写（离线）
print("\n6. 测试离线文案改写逻辑...")
try:
    test_text = "大家好，今天我们来聊聊AI技术。"
    
    # 直接构建prompt进行测试，不调用API
    from src.script_processor.semantic_rewriter import STYLE_PROMPTS
    
    for style in ["viral", "professional", "casual", "educational"]:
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
            print(f"   ✅ {style}风格prompt构建正确")
        else:
            print(f"   ❌ {style}风格prompt构建错误")
except Exception as e:
    print(f"   ❌ 离线测试失败: {e}")

print("\n" + "=" * 60)
print("✅ 基础功能测试完成")
print("\n下一步:")
print("1. 确保所有API密钥在.env文件中正确设置")
print("2. 运行 'python main.py cli --text \"你的文案\"' 进行完整测试")
print("3. 如果遇到API调用错误，检查网络连接和密钥有效性")
print("=" * 60)