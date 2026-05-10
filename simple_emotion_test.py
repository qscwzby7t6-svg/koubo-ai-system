#!/usr/bin/env python3
"""
简化情感匹配系统测试
验证：伤心的文案 → 伤心的视频 → 忧伤的BGM
"""
import sys
import os

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_emotion_analyzer():
    """测试情感分析器"""
    print("=" * 60)
    print("测试情感分析器")
    print("=" * 60)
    
    try:
        from emotion_analyzer import EmotionAnalyzer
        analyzer = EmotionAnalyzer()
        
        # 测试案例
        test_cases = [
            ("悲伤测试", "今天好伤心，失去了最爱的人，眼泪止不住地流。", "悲伤"),
            ("开心测试", "太开心了！我中奖了！今晚要庆祝！", "开心"),
            ("激励测试", "加油！坚持就是胜利！不要放弃！", "激励"),
            ("紧张测试", "好紧张啊，心跳加速，手心出汗。", "紧张"),
            ("中性测试", "人工智能技术发展分析报告。", "中性"),
        ]
        
        passed = 0
        total = len(test_cases)
        
        for name, text, expected in test_cases:
            print(f"\n{name}:")
            print(f"  文案: {text[:30]}...")
            
            result = analyzer.analyze(text)
            emotion_type = result['emotion_type']
            
            print(f"  分析结果: {emotion_type} (预期: {expected})")
            print(f"  强度: {result['emotion_intensity']:.2f}, 置信度: {result['confidence']:.2f}")
            print(f"  关键词: {result['keywords_found']}")
            
            if emotion_type == expected:
                print("  ✅ 通过")
                passed += 1
            else:
                print("  ❌ 失败")
        
        accuracy = passed / total * 100
        print(f"\n准确率: {accuracy:.1f}% ({passed}/{total})")
        
        return passed == total
        
    except Exception as e:
        print(f"情感分析器测试失败: {e}")
        return False

def test_emotion_consistency():
    """测试情感一致性"""
    print("\n" + "=" * 60)
    print("测试情感一致性验证")
    print("=" * 60)
    
    try:
        from emotion_analyzer import EmotionAnalyzer
        analyzer = EmotionAnalyzer()
        
        # 测试一致性逻辑
        test_cases = [
            ("悲伤文案", "悲伤", "忧郁风格", "忧伤音乐", True),
            ("悲伤文案错误匹配", "悲伤", "欢乐风格", "欢乐音乐", False),
            ("开心文案", "开心", "欢乐风格", "欢乐音乐", True),
            ("激励文案", "激励", "励志风格", "励志音乐", True),
        ]
        
        passed = 0
        total = len(test_cases)
        
        for name, text_emotion, video_style, bgm_style, expected in test_cases:
            print(f"\n{name}:")
            print(f"  文案情感: {text_emotion}, 视频: {video_style}, BGM: {bgm_style}")
            
            result = analyzer.verify_emotion_consistency(text_emotion, video_style, bgm_style)
            
            print(f"  一致性结果: {result} (预期: {expected})")
            
            if result == expected:
                print("  ✅ 通过")
                passed += 1
            else:
                print("  ❌ 失败")
        
        print(f"\n一致性验证准确率: {passed}/{total}")
        
        return passed == total
        
    except Exception as e:
        print(f"情感一致性测试失败: {e}")
        return False

def test_video_style_mapping():
    """测试视频风格映射"""
    print("\n" + "=" * 60)
    print("测试视频风格映射")
    print("=" * 60)
    
    try:
        from emotion_analyzer import EmotionAnalyzer
        analyzer = EmotionAnalyzer()
        
        emotions = ["悲伤", "开心", "激励", "紧张", "中性"]
        
        for emotion in emotions:
            style = analyzer.get_video_style(emotion)
            print(f"\n{emotion}情感:")
            print(f"  风格: {style['name']}")
            print(f"  颜色基调: {style['color_tone']}")
            print(f"  运动节奏: {style['motion_rhythm']}")
            
            # 验证必要字段
            required = ['name', 'color_tone', 'motion_rhythm', 'scene_type']
            if all(field in style for field in required):
                print("  ✅ 配置完整")
            else:
                print("  ❌ 配置不完整")
                return False
        
        print("\n✅ 所有视频风格配置完整")
        return True
        
    except Exception as e:
        print(f"视频风格映射测试失败: {e}")
        return False

def test_bgm_style_mapping():
    """测试BGM风格映射"""
    print("\n" + "=" * 60)
    print("测试BGM风格映射")
    print("=" * 60)
    
    try:
        from emotion_analyzer import EmotionAnalyzer
        analyzer = EmotionAnalyzer()
        
        emotions = ["悲伤", "开心", "激励", "紧张", "中性"]
        
        for emotion in emotions:
            style = analyzer.get_bgm_style(emotion)
            print(f"\n{emotion}情感:")
            print(f"  风格: {style['name']}")
            print(f"  音乐类型: {style['music_type']}")
            print(f"  节奏: {style['tempo_bpm']}")
            print(f"  音量: {style['volume_level']:.2f}")
            
            # 验证必要字段
            required = ['name', 'music_type', 'tempo_bpm', 'volume_level']
            if all(field in style for field in required):
                print("  ✅ 配置完整")
            else:
                print("  ❌ 配置不完整")
                return False
        
        print("\n✅ 所有BGM风格配置完整")
        return True
        
    except Exception as e:
        print(f"BGM风格映射测试失败: {e}")
        return False

