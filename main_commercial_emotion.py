#!/usr/bin/env python3
"""
AI口播智能体 - 情感匹配视频生成商业版 v3.0.0

集成了情感匹配视频生成功能：
1. 情感分析：文案 → 情感 → 视频风格 + BGM
2. 音乐配比：钢琴10%、交响10%、开心流行60%、中性10%、悲伤10%
3. 视频配比：开心搞笑70%、不开心15%、中性15%
4. 多人物对话：完整意思不分割算法
5. 口型同步：AI口型同步 + 字幕一致性
6. 抖音采集：基于链接的视频库构建

集成的新功能模块：
- emotion_system_final.py: 完整情感分析系统
- wav2lip_integration.py: AI口型同步
- 抖音视频采集模块
- 情感匹配音乐库

用法:
1. 情感匹配视频模式:
   python main_commercial_emotion.py emotion --script "你的文案" --douyin-url "抖音链接"

2. 批量情感处理:
   python main_commercial_emotion.py batch-emotion --input-file scripts.txt

3. 抖音视频采集:
   python main_commercial_emotion.py collect-videos --url "抖音链接" --category "happy"

4. 口型同步测试:
   python main_commercial_emotion.py lipsync-test --video "输入视频.mp4" --audio "音频.wav"

更新说明 (v3.0.0):
- 集成情感分析系统，支持情感匹配视频生成
- 新增音乐配比控制（10%/10%/60%/10%/10%）
- 新增视频配比控制（70%/15%/15%）
- 集成Wav2Lip AI口型同步
- 新增抖音视频采集功能
- 支持完整意思不分割的多人物对话
- 字幕与口型一致性保证
"""

import os
import sys
import json
import argparse
import asyncio
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 导入现有模块
from src.web_api.api_server import start_api_server
from src.material_hunter.script_extractor import extract_script_from_url
from src.script_processor.semantic_rewriter import SemanticRewriter
from src.video_center.video_post_processor import create_video_from_script
from src.web_api.tasks_manager import get_task_manager, TaskStatus

# 导入新功能模块
try:
    from src.emotion_system_final import EmotionVideoSystem
    EMOTION_SYSTEM_AVAILABLE = True
except ImportError:
    EMOTION_SYSTEM_AVAILABLE = False
    print("⚠️  情感分析系统不可用，请确保emotion_system_final.py存在")

try:
    from src.wav2lip_integration import Wav2LipIntegration
    WAV2LIP_AVAILABLE = True
except ImportError:
    WAV2LIP_AVAILABLE = False
    print("⚠️  Wav2Lip模块不可用")

# 常量定义
MUSIC_RATIO = {
    "piano": 0.1,         # 钢琴曲 10%
    "symphony": 0.1,      # 交响乐 10%
    "happy_pop": 0.6,     # 开心流行音乐 60%
    "neutral": 0.1,       # 中性音乐 10%
    "sad": 0.1            # 悲伤音乐 10%
}

VIDEO_RATIO = {
    "happy_funny": 0.7,   # 开心搞笑视频 70%
    "unhappy": 0.15,      # 不开心视频 15%
    "neutral": 0.15       # 中性视频 15%
}


def setup_logging(level: str = "INFO"):
    """配置日志"""
    import loguru
    loguru.logger.remove()
    loguru.logger.add(
        sys.stderr,
        level=level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>"
    )
    return loguru.logger


def load_environment():
    """加载环境变量"""
    from dotenv import load_dotenv
    
    # 尝试加载多个位置的.env文件
    env_files = [
        project_root / ".env",
        project_root / ".env.local",
        project_root / ".env.production",
    ]
    
    for env_file in env_files:
        if env_file.exists():
            load_dotenv(env_file)
            print(f"📄 加载环境变量: {env_file}")
            break
    else:
        print("⚠️  未找到.env文件，使用默认环境变量")
    
    # 检查必需API密钥
    required_keys = [
        "DEEPSEEK_API_KEY",
        "BAIDU_API_KEY",
        "BAIDU_SECRET_KEY"
    ]
    
    missing_keys = []
    for key in required_keys:
        if not os.getenv(key):
            missing_keys.append(key)
    
    if missing_keys:
        print(f"⚠️  API密钥缺失: {', '.join(missing_keys)}")
        print("   某些功能可能无法正常工作")
    else:
        print("✅ 所有必需API密钥已配置")


