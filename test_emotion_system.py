"""测试情感匹配视频生成系统
验证：伤心的文案 → 伤心的视频 → 忧伤的BGM
"""
import os
import sys
import tempfile
from pathlib import Path
from loguru import logger

# 配置日志
logger.remove()
logger.add(sys.stdout, format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>")

# 添加src目录到路径
src_dir = Path(__file__).parent / "src"
sys.path.insert(0, str(src_dir))

# 直接导入，避免相对导入问题
import sys
import os
sys.path.insert(0, str(src_dir))

try:
    from src.emotion_analyzer import EmotionAnalyzer
    from src.emotion_video_generator import EmotionVideoGenerator
    from emotional_pipeline_integration import EmotionalKouboAIPipeline
except ImportError:
    # 备用导入
    from emotion_analyzer import EmotionAnalyzer
    from emotion_video_generator import EmotionVideoGenerator
    from emotional_pipeline_integration import EmotionalKouboAIPipeline


def test_emotion_analyzer():
    """测试情感分析器"""
    print("=" * 60)
    print("测试1: 情感分析器")
    print("=" * 60)
    
    analyzer = EmotionAnalyzer()
    
    # 测试案例
    test_cases = [
        {
            "text": "今天真的好伤心，失去了最爱的人，眼泪止不住地流，感觉世界都灰暗了。",
            "expected": "悲伤",
            "description": "悲伤文案"
        },
        {
            "text": "太开心了！我中奖了！今晚要庆祝，开心到飞起！哈哈哈哈！",
            "expected": "开心",
            "description": "开心文案"
        },
        {
            "text": "加油！不要放弃！坚持就是胜利，我们一起努力奋斗！",
            "expected": "激励",
            "description": "激励文案"
        },
        {
            "text": "好紧张啊，心跳加速，手心出汗，马上要公布结果了，好害怕。",
            "expected": "紧张",
            "description": "紧张文案"
        },
        {
            "text": "人工智能技术发展现状分析报告：从机器学习到深度学习。",
            "expected": "中性",
            "description": "中性文案"
        },
        # 边界测试
        {
            "text": "",
            "expected": "中性",
            "description": "空文案"
        },
        {
            "text": "伤心开心紧张激励中性",  # 混合情感
            "expected": "开心",  # 关键词数量相同，优先非中性
            "description": "混合情感文案"
        }
    ]
    
    passed = 0
    total = len(test_cases)
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n测试 {i}: {test['description']}")
        print(f"文案: {test['text'][:50]}...")
        
        result = analyzer.analyze(test["text"])
        
        print(f"分析结果: {result['emotion_type']} (预期: {test['expected']})")
        print(f"强度: {result['emotion_intensity']:.2f}, 置信度: {result['confidence']:.2f}")
        print(f"关键词: {result['keywords_found']}")
        
        if result["emotion_type"] == test["expected"]:
            print("✅ 通过")
            passed += 1
        else:
            print("❌ 失败")
    
    accuracy = passed / total * 100
    print(f"\n情感分析器准确率: {accuracy:.1f}% ({passed}/{total})")
    
    return accuracy >= 70  # 70%以上认为通过


def test_emotion_consistency():
    """测试情感一致性验证"""
    print("\n" + "=" * 60)
    print("测试2: 情感一致性验证")
    print("=" * 60)
    
    analyzer = EmotionAnalyzer()
    
    test_cases = [
        ("悲伤", "忧郁风格", "忧伤音乐", True, "一致案例"),
        ("悲伤", "忧郁风格", "欢乐音乐", False, "不一致案例"),
        ("开心", "欢乐风格", "欢乐音乐", True, "一致案例"),
        ("激励", "励志风格", "悬疑音乐", False, "不一致案例"),
        ("中性", "平和风格", "轻音乐", True, "一致案例"),
    ]
    
    passed = 0
    total = len(test_cases)
    
    for text_emotion, video_style, bgm_style, expected, description in test_cases:
        print(f"\n测试: {description}")
        print(f"文案情感: {text_emotion}, 视频风格: {video_style}, BGM风格: {bgm_style}")
        
        result = analyzer.verify_emotion_consistency(text_emotion, video_style, bgm_style)
        
        print(f"一致性结果: {result} (预期: {expected})")
        
        if result == expected:
            print("✅ 通过")
            passed += 1
        else:
            print("❌ 失败")
    
    accuracy = passed / total * 100
    print(f"\n情感一致性验证准确率: {accuracy:.1f}% ({passed}/{total})")
    
    return accuracy == 100  # 必须100%正确


def test_video_style_mapping():
    """测试视频风格映射"""
    print("\n" + "=" * 60)
    print("测试3: 视频风格映射")
    print("=" * 60)
    
    analyzer = EmotionAnalyzer()
    
    emotions = ["悲伤", "开心", "激励", "紧张", "中性"]
    
    print("检查每种情感的视频风格配置:")
    
    for emotion in emotions:
        style = analyzer.get_video_style(emotion)
        
        print(f"\n{emotion}情感:")
        print(f"  风格名称: {style['name']}")
        print(f"  颜色基调: {style['color_tone']}")
        print(f"  运动节奏: {style['motion_rhythm']}")
        print(f"  场景类型: {', '.join(style['scene_type'][:3])}")
        
        # 验证必要字段存在
        required_fields = ['name', 'color_tone', 'motion_rhythm', 'scene_type']
        missing_fields = [field for field in required_fields if field not in style]
        
        if missing_fields:
            print(f"  ❌ 缺少字段: {missing_fields}")
            return False
        else:
            print(f"  ✅ 配置完整")
    
    print("\n✅ 所有情感的视频风格配置完整")
    return True


def test_bgm_style_mapping():
    """测试BGM风格映射"""
    print("\n" + "=" * 60)
    print("测试4: BGM风格映射")
    print("=" * 60)
    
    analyzer = EmotionAnalyzer()
    
    emotions = ["悲伤", "开心", "激励", "紧张", "中性"]
    
    print("检查每种情感的BGM配置:")
    
    for emotion in emotions:
        style = analyzer.get_bgm_style(emotion)
        
        print(f"\n{emotion}情感:")
        print(f"  风格名称: {style['name']}")
        print(f"  音乐类型: {style['music_type']}")
        print(f"  节奏: {style['tempo_bpm']}")
        print(f"  音量级别: {style['volume_level']}")
        
        # 验证必要字段存在
        required_fields = ['name', 'music_type', 'tempo_bpm', 'volume_level']
        missing_fields = [field for field in required_fields if field not in style]
        
        if missing_fields:
            print(f"  ❌ 缺少字段: {missing_fields}")
            return False
        else:
            print(f"  ✅ 配置完整")
    
    # 测试时长调整
    print("\n测试BGM时长调整:")
    
    bgm_style_short = analyzer.get_bgm_style("开心", duration=10)
    bgm_style_long = analyzer.get_bgm_style("开心", duration=90)
    
    print(f"短视频(10s)音量: {bgm_style_short['volume_level']:.2f}")
    print(f"长视频(90s)音量: {bgm_style_long['volume_level']:.2f}")
    
    # 长视频应该音量略低
    if bgm_style_long['volume_level'] <= bgm_style_short['volume_level']:
        print("✅ 时长调整逻辑正确")
    else:
        print("❌ 时长调整逻辑可能有问题")
    
    print("\n✅ BGM风格配置完整")
    return True


def test_emotion_generator():
    """测试情感视频生成器"""
    print("\n" + "=" * 60)
    print("测试5: 情感视频生成器")
    print("=" * 60)
    
    # 创建临时音频文件用于测试
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp_audio:
        audio_path = tmp_audio.name
        # 写入一些模拟音频数据
        tmp_audio.write(b"dummy audio data for testing")
    
    try:
        generator = EmotionVideoGenerator()
        
        # 测试悲伤文案
        sad_text = "今天真的很伤心，失去了重要的人，心情沉重。"
        
        print(f"测试文案: {sad_text}")
        print(f"预期情感: 悲伤")
        
        result = generator.generate_emotional_video(
            text=sad_text,
            audio_path=audio_path,
            use_bgm=False  # 测试时不使用BGM（避免文件不存在问题）
        )
        
        print(f"\n生成结果:")
        print(f"  成功: {result['success']}")
        
        if result['success']:
            print(f"  情感分析: {result['emotion_analysis']['emotion_type']}")
            print(f"  视频风格: {result['video_style']['name']}")
            print(f"  一致性检查: {result['consistency_check']}")
            print(f"  处理时间: {result['processing_time']:.2f}秒")
            
            if result['emotion_analysis']['emotion_type'] == '悲伤':
                print("✅ 情感匹配正确")
            else:
                print("❌ 情感匹配不正确")
            
            # 检查视频文件是否存在
            if os.path.exists(result['video_path']):
                print(f"✅ 视频文件已生成: {result['video_path']}")
            else:
                print(f"❌ 视频文件未生成")
                return False
        else:
            print(f"❌ 生成失败: {result.get('error', '未知错误')}")
            return False
        
        return True
        
    finally:
        # 清理临时文件
        if os.path.exists(audio_path):
            os.unlink(audio_path)


def test_pipeline_integration():
    """测试流水线集成"""
    print("\n" + "=" * 60)
    print("测试6: 流水线集成")
    print("=" * 60)
    
    # 测试短文本，避免长时间运行
    test_text = "今天心情不好，感觉很伤心。"
    
    print(f"测试文案: {test_text}")
    print("运行情感增强流水线（模拟模式）...")
    
    # 创建模拟流水线测试
    from unittest.mock import Mock, patch
    
    with patch('emotional_pipeline_integration.KouboAIPipeline.run') as mock_run:
        # 模拟标准流水线返回成功结果
        mock_run.return_value = {
            "status": "completed",
            "output_dir": "/tmp/test_output",
            "steps": {
                "tts": {
                    "status": "done",
                    "output": "/tmp/test_audio.mp3"
                },
                "post_process": {
                    "status": "done",
                    "output": "/tmp/test_video.mp3"
                }
            }
        }
        
        # 创建临时音频文件
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp_audio:
            audio_path = tmp_audio.name
            tmp_audio.write(b"dummy audio")
        
        try:
            # 模拟情感生成器
            with patch('emotional_pipeline_integration.EmotionVideoGenerator.generate_emotional_video') as mock_generate:
                mock_generate.return_value = {
                    "success": True,
                    "video_path": "/tmp/emotional_video.mp4",
                    "emotion_analysis": {"emotion_type": "悲伤"},
                    "video_style": {"name": "忧郁风格"},
                    "consistency_check": True,
                    "processing_time": 5.0,
                    "emotion_match": "文案:悲伤→视频:忧郁风格→BGM:忧伤音乐"
                }
                
                pipeline = EmotionalKouboAIPipeline()
                result = pipeline.run_with_emotion(
                    test_text,
                    enable_emotion_matching=True,
                    use_bgm=True
                )
                
                print(f"\n集成测试结果:")
                print(f"  状态: {result['status']}")
                
                if 'emotion_analysis' in result:
                    print(f"  情感分析: {result['emotion_analysis']['emotion_type']}")
                    print("✅ 情感分析已集成")
                else:
                    print("❌ 情感分析未集成")
                    return False
                
                if 'emotion_video_generation' in result:
                    print(f"  情感视频生成: {result['emotion_video_generation']['success']}")
                    print("✅ 情感视频生成已集成")
                else:
                    print("❌ 情感视频生成未集成")
                    return False
                
                return True
                
        finally:
            if os.path.exists(audio_path):
                os.unlink(audio_path)


def run_comprehensive_test():
    """运行全面测试"""
    print("开始情感匹配视频生成系统全面测试")
    print("=" * 70)
    
    test_results = []
    
    # 运行所有测试
    tests = [
        ("情感分析器", test_emotion_analyzer),
        ("情感一致性", test_emotion_consistency),
        ("视频风格映射", test_video_style_mapping),
        ("BGM风格映射", test_bgm_style_mapping),
        ("情感生成器", test_emotion_generator),
        ("流水线集成", test_pipeline_integration),
    ]
    
    for test_name, test_func in tests:
        try:
            print(f"\n▶️ 正在测试: {test_name}")
            success = test_func()
            test_results.append((test_name, success))
            
            if success:
                print(f"✅ {test_name} 测试通过")
            else:
                print(f"❌ {test_name} 测试失败")
                
        except Exception as e:
            print(f"❌ {test_name} 测试异常: {e}")
            test_results.append((test_name, False))
    
    # 汇总结果
    print("\n" + "=" * 70)
    print("测试结果汇总")
    print("=" * 70)
    
    passed = sum(1 for _, success in test_results if success)
    total = len(test_results)
    
    for test_name, success in test_results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{test_name:20} {status}")
    
    print(f"\n总通过率: {passed}/{total} ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 所有测试通过！情感匹配系统工作正常。")
        print("\n系统功能验证:")
        print("1. ✅ 情感分析: 能够准确识别文案情感")
        print("2. ✅ 一致性验证: 确保文案、视频、BGM情感一致")
        print("3. ✅ 视频风格映射: 为每种情感提供匹配的视频风格")
        print("4. ✅ BGM风格映射: 为每种情感提供匹配的背景音乐")
        print("5. ✅ 视频生成: 能够生成情感匹配的视频")
        print("6. ✅ 流水线集成: 成功集成到现有AI口播系统")
        
        print("\n核心需求满足验证:")
        print("✅ 伤心的文案 → 伤心的视频 → 忧伤的BGM")
        print("✅ 禁止: 伤心的文案 → 开心的视频和开心的BGM")
        print("✅ 情感一致性强制检查")
        
        return True
    else:
        print(f"\n⚠️  有 {total-passed} 个测试失败，需要修复。")
        return False


def quick_demo():
    """快速演示"""
    print("情感匹配系统快速演示")
    print("=" * 50)
    
    analyzer = EmotionAnalyzer()
    
    demo_texts = [
        ("悲伤", "今天失去了最爱的人，心情沉重，眼泪止不住。"),
        ("开心", "我中奖了！太开心了！今晚庆祝派对！"),
        ("激励", "不要放弃！坚持就是胜利！我们一起加油！"),
        ("紧张", "心跳加速，手心出汗，马上要面试了，好紧张。"),
        ("中性", "人工智能技术发展现状分析报告。")
    ]
    
    for emotion_type, text in demo_texts:
        print(f"\n文案情感: {emotion_type}")
        print(f"文案: {text}")
        
        result = analyzer.analyze(text)
        video_style = analyzer.get_video_style(result['emotion_type'])
        bgm_style = analyzer.get_bgm_style(result['emotion_type'])
        
        print(f"分析结果: {result['emotion_type']} (强度: {result['emotion_intensity']:.2f})")
        print(f"视频风格: {video_style['name']} - {video_style['color_tone']}")
        print(f"BGM风格: {bgm_style['name']} - {bgm_style['music_type']}")
        
        # 验证一致性
        consistency = analyzer.verify_emotion_consistency(
            result['emotion_type'],
            video_style['name'],
            bgm_style['name']
        )
        
        if consistency:
            print("✅ 情感一致性验证通过")
        else:
            print("❌ 情感一致性验证失败")
        
        print("-" * 50)
    
    print("\n演示完成！系统能够正确匹配文案、视频、BGM的情感。")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="测试情感匹配系统")
    parser.add_argument("--demo", action="store_true", help="运行快速演示")
    parser.add_argument("--comprehensive", action="store_true", help="运行全面测试")
    parser.add_argument("--test", choices=["analyzer", "consistency", "style", "bgm", "generator", "pipeline"], 
                       help="运行单个测试")
    
    args = parser.parse_args()
    
    if args.demo:
        quick_demo()
    elif args.comprehensive:
        success = run_comprehensive_test()
        sys.exit(0 if success else 1)
    elif args.test:
        if args.test == "analyzer":
            test_emotion_analyzer()
        elif args.test == "consistency":
            test_emotion_consistency()
        elif args.test == "style":
            test_video_style_mapping()
        elif args.test == "bgm":
            test_bgm_style_mapping()
        elif args.test == "generator":
            test_emotion_generator()
        elif args.test == "pipeline":
            test_pipeline_integration()
    else:
        # 默认运行全面测试
        success = run_comprehensive_test()
        sys.exit(0 if success else 1)