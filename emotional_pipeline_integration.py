"""情感匹配视频生成系统集成 - 将情感分析集成到现有流水线
实现：伤心的文案 → 伤心的视频 → 忧伤的BGM
"""
import os
import sys
from pathlib import Path
from loguru import logger

# 添加src目录到路径
src_dir = Path(__file__).parent / "src"
sys.path.insert(0, str(src_dir))

from emotion_analyzer import EmotionAnalyzer
from emotion_video_generator import EmotionVideoGenerator, add_emotion_matching_to_pipeline
from pipeline import KouboAIPipeline, run_from_text


class EmotionalKouboAIPipeline(KouboAIPipeline):
    """情感增强的AI口播流水线"""
    
    def __init__(self):
        """初始化情感增强流水线"""
        super().__init__()
        self.emotion_analyzer = EmotionAnalyzer()
        self.emotion_generator = EmotionVideoGenerator()
        
        logger.info("情感增强AI口播流水线初始化完成")
    
    def run_with_emotion(self, original_text: str, style: str = "casual",
                        enable_emotion_matching: bool = True,
                        use_bgm: bool = True, **kwargs) -> dict:
        """
        运行带情感匹配的完整流水线
        
        Args:
            original_text: 原始文案
            style: 仿写风格
            enable_emotion_matching: 是否启用情感匹配
            use_bgm: 是否使用情感匹配的BGM
            **kwargs: 其他参数
            
        Returns:
            dict: 执行结果，包含情感分析信息
        """
        # 第一步：分析文案情感
        emotion_result = None
        if enable_emotion_matching:
            logger.info("=" * 40)
            logger.info("情感分析阶段")
            logger.info("=" * 40)
            
            emotion_result = self.emotion_analyzer.analyze(original_text)
            
            logger.info(f"文案情感分析结果:")
            logger.info(f"  情感类型: {emotion_result['emotion_type']}")
            logger.info(f"  情感强度: {emotion_result['emotion_intensity']:.2f}")
            logger.info(f"  置信度: {emotion_result['confidence']:.2f}")
            logger.info(f"  发现关键词: {emotion_result['keywords_found']}")
        
        # 第二步：运行原始流水线
        logger.info("=" * 40)
        logger.info("运行标准流水线")
        logger.info("=" * 40)
        
        result = super().run(original_text, style=style, **kwargs)
        
        # 如果流水线失败，直接返回
        if result["status"] != "completed":
            return result
        
        # 第三步：情感匹配视频生成（如果启用）
        if enable_emotion_matching and emotion_result:
            logger.info("=" * 40)
            logger.info("情感匹配视频生成")
            logger.info("=" * 40)
            
            # 获取音频路径
            audio_path = result["steps"]["tts"]["output"]
            
            if audio_path and os.path.exists(audio_path):
                # 生成情感匹配视频
                emotion_video_result = self.emotion_generator.generate_emotional_video(
                    text=original_text,
                    audio_path=audio_path,
                    use_bgm=use_bgm
                )
                
                # 更新结果
                result["emotion_analysis"] = emotion_result
                result["emotion_video_generation"] = emotion_video_result
                
                # 如果有情感视频，更新最终视频
                if emotion_video_result.get("success") and emotion_video_result.get("video_path"):
                    original_video = result["steps"]["post_process"].get("output")
                    
                    result["final_videos"] = {
                        "original": original_video,
                        "emotional": emotion_video_result["video_path"],
                        "emotion_match": emotion_video_result["emotion_match"]
                    }
                    
                    # 设置情感视频为主要输出
                    result["primary_video"] = emotion_video_result["video_path"]
                    
                    logger.success(f"情感匹配视频生成成功: {emotion_video_result['emotion_match']}")
                    logger.info(f"原视频: {original_video}")
                    logger.info(f"情感视频: {emotion_video_result['video_path']}")
            
            else:
                logger.warning("音频文件不存在，跳过情感视频生成")
        
        return result
    
    def run_emotion_only(self, original_text: str, audio_path: str,
                        output_dir: str = None) -> dict:
        """
        仅运行情感匹配部分（用于已有音频的情况）
        
        Args:
            original_text: 原始文案
            audio_path: 音频文件路径
            output_dir: 输出目录
            
        Returns:
            dict: 情感匹配结果
        """
        if not os.path.exists(audio_path):
            return {
                "success": False,
                "error": f"音频文件不存在: {audio_path}"
            }
        
        # 分析情感
        emotion_result = self.emotion_analyzer.analyze(original_text)
        
        # 生成情感匹配视频
        result = self.emotion_generator.generate_emotional_video(
            text=original_text,
            audio_path=audio_path,
            output_path=output_dir,
            use_bgm=True
        )
        
        # 合并结果
        result["emotion_analysis"] = emotion_result
        
        return result


