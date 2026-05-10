"""情感匹配视频生成器 - 根据文案情感生成匹配的视频和BGM
核心功能：伤心的文案 → 伤心的视频 → 忧伤的BGM
"""
import os
import json
import random
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from loguru import logger

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from src.emotion_analyzer import EmotionAnalyzer
    from src.post_processor.video_composer import VideoComposer
except ImportError:
    # 备用导入路径
    from emotion_analyzer import EmotionAnalyzer
    from post_processor.video_composer import VideoComposer


class EmotionVideoGenerator:
    """情感匹配视频生成器"""
    
    # 基础素材库（颜色背景）
    COLOR_BACKGROUNDS = {
        "悲伤": [
            "#2C3E50",  # 深蓝色
            "#34495E",  # 钢蓝色
            "#4A235A",  # 深紫色
            "#1B2631",  # 深灰色
            "#212F3D",  # 炭灰色
        ],
        "开心": [
            "#F1C40F",  # 向日葵黄
            "#E74C3C",  # 亮红色
            "#E67E22",  # 胡萝卜橙
            "#2ECC71",  # 翠绿色
            "#3498DB",  # 亮蓝色
        ],
        "激励": [
            "#F39C12",  # 橙色
            "#D35400",  # 南瓜橙
            "#C0392B",  # 深红色
            "#27AE60",  # 森林绿
            "#2980B9",  # 蓝色
        ],
        "紧张": [
            "#1C2833",  # 黑曜石
            "#2C2C2C",  # 暗灰色
            "#641E16",  # 深红棕
            "#1B2631",  # 午夜蓝
            "#0E0E0E",  # 纯黑
        ],
        "中性": [
            "#7F8C8D",  # 灰蓝色
            "#95A5A6",  # 混凝土灰
            "#BDC3C7",  # 银色
            "#ECF0F1",  # 云白
            "#D5DBDB",  # 浅灰
        ]
    }
    
    # 简单文字效果
    TEXT_EFFECTS = {
        "悲伤": {
            "font_color": "#FFFFFF",  # 白色
            "font_size": 48,
            "font_family": "SimHei",  # 黑体
            "animation": "fade_in_out",  # 淡入淡出
            "position": "center",
            "opacity": 0.8
        },
        "开心": {
            "font_color": "#F1C40F",  # 亮黄色
            "font_size": 56,
            "font_family": "STKaiti",  # 楷体
            "animation": "bounce",  # 弹跳
            "position": "center",
            "opacity": 1.0
        },
        "激励": {
            "font_color": "#E74C3C",  # 红色
            "font_size": 60,
            "font_family": "STXingkai",  # 行楷
            "animation": "zoom_in",  # 放大
            "position": "center",
            "opacity": 0.9
        },
        "紧张": {
            "font_color": "#ECF0F1",  # 亮白色
            "font_size": 44,
            "font_family": "SimSun",  # 宋体
            "animation": "typewriter",  # 打字机
            "position": "top_center",
            "opacity": 0.7
        },
        "中性": {
            "font_color": "#2C3E50",  # 深蓝色
            "font_size": 50,
            "font_family": "Microsoft YaHei",  # 微软雅黑
            "animation": "slide_in",  # 滑入
            "position": "center",
            "opacity": 0.9
        }
    }
    
    # 转场效果
    TRANSITION_EFFECTS = {
        "悲伤": ["fade", "crossfade", "dissolve"],  # 缓慢转场
        "开心": ["slide_left", "slide_right", "zoom"],  # 活泼转场
        "激励": ["zoom", "push_up", "push_down"],  # 有力转场
        "紧张": ["cut", "shutter", "flash"],  # 快速转场
        "中性": ["fade", "slide_up", "slide_down"]  # 平稳转场
    }
    
    def __init__(self):
        """初始化情感视频生成器"""
        self.emotion_analyzer = EmotionAnalyzer()
        self.video_composer = VideoComposer()
        self.config = self._load_config()
        
        logger.info("情感匹配视频生成器初始化完成")
    
    def generate_emotional_video(self, text: str, audio_path: str, 
                                output_path: str = None, 
                                use_bgm: bool = True) -> Dict:
        """
        生成情感匹配的视频
        
        Args:
            text: 文案文本
            audio_path: 音频文件路径
            output_path: 输出视频路径（可选）
            use_bgm: 是否添加匹配的BGM
            
        Returns:
            Dict: 生成结果
            {
                "success": True/False,
                "video_path": "path/to/video.mp4",
                "emotion_analysis": {...},
                "video_style": {...},
                "bgm_style": {...},
                "consistency_check": True/False,
                "processing_time": 123.45
            }
        """
        import time
        start_time = time.time()
        
        try:
            # 1. 分析文案情感
            emotion_result = self.emotion_analyzer.analyze(text)
            emotion_type = emotion_result["emotion_type"]
            
            # 2. 获取视频风格配置
            video_style = self.emotion_analyzer.get_video_style(emotion_type)
            
            # 3. 生成基础视频（颜色背景 + 文字）
            base_video_path = self._generate_base_video(
                text, audio_path, emotion_type, video_style
            )
            
            if not base_video_path or not os.path.exists(base_video_path):
                return {
                    "success": False,
                    "error": "基础视频生成失败",
                    "emotion_analysis": emotion_result
                }
            
            # 4. 添加BGM（如果启用）
            final_video_path = output_path or self._generate_output_path(audio_path)
            
            if use_bgm:
                # 获取BGM配置
                bgm_style = self.emotion_analyzer.get_bgm_style(emotion_type)
                
                # 选择BGM文件（这里使用占位符，实际需要真实的BGM库）
                bgm_file = self._select_bgm_file(emotion_type, bgm_style)
                
                if bgm_file and os.path.exists(bgm_file):
                    # 添加BGM
                    success = self.video_composer.add_bgm(
                        base_video_path, bgm_file, final_video_path,
                        volume=bgm_style.get("volume_level", 0.3)
                    )
                    
                    if not success:
                        logger.warning("BGM添加失败，使用原始视频")
                        final_video_path = base_video_path
                        bgm_style = None
                else:
                    logger.warning(f"未找到BGM文件: {emotion_type}，使用原始视频")
                    final_video_path = base_video_path
                    bgm_style = None
            else:
                final_video_path = base_video_path
                bgm_style = None
            
            # 5. 验证情感一致性
            consistency = True
            if bgm_style:
                bgm_style_name = bgm_style.get("name", "")
                video_style_name = video_style.get("name", "")
                consistency = self.emotion_analyzer.verify_emotion_consistency(
                    emotion_type, video_style_name, bgm_style_name
                )
            
            # 6. 添加字幕
            subtitled_path = final_video_path.replace(".mp4", "_subtitled.mp4")
            subtitle_success = self.video_composer.add_subtitles(
                final_video_path, text, subtitled_path,
                font_size=self.TEXT_EFFECTS[emotion_type]["font_size"]
            )
            
            if subtitle_success and os.path.exists(subtitled_path):
                final_video_path = subtitled_path
            
            processing_time = time.time() - start_time
            
            result = {
                "success": True,
                "video_path": final_video_path,
                "emotion_analysis": emotion_result,
                "video_style": video_style,
                "bgm_style": bgm_style,
                "consistency_check": consistency,
                "processing_time": processing_time,
                "emotion_match": f"文案:{emotion_type}→视频:{video_style.get('name')}→BGM:{bgm_style.get('name') if bgm_style else '无'}"
            }
            
            logger.success(f"情感匹配视频生成完成: {result['emotion_match']}")
            logger.info(f"处理时间: {processing_time:.2f}秒, 一致性: {consistency}")
            
            return result
            
        except Exception as e:
            logger.error(f"情感视频生成失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "processing_time": time.time() - start_time
            }
    
    def _generate_base_video(self, text: str, audio_path: str, 
                            emotion_type: str, video_style: Dict) -> Optional[str]:
        """
        生成基础视频（颜色背景 + 文字）
        
        注意：这是一个简化实现，实际应该使用更复杂的视频生成
        """
        import subprocess
        
        # 获取音频时长
        audio_duration = self._get_audio_duration(audio_path)
        if audio_duration <= 0:
            audio_duration = 30.0  # 默认30秒
        
        # 选择背景颜色
        bg_colors = self.COLOR_BACKGROUNDS.get(emotion_type, self.COLOR_BACKGROUNDS["中性"])
        bg_color = random.choice(bg_colors)
        
        # 文字效果配置
        text_effect = self.TEXT_EFFECTS[emotion_type]
        
        # 创建输出路径
        output_dir = Path(audio_path).parent
        base_video_path = str(output_dir / "base_video.mp4")
        
        try:
            # 使用FFmpeg生成纯色背景视频
            # 这是一个简化示例，实际需要更复杂的文字叠加和动画
            cmd = [
                "ffmpeg", "-f", "lavfi",
                "-i", f"color=c={bg_color.replace('#', '0x')}:s=1920x1080:d={audio_duration}",
                "-i", audio_path,
                "-c:v", "libx264", "-c:a", "aac",
                "-map", "0:v", "-map", "1:a",
                "-shortest",
                "-y", base_video_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                logger.info(f"基础视频生成成功: {base_video_path}, 情感={emotion_type}, 背景色={bg_color}")
                
                # TODO: 实际应用中需要添加文字和动画效果
                # 可以使用更复杂的FFmpeg滤镜或MoviePy库
                
                return base_video_path
            else:
                logger.error(f"基础视频生成失败: {result.stderr[:200]}")
                return None
                
        except Exception as e:
            logger.error(f"基础视频生成异常: {e}")
            return None
    
    def _select_bgm_file(self, emotion_type: str, bgm_style: Dict) -> Optional[str]:
        """
        选择BGM文件
        
        注意：这是一个占位实现，实际需要配置真实的BGM库
        """
        # BGM文件目录（假设存在）
        bgm_dir = Path("/workspace/koubo-ai/bgm_library")
        
        if not bgm_dir.exists():
            # 创建示例BGM文件（实际上应该使用真实音乐）
            self._create_sample_bgm_files(bgm_dir)
        
        # 按情感类型选择文件
        emotion_bgm_map = {
            "悲伤": "sad_piano.mp3",
            "开心": "happy_pop.mp3",
            "激励": "inspiring_orchestral.mp3",
            "紧张": "tense_suspense.mp3",
            "中性": "neutral_ambient.mp3"
        }
        
        bgm_filename = emotion_bgm_map.get(emotion_type, "neutral_ambient.mp3")
        bgm_path = bgm_dir / bgm_filename
        
        if bgm_path.exists():
            return str(bgm_path)
        else:
            # 返回任意一个存在的文件
            existing_files = list(bgm_dir.glob("*.mp3"))
            if existing_files:
                return str(existing_files[0])
        
        return None
    
    def _create_sample_bgm_files(self, bgm_dir: Path):
        """创建示例BGM文件（占位）"""
        bgm_dir.mkdir(parents=True, exist_ok=True)
        
        # 创建占位文件
        for emotion in ["悲伤", "开心", "激励", "紧张", "中性"]:
            file_path = bgm_dir / f"{emotion}_sample.mp3"
            with open(file_path, "w") as f:
                f.write(f"This is a sample BGM file for {emotion} emotion.\n")
                f.write("In real implementation, this should be actual audio files.\n")
        
        # 创建README说明
        readme_path = bgm_dir / "README.md"
        readme_content = """# BGM音乐库
        
## 情感匹配背景音乐

这个目录应该包含按情感分类的背景音乐文件：

- `sad_piano.mp3` - 悲伤情感：钢琴曲、忧伤音乐
- `happy_pop.mp3` - 开心情感：流行乐、欢快音乐  
- `inspiring_orchestral.mp3` - 激励情感：交响乐、励志音乐
- `tense_suspense.mp3` - 紧张情感：悬疑音乐、紧张氛围
- `neutral_ambient.mp3` - 中性情感：轻音乐、环境音

## 实际部署要求

1. **版权合规**: 使用无版权音乐或购买商业授权
2. **音质要求**: 192kbps以上MP3或AAC格式
3. **时长适配**: 提供不同时长版本(15s, 30s, 60s, 120s)
4. **情感标注**: 每首音乐标注准确的情感标签

## 扩展建议

1. 建立情感-音乐映射数据库
2. 支持用户上传自定义音乐
3. 实现音乐智能推荐算法
4. 添加音乐音量自动调整
"""
        readme_path.write_text(readme_content, encoding="utf-8")
        
        logger.info(f"示例BGM文件创建完成: {bgm_dir}")
    
    def _get_audio_duration(self, audio_path: str) -> float:
        """获取音频时长（秒）"""
        import subprocess
        
        try:
            cmd = [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                audio_path
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            return float(result.stdout.strip())
        except:
            return 0.0
    
    def _generate_output_path(self, audio_path: str) -> str:
        """生成输出视频路径"""
        audio_dir = Path(audio_path).parent
        timestamp = Path(audio_path).stem.replace("audio", "")
        output_path = str(audio_dir / f"emotional_video{timestamp}.mp4")
        return output_path
    
    def _load_config(self) -> Dict:
        """加载配置"""
        return {
            "video_resolution": "1920x1080",
            "video_fps": 30,
            "default_duration": 30.0,
            "enable_transitions": True,
            "enable_text_effects": True,
            "bgm_volume_range": [0.1, 0.5],
            "output_format": "mp4"
        }


# 集成到现有流水线的装饰器
def add_emotion_matching_to_pipeline(pipeline_func):
    """
    装饰器：为现有流水线添加情感匹配功能
    """
    from functools import wraps
    
    @wraps(pipeline_func)
    def wrapper(original_text: str, *args, **kwargs):
        # 创建情感生成器
        emotion_generator = EmotionVideoGenerator()
        
        # 运行原始流水线获取音频
        result = pipeline_func(original_text, *args, **kwargs)
        
        # 检查是否有生成的音频
        if result.get("status") == "completed" and result.get("steps", {}).get("tts", {}).get("output"):
            audio_path = result["steps"]["tts"]["output"]
            
            # 生成情感匹配视频
            emotion_result = emotion_generator.generate_emotional_video(
                text=original_text,
                audio_path=audio_path,
                use_bgm=True
            )
            
            # 更新结果
            result["emotion_matching"] = {
                "enabled": True,
                "result": emotion_result,
                "original_video": result["steps"]["post_process"].get("output") if "post_process" in result["steps"] else None,
                "emotional_video": emotion_result.get("video_path") if emotion_result.get("success") else None
            }
            
            # 如果有情感视频，更新最终视频路径
            if emotion_result.get("success") and emotion_result.get("video_path"):
                result["final_video"] = emotion_result["video_path"]
        
        return result
    
    return wrapper


# 测试函数
if __name__ == "__main__":
    # 测试不同情感
    test_texts = [
        ("悲伤文案测试：今天心情特别沉重，失去了重要的东西，感觉整个世界都灰暗了。", "悲伤"),
        ("开心文案测试：太棒了！我中奖了！今晚要好好庆祝一下，开心到飞起！", "开心"),
        ("激励文案测试：不要放弃！坚持就是胜利，让我们一起努力创造美好未来！", "激励"),
        ("紧张文案测试：心跳加速，手心出汗，马上就要公布结果了，好紧张啊！", "紧张"),
        ("中性文案测试：人工智能技术的发展现状和未来趋势分析报告。", "中性")
    ]
    
    generator = EmotionVideoGenerator()
    
    for text, expected_emotion in test_texts:
        print(f"\n测试文案: {text[:40]}...")
        print(f"预期情感: {expected_emotion}")
        
        # 创建临时音频文件（模拟TTS输出）
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp_audio:
            audio_path = tmp_audio.name
            # 写入一些内容（实际应用中应该是真实音频）
            tmp_audio.write(b"dummy audio data")
        
        try:
            result = generator.generate_emotional_video(
                text=text,
                audio_path=audio_path,
                use_bgm=False  # 测试时不使用BGM
            )
            
            if result["success"]:
                print(f"✅ 生成成功")
                print(f"   情感分析: {result['emotion_analysis']['emotion_type']}")
                print(f"   情感强度: {result['emotion_analysis']['emotion_intensity']:.2f}")
                print(f"   视频风格: {result['video_style']['name']}")
                print(f"   一致性检查: {result['consistency_check']}")
            else:
                print(f"❌ 生成失败: {result.get('error', '未知错误')}")
                
        finally:
            # 清理临时文件
            if os.path.exists(audio_path):
                os.unlink(audio_path)
    
    print("\n" + "="*60)
    print("情感匹配视频生成系统测试完成")
    print("="*60)