"""API集成测试 - 需要有效的API Key"""
import sys
import os
sys.path.insert(0, "/workspace/koubo-ai/src")
os.environ.setdefault("CONFIG_PATH", "/workspace/koubo-ai/config/settings.yaml")

def test_deepseek_rewrite():
    """测试DeepSeek API仿写"""
    print("测试DeepSeek API语义仿写...")
    
    if not os.getenv("DEEPSEEK_API_KEY") or os.getenv("DEEPSEEK_API_KEY").startswith("sk-xxxx"):
        print("⚠️  跳过: 未配置有效的DEEPSEEK_API_KEY")
        return
    
    try:
        from script_processor.semantic_rewriter import SemanticRewriter
        rewriter = SemanticRewriter()
    except Exception as e:
        print(f"❌ SemanticRewriter初始化失败: {e}")
        return
    
    test_text = "今天给大家分享一个特别实用的方法，可以帮助你快速提升工作效率。这个方法其实很简单，就是利用AI工具来自动化处理日常的重复性任务。很多人不知道的是，只要花10分钟设置好，每天就能节省至少2小时的工作时间。"
    
    try:
        result = rewriter.rewrite(test_text, style="viral")
        
        print(f"原文 ({result['original_length']}字):")
        print(result['original'][:100] + "...")
        print(f"\n仿写 ({result['rewritten_length']}字):")
        print(result['rewritten'][:200] + "...")
        
        # 基本验证
        if result['rewritten'] != result['original']:
            print("\n✅ 仿写成功：输出与原文不同")
        else:
            print("\n❌ 仿写失败：输出与原文相同")
        
        if abs(result['rewritten_length'] - result['original_length']) / result['original_length'] < 0.5:
            print("✅ 长度合理：偏差在50%以内")
        else:
            print("⚠️  长度偏差较大")
            
    except Exception as e:
        print(f"❌ API调用失败: {e}")

if __name__ == "__main__":
    test_deepseek_rewrite()