def run_emotional_pipeline(text: str, style: str = "casual",
                          enable_emotion_matching: bool = True,
                          **kwargs) -> dict:
    """
    快捷函数：运行情感增强流水线
    
    Args:
        text: 文案文本
        style: 仿写风格
        enable_emotion_matching: 是否启用情感匹配
        **kwargs: 其他参数
        
    Returns:
        dict: 执行结果
    """
    pipeline = EmotionalKouboAIPipeline()
    return pipeline.run_with_emotion(
        text, 
        style=style,
        enable_emotion_matching=enable_emotion_matching,
        **kwargs
    )


# 演示函数
def demo_emotion_matching():
    """演示情感匹配功能"""
    
    test_cases = [
        {
            "name": "悲伤案例",
            "text": "今天心情特别沉重，失去了生命中重要的人。夜晚独自一人，眼泪止不住地流，回忆像潮水般涌来。",
            "expected_emotion": "悲伤"
        },
        {
            "name": "开心案例",
            "text": "太开心了！我中了大奖！今晚要开派对庆祝，朋友们都来我家，我们一起唱歌跳舞！",
            "expected_emotion": "开心"
        },
        {
            "name": "激励案例",
            "text": "不要放弃！每一次失败都是成长的机会。坚持下去，胜利就在前方！我们一起加油！",
            "expected_emotion": "激励"
        },
        {
            "name": "紧张案例",
            "text": "心跳得好快，手心都是汗。马上就要公布面试结果了，好紧张啊，感觉呼吸都困难了。",
            "expected_emotion": "紧张"
        },
        {
            "name": "中性案例",
            "text": "人工智能技术的发展现状分析：从机器学习到深度学习，技术不断进步，应用场景日益广泛。",
            "expected_emotion": "中性"
        }
    ]
    
    print("=" * 70)
    print("情感匹配视频生成系统演示")
    print("=" * 70)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'='*40}")
        print(f"测试案例 {i}: {test_case['name']}")
        print(f"{'='*40}")
        
        # 只进行情感分析演示（不生成完整视频）
        analyzer = EmotionAnalyzer()
        emotion_result = analyzer.analyze(test_case["text"])
        
        print(f"文案: {test_case['text'][:50]}...")
        print(f"预期情感: {test_case['expected_emotion']}")
        print(f"分析情感: {emotion_result['emotion_type']}")
        print(f"情感强度: {emotion_result['emotion_intensity']:.2f}")
        print(f"置信度: {emotion_result['confidence']:.2f}")
        
        if emotion_result['emotion_type'] == test_case['expected_emotion']:
            print(f"✅ 情感匹配正确")
        else:
            print(f"❌ 情感匹配不一致")
        
        # 显示视频风格和BGM风格
        video_style = analyzer.get_video_style(emotion_result['emotion_type'])
        bgm_style = analyzer.get_bgm_style(emotion_result['emotion_type'])
        
        print(f"视频风格: {video_style['name']}")
        print(f"  颜色基调: {video_style['color_tone']}")
        print(f"  场景类型: {', '.join(video_style['scene_type'][:2])}")
        print(f"BGM风格: {bgm_style['name']}")
        print(f"  音乐类型: {bgm_style['music_type']}")
        print(f"  节奏: {bgm_style['tempo_bpm']}")
        print(f"  音量级别: {bgm_style['volume_level']}")
        
        # 验证一致性
        consistency = analyzer.verify_emotion_consistency(
            emotion_result['emotion_type'],
            video_style['name'],
            bgm_style['name']
        )
        print(f"情感一致性验证: {'✅ 通过' if consistency else '❌ 失败'}")
    
    print("\n" + "=" * 70)
    print("演示完成")
    print("情感匹配系统已成功集成到AI口播流水线")
    print("=" * 70)