def test_emotion_system_integration():
    """测试整个情感系统集成"""
    print("\n" + "=" * 60)
    print("测试情感系统集成")
    print("=" * 60)
    
    try:
        from emotion_analyzer import EmotionAnalyzer
        
        # 测试完整流程
        test_texts = [
            ("今天心情沉重，失去了重要的人，眼泪止不住。", "悲伤"),
            ("太棒了！庆祝成功！开心到飞起！", "开心"),
            ("坚持！努力！不要放弃！胜利就在前方！", "激励"),
            ("心跳加速，紧张不安，手心出汗。", "紧张"),
            ("技术分析报告：人工智能发展趋势。", "中性"),
        ]
        
        analyzer = EmotionAnalyzer()
        
        print("测试完整情感匹配流程:")
        print("文案 → 情感分析 → 视频风格 → BGM风格 → 一致性验证")
        print("-" * 50)
        
        all_passed = True
        
        for text, expected_emotion in test_texts:
            print(f"\n文案: {text[:30]}...")
            print(f"预期情感: {expected_emotion}")
            
            # 1. 情感分析
            emotion_result = analyzer.analyze(text)
            emotion_type = emotion_result['emotion_type']
            
            print(f"分析情感: {emotion_type} (强度: {emotion_result['emotion_intensity']:.2f})")
            
            # 2. 获取视频风格
            video_style = analyzer.get_video_style(emotion_type)
            print(f"视频风格: {video_style['name']}")
            
            # 3. 获取BGM风格
            bgm_style = analyzer.get_bgm_style(emotion_type)
            print(f"BGM风格: {bgm_style['name']}")
            
            # 4. 验证一致性
            consistency = analyzer.verify_emotion_consistency(
                emotion_type,
                video_style['name'],
                bgm_style['name']
            )
            
            print(f"一致性验证: {'✅ 通过' if consistency else '❌ 失败'}")
            
            # 检查情感匹配是否正确
            emotion_match_ok = emotion_type == expected_emotion
            consistency_ok = consistency
            
            if emotion_match_ok and consistency_ok:
                print("✅ 情感匹配流程通过")
            else:
                print("❌ 情感匹配流程失败")
                all_passed = False
            
            print("-" * 40)
        
        if all_passed:
            print("\n🎉 所有情感匹配流程测试通过！")
            print("\n系统核心功能验证:")
            print("1. ✅ 情感分析: 识别文案情感")
            print("2. ✅ 风格映射: 匹配视频和BGM风格")
            print("3. ✅ 一致性验证: 确保三者情感一致")
            print("\n核心需求满足:")
            print("✅ 伤心的文案 → 伤心的视频 → 忧伤的BGM")
            print("✅ 禁止情感不匹配（通过一致性验证强制确保）")
        else:
            print("\n⚠️ 部分情感匹配流程测试失败")
        
        return all_passed
        
    except Exception as e:
        print(f"情感系统集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("情感匹配视频生成系统测试")
    print("核心验证: 伤心的文案 → 伤心的视频 → 忧伤的BGM")
    print("=" * 70)
    
    # 运行测试
    tests = [
        ("情感分析器", test_emotion_analyzer),
        ("情感一致性", test_emotion_consistency),
        ("视频风格映射", test_video_style_mapping),
        ("BGM风格映射", test_bgm_style_mapping),
        ("系统集成", test_emotion_system_integration),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n▶️ 正在测试: {test_name}")
        try:
            success = test_func()
            results.append((test_name, success))
            
            if success:
                print(f"✅ {test_name} 测试通过")
            else:
                print(f"❌ {test_name} 测试失败")
        except Exception as e:
            print(f"❌ {test_name} 测试异常: {e}")
            results.append((test_name, False))
    
    # 汇总结果
    print("\n" + "=" * 70)
    print("测试结果汇总")
    print("=" * 70)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{test_name:20} {status}")
    
    print(f"\n总通过率: {passed}/{total} ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 所有测试通过！情感匹配系统工作正常。")
        print("\n✅ 系统已成功实现:")
        print("1. 根据文案情感自动分析情感类型")
        print("2. 为每种情感匹配相应的视频风格")
        print("3. 为每种情感匹配相应的BGM风格")
        print("4. 强制验证文案、视频、BGM三者情感一致性")
        print("\n✅ 核心需求已满足:")
        print("• 伤心的文案 → 自动生成伤心的视频 → 配上忧伤的BGM")
        print("• 禁止: 伤心的文案 → 开心的视频和开心的BGM")
        print("\n✅ 技术方案:")
        print("• 使用SnowNLP + 关键词增强的情感分析")
        print("• 预定义情感-视频风格映射规则")
        print("• 预定义情感-BGM风格映射规则")
        print("• 情感一致性验证机制")
        
        return 0
    else:
        print(f"\n⚠️ 有 {total-passed} 个测试失败，需要修复。")
        return 1

if __name__ == "__main__":
    sys.exit(main())