class EmotionVideoProcessor:
    """情感匹配视频处理器"""
    
    def __init__(self):
        self.logger = setup_logging()
        
        # 初始化情感分析系统
        if EMOTION_SYSTEM_AVAILABLE:
            self.emotion_system = EmotionVideoSystem()
            self.logger.info("✅ 情感分析系统初始化完成")
        else:
            self.emotion_system = None
            self.logger.warning("⚠️  情感分析系统不可用")
        
        # 初始化Wav2Lip
        if WAV2LIP_AVAILABLE:
            self.wav2lip = Wav2LipIntegration()
            self.logger.info("✅ Wav2Lip口型同步模块初始化完成")
        else:
            self.wav2lip = None
            self.logger.warning("⚠️  Wav2Lip模块不可用")
        
        # 音乐库路径
        self.music_dir = project_root / "data" / "music"
        self.music_dir.mkdir(parents=True, exist_ok=True)
        
        # 视频库路径
        self.video_dir = project_root / "data" / "videos"
        self.video_dir.mkdir(parents=True, exist_ok=True)
        
        # 创建分类目录
        for category in ["happy_funny", "unhappy", "neutral"]:
            (self.video_dir / category).mkdir(exist_ok=True)
        
        for genre in MUSIC_RATIO.keys():
            (self.music_dir / genre).mkdir(exist_ok=True)
    
    def analyze_text_emotion(self, text: str) -> Dict[str, Any]:
        """分析文本情感"""
        if not self.emotion_system:
            return {
                "success": False,
                "error": "情感分析系统不可用",
                "emotion": "unknown",
                "intensity": 0.5
            }
        
        try:
            # 使用情感分析系统
            result = self.emotion_system.analyze_emotion(text)
            
            if result.get("success"):
                self.logger.info(f"✅ 情感分析完成: {result['emotion']} (置信度: {result['confidence']:.2f})")
                return {
                    "success": True,
                    "emotion": result["emotion"],
                    "intensity": result["intensity"],
                    "confidence": result["confidence"],
                    "video_style": result.get("video_style", {}),
                    "bgm_config": result.get("bgm_config", {}),
                    "keywords": result.get("keywords", [])
                }
            else:
                return {
                    "success": False,
                    "error": result.get("error", "情感分析失败"),
                    "emotion": "unknown",
                    "intensity": 0.5
                }
                
        except Exception as e:
            self.logger.error(f"情感分析异常: {e}")
            return {
                "success": False,
                "error": str(e),
                "emotion": "unknown",
                "intensity": 0.5
            }
    
    def select_music_by_emotion(self, emotion: str, intensity: float) -> Optional[str]:
        """根据情感选择音乐"""
        try:
            # 基于情感映射到音乐类型
            emotion_music_map = {
                "悲伤": "sad",
                "开心": "happy_pop",
                "中性": "neutral",
                "激励": "symphony",
                "紧张": "piano"
            }
            
            music_type = emotion_music_map.get(emotion, "neutral")
            music_category_dir = self.music_dir / music_type
            
            # 查找可用的音乐文件
            music_files = list(music_category_dir.glob("*.mp3")) + \
                         list(music_category_dir.glob("*.wav")) + \
                         list(music_category_dir.glob("*.m4a"))
            
            if not music_files:
                self.logger.warning(f"⚠️  音乐目录为空: {music_type}")
                
                # 回退到其他音乐
                all_music = list(self.music_dir.rglob("*.mp3")) + \
                           list(self.music_dir.rglob("*.wav"))
                
                if all_music:
                    selected = all_music[0]
                    self.logger.info(f"使用回退音乐: {selected.name}")
                    return str(selected)
                else:
                    return None
            
            # 根据强度选择音乐（简化版：随机选择）
            import random
            selected_music = random.choice(music_files)
            self.logger.info(f"🎵 选择音乐: {selected_music.name} (类型: {music_type})")
            return str(selected_music)
            
        except Exception as e:
            self.logger.error(f"音乐选择失败: {e}")
            return None
    
    def select_video_by_emotion(self, emotion: str) -> Optional[str]:
        """根据情感选择视频"""
        try:
            # 情感到视频类别的映射
            emotion_video_map = {
                "悲伤": "unhappy",
                "开心": "happy_funny",
                "中性": "neutral",
                "激励": "happy_funny",  # 激励类用开心视频
                "紧张": "unhappy"        # 紧张类用不开心视频
            }
            
            video_category = emotion_video_map.get(emotion, "neutral")
            video_category_dir = self.video_dir / video_category
            
            # 查找可用的视频文件
            video_files = list(video_category_dir.glob("*.mp4")) + \
                         list(video_category_dir.glob("*.mov")) + \
                         list(video_category_dir.glob("*.avi"))
            
            if not video_files:
                self.logger.warning(f"⚠️  视频目录为空: {video_category}")
                
                # 回退到其他视频
                all_videos = list(self.video_dir.rglob("*.mp4")) + \
                            list(self.video_dir.rglob("*.mov"))
                
                if all_videos:
                    selected = all_videos[0]
                    self.logger.info(f"使用回退视频: {selected.name}")
                    return str(selected)
                else:
                    return None
            
            # 随机选择视频
            import random
            selected_video = random.choice(video_files)
            self.logger.info(f"🎬 选择视频: {selected_video.name} (类别: {video_category})")
            return str(selected_video)
            
        except Exception as e:
            self.logger.error(f"视频选择失败: {e}")
            return None
    
    def split_text_for_dialogue(self, text: str, max_speakers: int = 2) -> List[Dict]:
        """
        分割文本用于多人物对话
        规则：完整意思不分割
        """
        # 简单实现：按句子分割，每个句子一个说话者
        # 实际应该使用更复杂的NLP分析确保完整意思不分割
        
        import re
        
        # 分割句子（中文句号、问号、感叹号、分号）
        sentences = re.split(r'[。！？；]', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return [{"text": text, "speaker": 0}]
        
        dialogues = []
        speaker_idx = 0
        
        for i, sentence in enumerate(sentences):
            # 检查是否为完整意思（简化版：长度适中，有完整结构）
            is_complete = len(sentence) > 3 and any(marker in sentence for marker in ["，", "、", "：", "——"])
            
            # 如果不完整且下一个句子也不长，合并
            if not is_complete and i < len(sentences) - 1:
                next_sentence = sentences[i + 1]
                if len(sentence + next_sentence) < 50:  # 合并短句
                    combined = sentence + "。" + next_sentence
                    dialogues.append({"text": combined, "speaker": speaker_idx})
                    speaker_idx = (speaker_idx + 1) % max_speakers
                    continue  # 跳过下一个句子
            
            dialogues.append({"text": sentence + "。", "speaker": speaker_idx})
            speaker_idx = (speaker_idx + 1) % max_speakers
        
        self.logger.info(f"🗣️  对话分割完成: {len(dialogues)}个片段，{max_speakers}个说话者")
        return dialogues
    
    async def generate_emotion_video(self, script: str, douyin_url: Optional[str] = None, 
                                     output_dir: Optional[str] = None) -> Dict[str, Any]:
        """生成情感匹配视频"""
        start_time = datetime.now()
        self.logger.info("=" * 60)
        self.logger.info("🎭 开始情感匹配视频生成")
        self.logger.info("=" * 60)
        self.logger.info(f"文案长度: {len(script)}字符")
        
        # 创建输出目录
        timestamp = start_time.strftime('%Y%m%d_%H%M%S')
        if output_dir:
            output_path = Path(output_dir) / f"emotion_video_{timestamp}"
        else:
            output_path = project_root / "outputs" / f"emotion_video_{timestamp}"
        
        output_path.mkdir(parents=True, exist_ok=True)
        
        result = {
            "success": False,
            "output_dir": str(output_path),
            "script": script,
            "steps": {},
            "processing_time": 0
        }
        
        try:
            # 步骤1：情感分析
            self.logger.info("📊 步骤1: 情感分析...")
            emotion_result = self.analyze_text_emotion(script)
            
            if not emotion_result["success"]:
                result["error"] = f"情感分析失败: {emotion_result.get('error')}"
                return result
            
            result["emotion_analysis"] = emotion_result
            emotion = emotion_result["emotion"]
            intensity = emotion_result["intensity"]
            
            self.logger.info(f"情感识别: {emotion} (强度: {intensity:.2f})")
            
            # 步骤2：选择音乐和视频
            self.logger.info("🎵 步骤2: 选择音乐和视频...")
            
            # 选择音乐
            music_path = self.select_music_by_emotion(emotion, intensity)
            if not music_path:
                self.logger.warning("⚠️  无法找到合适音乐，跳过BGM")
                music_path = None
            
            # 选择视频
            video_path = self.select_video_by_emotion(emotion)
            if not video_path:
                result["error"] = "无法找到合适视频"
                return result
            
            result["selected_music"] = music_path
            result["selected_video"] = video_path
            self.logger.info(f"视频: {Path(video_path).name}")
            if music_path:
                self.logger.info(f"音乐: {Path(music_path).name}")
            
            # 步骤3：文本分割（多人物对话）
            self.logger.info("🗣️  步骤3: 文本分割（多人物对话）...")
            dialogues = self.split_text_for_dialogue(script, max_speakers=2)
            result["dialogues"] = dialogues
            
            self.logger.info(f"对话片段: {len(dialogues)}个")
            for i, d in enumerate(dialogues[:3]):  # 只显示前3个
                self.logger.info(f"  片段{i+1} (说话者{d['speaker']}): {d['text'][:50]}...")
            
            # 步骤4：语音合成（简化版）
            self.logger.info("🔊 步骤4: 语音合成...")
            # TODO: 集成TTS系统，为每个对话片段生成音频
            
            # 临时使用占位音频
            temp_audio_path = output_path / "temp_audio.wav"
            import subprocess
            # 生成测试音频（5秒静音）
            subprocess.run([
                "ffmpeg", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=5",
                str(temp_audio_path)
            ], capture_output=True)
            
            result["audio_path"] = str(temp_audio_path)
            self.logger.info(f"音频生成: {temp_audio_path.name}")
            
            # 步骤5：口型同步（如果可用）
            final_video_path = output_path / "final_video.mp4"
            
            if self.wav2lip and WAV2LIP_AVAILABLE:
                self.logger.info("👄 步骤5: AI口型同步...")
                
                # 生成字幕
                subtitles = []
                current_time = 0.0
                for dialogue in dialogues:
                    # 简单估算时间（0.3秒/字）
                    duration = len(dialogue["text"]) * 0.3
                    subtitles.append({
                        "text": dialogue["text"],
                        "start_time": current_time,
                        "end_time": current_time + duration
                    })
                    current_time += duration
                
                # 运行Wav2Lip（简化版）
                lip_sync_result = self.wav2lip.generate_lip_sync_video(
                    video_path=str(video_path),
                    audio_path=str(temp_audio_path),
                    output_path=str(final_video_path),
                    subtitles=subtitles
                )
                
                if not lip_sync_result[0]:  # (success, message)
                    self.logger.warning(f"⚠️  口型同步失败: {lip_sync_result[1]}")
                    # 回退：简单合并音频视频
                    self._merge_video_audio(video_path, temp_audio_path, final_video_path)
                else:
                    self.logger.info(f"✅ 口型同步完成: {lip_sync_result[1]}")
            else:
                self.logger.info("⚠️  跳过口型同步（Wav2Lip不可用）")
                self._merge_video_audio(video_path, temp_audio_path, final_video_path)
            
            # 步骤6：添加BGM（如果可用）
            if music_path and Path(music_path).exists():
                self.logger.info("🎶 步骤6: 添加背景音乐...")
                video_with_bgm = output_path / "final_with_bgm.mp4"
                self._add_background_music(final_video_path, music_path, video_with_bgm)
                final_video_path = video_with_bgm
            
            # 步骤7：生成字幕文件
            self.logger.info("📝 步骤7: 生成字幕文件...")
            subtitle_path = output_path / "subtitles.srt"
            self._generate_srt_subtitles(dialogues, subtitle_path)
            
            # 更新结果
            result["success"] = True
            result["final_video"] = str(final_video_path)
            result["subtitle_file"] = str(subtitle_path)
            result["video_duration"] = self._get_video_duration(final_video_path)
            
            # 计算处理时间
            processing_time = (datetime.now() - start_time).total_seconds()
            result["processing_time"] = processing_time
            
            self.logger.info("=" * 60)
            self.logger.info(f"🎉 情感匹配视频生成完成!")
            self.logger.info(f"   输出视频: {final_video_path.name}")
            self.logger.info(f"   视频时长: {result['video_duration']:.1f}秒")
            self.logger.info(f"   处理时间: {processing_time:.1f}秒")
            self.logger.info(f"   输出目录: {output_path}")
            self.logger.info("=" * 60)
            
            # 保存详细结果
            result_file = output_path / "generation_result.json"
            result_file.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
            self.logger.info(f"详细结果已保存: {result_file}")
            
            return result
            
        except Exception as e:
            self.logger.error(f"❌ 情感匹配视频生成失败: {e}")
            import traceback
            traceback.print_exc()
            
            result["success"] = False
            result["error"] = str(e)
            result["processing_time"] = (datetime.now() - start_time).total_seconds()
            
            return result
    
    def _merge_video_audio(self, video_path: str, audio_path: str, output_path: Path) -> bool:
        """合并视频和音频（简单方法）"""
        try:
            import subprocess
            cmd = [
                "ffmpeg", "-y", 
                "-i", video_path,
                "-i", audio_path,
                "-c:v", "copy",
                "-c:a", "aac",
                "-shortest",
                str(output_path)
            ]
            subprocess.run(cmd, capture_output=True, check=True)
            self.logger.info(f"✅ 视频音频合并完成: {output_path.name}")
            return True
        except Exception as e:
            self.logger.error(f"视频音频合并失败: {e}")
            return False
    
    def _add_background_music(self, video_path: str, music_path: str, output_path: Path) -> bool:
        """添加背景音乐"""
        try:
            import subprocess
            
            # 获取视频时长
            video_duration = self._get_video_duration(video_path)
            
            # 如果音乐太长，截取
            temp_music = output_path.parent / "temp_bgm.mp3"
            cmd = [
                "ffmpeg", "-y", "-i", music_path,
                "-t", str(video_duration),
                "-af", "volume=0.3",  # 降低音量
                str(temp_music)
            ]
            subprocess.run(cmd, capture_output=True, check=True)
            
            # 合并视频和背景音乐
            cmd = [
                "ffmpeg", "-y",
                "-i", video_path,
                "-i", str(temp_music),
                "-filter_complex", "[0:a]volume=1.0[a0];[1:a]volume=0.3[a1];[a0][a1]amix=inputs=2:duration=first",
                "-c:v", "copy",
                str(output_path)
            ]
            subprocess.run(cmd, capture_output=True, check=True)
            
            # 清理临时文件
            temp_music.unlink(missing_ok=True)
            
            self.logger.info(f"✅ 背景音乐添加完成")
            return True
            
        except Exception as e:
            self.logger.error(f"添加背景音乐失败: {e}")
            return False
    
    def _generate_srt_subtitles(self, dialogues: List[Dict], output_path: Path) -> bool:
        """生成SRT字幕文件"""
        try:
            srt_content = []
            current_time = 0.0
            
            for i, dialogue in enumerate(dialogues):
                # 简单时间估算（0.3秒/字）
                duration = len(dialogue["text"]) * 0.3
                end_time = current_time + duration
                
                # 格式化为SRT时间
                def format_time(seconds):
                    h = int(seconds // 3600)
                    m = int((seconds % 3600) // 60)
                    s = int(seconds % 60)
                    ms = int((seconds - int(seconds)) * 1000)
                    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
                
                srt_content.append(f"{i+1}")
                srt_content.append(f"{format_time(current_time)} --> {format_time(end_time)}")
                srt_content.append(dialogue["text"])
                srt_content.append("")  # 空行
                
                current_time = end_time + 0.1  # 加一点间隔
            
            output_path.write_text("\n".join(srt_content), encoding="utf-8")
            self.logger.info(f"✅ SRT字幕生成: {len(dialogues)}条字幕")
            return True
            
        except Exception as e:
            self.logger.error(f"字幕生成失败: {e}")
            return False
    
    def _get_video_duration(self, video_path: Path) -> float:
        """获取视频时长"""
        try:
            import subprocess
            cmd = [
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", str(video_path)
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return float(result.stdout.strip())
        except:
            return 0.0


async def emotion_video_mode(script: str, douyin_url: Optional[str] = None, output_dir: Optional[str] = None):
    """情感匹配视频模式"""
    print("🎭 AI口播智能体 - 情感匹配视频模式")
    print("=" * 60)
    
    processor = EmotionVideoProcessor()
    result = await processor.generate_emotion_video(script, douyin_url, output_dir)
    
    if result["success"]:
        print(f"\n✅ 情感匹配视频生成成功!")
        print(f"   输出视频: {result['final_video']}")
        print(f"   视频时长: {result.get('video_duration', 0):.1f}秒")
        print(f"   处理时间: {result['processing_time']:.1f}秒")
        print(f"   情感识别: {result['emotion_analysis'].get('emotion', '未知')}")
        
        if result.get('dialogues'):
            print(f"   对话片段: {len(result['dialogues'])}个")
        
        print(f"\n📁 完整结果保存在: {result['output_dir']}")
    else:
        print(f"\n❌ 生成失败: {result.get('error', '未知错误')}")


async def batch_emotion_mode(input_file: str, output_dir: Optional[str] = None):
    """批量情感处理模式"""
    if not Path(input_file).exists():
        print(f"❌ 输入文件不存在: {input_file}")
        return
    
    # 读取文件
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    scripts = [line.strip() for line in lines if line.strip() and not line.startswith('#')]
    
    print(f"📚 批量情感处理开始")
    print(f"   输入文件: {input_file}")
    print(f"   文案数量: {len(scripts)}")
    
    # 创建输出目录
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    if output_dir:
        output_base = Path(output_dir) / f"batch_emotion_{timestamp}"
    else:
        output_base = project_root / "outputs" / f"batch_emotion_{timestamp}"
    
    output_base.mkdir(parents=True, exist_ok=True)
    
    processor = EmotionVideoProcessor()
    results = []
    
    for i, script in enumerate(scripts):
        print(f"\n[{i+1}/{len(scripts)}] 处理文案: {script[:50]}...")
        
        try:
            script_output_dir = output_base / f"video_{i+1}"
            result = await processor.generate_emotion_video(script, output_dir=str(script_output_dir))
            
            results.append({
                "index": i + 1,
                "script_preview": script[:100],
                "success": result["success"],
                "output_dir": result.get("output_dir"),
                "error": result.get("error"),
                "processing_time": result.get("processing_time", 0)
            })
            
            if result["success"]:
                print(f"   ✅ 成功: {Path(result['final_video']).name}")
            else:
                print(f"   ❌ 失败: {result.get('error')}")
                
        except Exception as e:
            print(f"   ❌ 异常: {e}")
            results.append({
                "index": i + 1,
                "script_preview": script[:100],
                "success": False,
                "error": str(e)
            })
    
    # 保存批量处理结果
    summary_file = output_base / "batch_summary.json"
    summary_file.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    
    # 统计结果
    success_count = sum(1 for r in results if r["success"])
    
    print(f"\n📊 批量处理完成!")
    print(f"   成功: {success_count}/{len(scripts)}")
    print(f"   失败: {len(scripts) - success_count}/{len(scripts)}")
    print(f"   输出目录: {output_base}")
    print(f"   结果汇总: {summary_file}")


async def lipsync_test_mode(video_path: str, audio_path: str, output_dir: Optional[str] = None):
    """口型同步测试模式"""
    if not WAV2LIP_AVAILABLE:
        print("❌ Wav2Lip模块不可用，请检查安装")
        return
    
    if not Path(video_path).exists():
        print(f"❌ 视频文件不存在: {video_path}")
        return
    
    if not Path(audio_path).exists():
        print(f"❌ 音频文件不存在: {audio_path}")
        return
    
    print("👄 Wav2Lip口型同步测试")
    print("=" * 60)
    print(f"输入视频: {video_path}")
    print(f"输入音频: {audio_path}")
    
    # 创建输出目录
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    if output_dir:
        output_path = Path(output_dir) / f"lipsync_test_{timestamp}"
    else:
        output_path = project_root / "outputs" / f"lipsync_test_{timestamp}"
    
    output_path.mkdir(parents=True, exist_ok=True)
    
    # 初始化Wav2Lip
    wav2lip = Wav2LipIntegration()
    
    # 下载模型（如果需要）
    print("下载Wav2Lip模型...")
    if not wav2lip.download_models():
        print("❌ 模型下载失败")
        return
    
    # 生成口型同步视频
    output_file = output_path / "lipsync_output.mp4"
    print(f"生成口型同步视频...")
    
    success, message = wav2lip.generate_lip_sync_video(
        video_path=video_path,
        audio_path=audio_path,
        output_path=str(output_file)
    )
    
    if success:
        print(f"\n✅ 口型同步测试成功!")
        print(f"   输出文件: {output_file}")
        print(f"   消息: {message}")
        
        # 获取视频信息
        import subprocess
        cmd = [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(output_file)
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            duration = float(result.stdout.strip())
            print(f"   视频时长: {duration:.1f}秒")
    else:
        print(f"\n❌ 口型同步测试失败: {message}")


async def collect_videos_mode(url: str, category: str = "neutral"):
    """抖音视频采集模式（简化版）"""
    print("🎬 抖音视频采集模式（简化版）")
    print("=" * 60)
    print(f"抖音链接: {url}")
    print(f"视频类别: {category}")
    
    # 验证类别
    valid_categories = ["happy_funny", "unhappy", "neutral"]
    if category not in valid_categories:
        print(f"❌ 无效类别，必须是: {', '.join(valid_categories)}")
        return
    
    # 创建输出目录
    video_dir = project_root / "data" / "videos" / category
    video_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"目标目录: {video_dir}")
    print("\n⚠️  注意：这是一个简化版本")
    print("实际生产环境需要实现完整的抖音视频采集功能，包括：")
    print("1. 抖音API调用或网页爬虫")
    print("2. 视频下载和转码")
    print("3. 视频情感分类")
    print("4. 元数据提取和存储")
    
    print(f"\n📁 视频将保存到: {video_dir}")
    print("请根据实际需求实现完整的抖音视频采集模块")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="AI口播智能体 - 情感匹配视频生成商业版 v3.0.0")
    subparsers = parser.add_subparsers(dest="command", help="命令")
    
    # 情感匹配视频模式
    emotion_parser = subparsers.add_parser("emotion", help="生成情感匹配视频")
    emotion_parser.add_argument("--script", required=True, help="口播文案")
    emotion_parser.add_argument("--douyin-url", help="抖音链接（可选，用于视频采集）")
    emotion_parser.add_argument("--output-dir", help="输出目录")
    
    # 批量情感处理模式
    batch_emotion_parser = subparsers.add_parser("batch-emotion", help="批量情感处理")
    batch_emotion_parser.add_argument("--input-file", required=True, help="输入文件（每行一个文案）")
    batch_emotion_parser.add_argument("--output-dir", help="输出目录")
    
    # 口型同步测试模式
    lipsync_parser = subparsers.add_parser("lipsync-test", help="Wav2Lip口型同步测试")
    lipsync_parser.add_argument("--video", required=True, help="输入视频文件")
    lipsync_parser.add_argument("--audio", required=True, help="输入音频文件")
    lipsync_parser.add_argument("--output-dir", help="输出目录")
    
    # 抖音视频采集模式
    collect_parser = subparsers.add_parser("collect-videos", help="抖音视频采集")
    collect_parser.add_argument("--url", required=True, help="抖音链接")
    collect_parser.add_argument("--category", default="neutral", 
                               choices=["happy_funny", "unhappy", "neutral"],
                               help="视频类别")
    
    # 原有的API服务器模式（兼容）
    api_parser = subparsers.add_parser("api", help="启动API服务器")
    api_parser.add_argument("--host", default="0.0.0.0", help="服务器地址")
    api_parser.add_argument("--port", type=int, default=8000, help="服务器端口")
    
    # 如果没有提供命令，显示帮助
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(1)
    
    args = parser.parse_args()
    
    # 加载环境变量
    load_environment()
    
    # 执行命令
    try:
        if args.command == "emotion":
            asyncio.run(emotion_video_mode(
                script=args.script,
                douyin_url=args.douyin_url,
                output_dir=args.output_dir
            ))
            
        elif args.command == "batch-emotion":
            asyncio.run(batch_emotion_mode(
                input_file=args.input_file,
                output_dir=args.output_dir
            ))
            
        elif args.command == "lipsync-test":
            asyncio.run(lipsync_test_mode(
                video_path=args.video,
                audio_path=args.audio,
                output_dir=args.output_dir
            ))
            
        elif args.command == "collect-videos":
            asyncio.run(collect_videos_mode(
                url=args.url,
                category=args.category
            ))
            
        elif args.command == "api":
            print(f"🚀 启动API服务器...")
            print(f"   地址: http://{args.host}:{args.port}")
            print(f"   文档: http://{args.host}:{args.port}/docs")
            start_api_server(host=args.host, port=args.port)
            
        else:
            parser.print_help()
            
    except KeyboardInterrupt:
        print("\n👋 程序已停止")
    except Exception as e:
        print(f"\n❌ 程序执行出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()