# 命令行接口
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="情感匹配视频生成系统")
    parser.add_argument("--text", type=str, help="文案文本")
    parser.add_argument("--style", type=str, default="casual", help="仿写风格")
    parser.add_argument("--demo", action="store_true", help="运行演示")
    parser.add_argument("--analyze-only", action="store_true", help="仅分析情感")
    parser.add_argument("--full-pipeline", action="store_true", help="运行完整流水线")
    parser.add_argument("--disable-emotion", action="store_true", help="禁用情感匹配")
    
    args = parser.parse_args()
    
    if args.demo:
        demo_emotion_matching()
    
    elif args.text:
        if args.analyze_only:
            # 仅情感分析
            analyzer = EmotionAnalyzer()
            result = analyzer.analyze(args.text)
            
            print("情感分析结果:")
            print(f"  情感类型: {result['emotion_type']}")
            print(f"  情感强度: {result['emotion_intensity']:.2f}")
            print(f"  置信度: {result['confidence']:.2f}")
            print(f"  关键词: {result['keywords_found']}")
            print(f"  分析方法: {result['analysis_method']}")
            
            # 显示风格信息
            video_style = analyzer.get_video_style(result['emotion_type'])
            bgm_style = analyzer.get_bgm_style(result['emotion_type'])
            
            print(f"\n视频风格推荐: {video_style['name']}")
            print(f"  描述: {video_style['description']}")
            print(f"  颜色基调: {video_style['color_tone']}")
            
            print(f"\nBGM风格推荐: {bgm_style['name']}")
            print(f"  描述: {bgm_style['description']}")
            print(f"  音乐类型: {bgm_style['music_type']}")
            
        elif args.full_pipeline:
            # 运行完整流水线
            print(f"运行情感匹配流水线，文案长度: {len(args.text)}")
            
            result = run_emotional_pipeline(
                args.text,
                style=args.style,
                enable_emotion_matching=not args.disable_emotion
            )
            
            print(f"\n流水线执行结果:")
            print(f"  状态: {result['status']}")
            
            if result['status'] == 'completed':
                print(f"  输出目录: {result['output_dir']}")
                
                if 'emotion_analysis' in result:
                    print(f"\n情感分析结果:")
                    emotion = result['emotion_analysis']
                    print(f"  情感类型: {emotion['emotion_type']}")
                    print(f"  情感匹配: {result.get('final_videos', {}).get('emotion_match', 'N/A')}")
                
                if 'primary_video' in result:
                    print(f"\n主视频: {result['primary_video']}")
                elif 'final_videos' in result:
                    print(f"\n原视频: {result['final_videos']['original']}")
                    print(f"情感视频: {result['final_videos']['emotional']}")
            
            if 'error' in result:
                print(f"\n错误: {result['error']}")
        
        else:
            print("请指定 --analyze-only 或 --full-pipeline 参数")
    
    else:
        print("请提供文案文本或使用 --demo 运行演示")
        print("\n使用示例:")
        print("  1. 情感分析: python emotional_pipeline_integration.py --text '你的文案' --analyze-only")
        print("  2. 完整流水线: python emotional_pipeline_integration.py --text '你的文案' --full-pipeline")
        print("  3. 演示: python emotional_pipeline_integration.py --demo")
        print("\n可选参数:")
        print("  --style STYLE    仿写风格 (默认: casual)")
        print("  --disable-emotion 禁用情感匹配")