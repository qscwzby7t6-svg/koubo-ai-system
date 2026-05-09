"""视频后期处理器 - 将口播文案转换为完整视频

功能：
1. 从文案生成音频
2. 创建字幕文件（带时间戳）
3. 匹配背景音乐
4. 合成数字人视频、字幕、BGM
5. 输出最终视频文件
"""

import os
import json
import tempfile
import subprocess
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple
from datetime import timedelta

import requests
from loguru import logger
from ..audio_processor.tts_client import TTSClient, get_tts_client
from ..common.llm_client_simple import get_simple_llm_client
from ..common.config import get_config


class VideoPostProcessor:
    """视频合成中心 - 自动化视频后期处理"""
    
    def __init__(self, 
                 tts_client: Optional[TTSClient] = None,
                 ffmpeg_path: str = "ffmpeg",
                 assets_dir: Optional[str] = None):
        """
        初始化视频后期处理器
        
        Args:
            tts_client: TTS客户端实例
            ffmpeg_path: FFmpeg可执行文件路径
            assets_dir: 素材目录（背景音乐、图片等）
        """
        self.tts = tts_client or get_tts_client()
        self.ffmpeg_path = ffmpeg_path
        self.config = get_config()
        
        # 设置素材目录
        if assets_dir:
            self.assets_dir = Path(assets_dir)
        else:
            project_root = Path(__file__).parent.parent.parent
            self.assets_dir = project_root / "assets"
        
        # 确保素材目录存在
        self.assets_dir.mkdir(parents=True, exist_ok=True)
        (self.assets_dir / "music").mkdir(exist_ok=True)
        (self.assets_dir / "backgrounds").mkdir(exist_ok=True)
        (self.assets_dir / "outputs").mkdir(exist_ok=True)
        
        self.llm = get_simple_llm_client()
        logger.info(f"视频后期处理器初始化完成，素材目录: {self.assets_dir}")
    
    def create_video_from_script(self, 
                                 script: str,
                                 style: str = "casual",
                                 output_path: Optional[str] = None,
                                 avatar_video_path: Optional[str] = None,
                                 bgm_enabled: bool = True,
                                 subtitle_enabled: bool = True) -> Dict[str, Any]:
        """
        从口播文案创建完整视频
        
        Args:
            script: 口播文案
            style: 视频风格 (影响BGM和视觉风格)
            output_path: 输出视频路径
            avatar_video_path: 数字人视频路径（可选）
            bgm_enabled: 是否添加背景音乐
            subtitle_enabled: 是否添加字幕
            
        Returns:
            {
                "success": bool,
                "video_path": str,
                "audio_path": str,
                "subtitle_path": str,
                "bgm_path": str,
                "duration": float,
                "title": str,
                "description": str,
                "tags": List[str],
                "cover_suggestions": List[str],
                "error": str
            }
        """
        try:
            # 生成输出路径
            if not output_path:
                import time
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                output_path = str(self.assets_dir / "outputs" / f"video_{timestamp}.mp4")
            
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            logger.info(f"开始创建视频: {output_path}")
            logger.info(f"文案长度: {len(script)}字符")
            logger.info(f"风格: {style}")
            
            # 1. 生成音频
            audio_result = self._generate_audio(script, output_path)
            if not audio_result["success"]:
                return {
                    "success": False,
                    "error": f"音频生成失败: {audio_result.get('error')}",
                    "audio_path": audio_result.get("path")
                }
            
            audio_path = audio_result["path"]
            audio_duration = audio_result["duration"]
            
            # 2. 分析文案情感并生成元数据
            metadata = self._analyze_script_and_generate_metadata(script, style)
            
            # 3. 生成字幕
            subtitle_path = None
            if subtitle_enabled:
                subtitle_result = self._generate_subtitles(script, audio_path, metadata)
                if subtitle_result["success"]:
                    subtitle_path = subtitle_result["path"]
            
            # 4. 选择背景音乐
            bgm_path = None
            if bgm_enabled:
                bgm_result = self._select_and_prepare_bgm(metadata, audio_duration)
                if bgm_result["success"]:
                    bgm_path = bgm_result["path"]
            
            # 5. 准备视频背景
            video_background = self._prepare_video_background(avatar_video_path, audio_duration, metadata)
            
            # 6. 合成最终视频
            final_result = self._compose_final_video(
                video_background=video_background["path"],
                audio_path=audio_path,
                subtitle_path=subtitle_path,
                bgm_path=bgm_path,
                output_path=output_path,
                audio_duration=audio_duration,
                metadata=metadata
            )
            
            if not final_result["success"]:
                return {
                    "success": False,
                    "error": f"视频合成失败: {final_result.get('error')}",
                    "audio_path": audio_path,
                    "subtitle_path": subtitle_path,
                    "bgm_path": bgm_path
                }
            
            # 7. 生成封面建议
            cover_suggestions = self._generate_cover_suggestions(script, metadata)
            
            return {
                "success": True,
                "video_path": str(output_path),
                "audio_path": audio_path,
                "subtitle_path": subtitle_path,
                "bgm_path": bgm_path,
                "duration": audio_duration,
                "title": metadata.get("title", "AI口播视频"),
                "description": metadata.get("description", script[:100] + "..."),
                "tags": metadata.get("tags", []),
                "cover_suggestions": cover_suggestions,
                "metadata": metadata
            }
            
        except Exception as e:
            logger.error(f"视频创建失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _generate_audio(self, script: str, output_path: Path) -> Dict[str, Any]:
        """生成音频文件"""
        try:
            # 创建临时音频文件
            temp_dir = tempfile.mkdtemp()
            audio_filename = Path(output_path).stem + ".mp3"
            audio_path = Path(temp_dir) / audio_filename
            
            logger.info(f"生成音频: {audio_path}")
            
            # 使用TTS合成语音
            success = self.tts.synthesize(script, str(audio_path))
            
            if not success or not audio_path.exists():
                return {
                    "success": False,
                    "error": "TTS合成失败",
                    "path": str(audio_path)
                }
            
            # 获取音频时长
            duration = self._get_audio_duration(str(audio_path))
            
            logger.success(f"音频生成成功: {audio_path} ({duration:.1f}秒)")
            
            return {
                "success": True,
                "path": str(audio_path),
                "duration": duration,
                "size": audio_path.stat().st_size
            }
            
        except Exception as e:
            logger.error(f"音频生成失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _get_audio_duration(self, audio_path: str) -> float:
        """获取音频时长"""
        try:
            cmd = [
                self.ffmpeg_path,
                "-i", audio_path,
                "-f", "null",
                "-"
            ]
            
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                timeout=10
            )
            
            # 从ffmpeg输出中提取时长
            import re
            duration_match = re.search(r"time=(\d+:\d+:\d+\.\d+)", result.stderr)
            if duration_match:
                time_str = duration_match.group(1)
                h, m, s = map(float, time_str.split(':'))
                return h * 3600 + m * 60 + s
            
            # 备用方法
            cmd = [
                "ffprobe",
                "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                audio_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                return float(result.stdout.strip())
            
            return 0.0
            
        except:
            return 0.0
    
    def _analyze_script_and_generate_metadata(self, script: str, style: str) -> Dict[str, Any]:
        """分析文案并生成元数据"""
        try:
            prompt = f"""请分析以下口播文案，并生成视频元数据。

文案风格: {style}
口播文案:
{script[:500]}...

请提供:
1. 一个吸引人的视频标题（15字以内）
2. 一段视频描述（50-100字）
3. 3-5个相关的话题标签
4. 文案的情感基调（如：积极、专业、轻松、教育、激励等）
5. 适合的背景音乐类型（如：轻快、舒缓、激昂、科技感、自然等）
6. 建议的封面风格（如：文字突出、人物特写、场景展示、概念设计等）

请以JSON格式回复，包含以下字段:
- title: 标题
- description: 描述
- tags: 标签列表
- emotion: 情感基调
- bgm_type: 背景音乐类型
- cover_style: 封面风格
- keywords: 关键词列表"""

            response = self.llm.chat_simple(prompt)
            
            # 尝试解析JSON
            try:
                import re
                # 提取JSON部分
                json_match = re.search(r'\{.*\}', response, re.DOTALL)
                if json_match:
                    metadata = json.loads(json_match.group())
                else:
                    # 如果没有找到JSON，创建默认元数据
                    metadata = {
                        "title": f"AI口播 - {script[:20]}...",
                        "description": script[:100] + "...",
                        "tags": ["AI口播", "知识分享", "短视频"],
                        "emotion": "专业",
                        "bgm_type": "轻快",
                        "cover_style": "文字突出",
                        "keywords": ["AI", "技术", "口播"]
                    }
            except:
                # 如果JSON解析失败，创建默认元数据
                metadata = {
                    "title": f"AI口播 - {script[:20]}...",
                    "description": script[:100] + "...",
                    "tags": ["AI口播", "知识分享", "短视频"],
                    "emotion": "专业",
                    "bgm_type": "轻快",
                    "cover_style": "文字突出",
                    "keywords": ["AI", "技术", "口播"]
                }
            
            # 根据style添加特定标签
            if style == "professional":
                metadata["tags"].extend(["专业分享", "职场技能"])
            elif style == "viral":
                metadata["tags"].extend(["爆款", "热门", "必看"])
            elif style == "educational":
                metadata["tags"].extend(["知识", "学习", "教育"])
            elif style == "casual":
                metadata["tags"].extend(["轻松", "日常", "聊天"])
            
            logger.debug(f"生成元数据: {metadata}")
            return metadata
            
        except Exception as e:
            logger.warning(f"元数据生成失败，使用默认值: {e}")
            return {
                "title": f"AI口播 - {script[:20]}...",
                "description": script[:100] + "...",
                "tags": ["AI口播", style, "短视频"],
                "emotion": "中性",
                "bgm_type": "轻快",
                "cover_style": "文字突出",
                "keywords": ["AI", "口播", "视频"]
            }
    
    def _generate_subtitles(self, script: str, audio_path: str, metadata: Dict) -> Dict[str, Any]:
        """生成字幕文件（SRT格式）"""
        try:
            # 首先获取音频时长
            duration = self._get_audio_duration(audio_path)
            if duration <= 0:
                return {
                    "success": False,
                    "error": "无法获取音频时长",
                    "path": None
                }
            
            # 分割文案为句子
            import re
            sentences = re.split(r'[。！？；]', script)
            sentences = [s.strip() for s in sentences if s.strip()]
            
            if not sentences:
                return {
                    "success": False,
                    "error": "文案为空",
                    "path": None
                }
            
            # 计算每句的时间分配
            total_chars = sum(len(s) for s in sentences)
            if total_chars == 0:
                return {
                    "success": False,
                    "error": "文案字符数为零",
                    "path": None
                }
            
            # 创建临时字幕文件
            temp_dir = tempfile.mkdtemp()
            subtitle_path = Path(temp_dir) / "subtitles.srt"
            
            # 生成SRT字幕
            with open(subtitle_path, "w", encoding="utf-8") as f:
                current_time = 0.0
                
                for i, sentence in enumerate(sentences):
                    # 计算这句话的时长（基于字符比例）
                    sentence_ratio = len(sentence) / total_chars
                    sentence_duration = duration * sentence_ratio
                    
                    # 确保每句至少1秒，最多10秒
                    sentence_duration = max(1.0, min(sentence_duration, 10.0))
                    
                    # 计算时间戳
                    start_time = current_time
                    end_time = current_time + sentence_duration
                    
                    # 格式化为SRT时间格式
                    def format_time(seconds):
                        td = timedelta(seconds=seconds)
                        hours = int(td.total_seconds() // 3600)
                        minutes = int((td.total_seconds() % 3600) // 60)
                        secs = td.total_seconds() % 60
                        return f"{hours:02d}:{minutes:02d}:{secs:06.3f}".replace('.', ',')
                    
                    start_str = format_time(start_time)
                    end_str = format_time(end_time)
                    
                    # 写入字幕条目
                    f.write(f"{i+1}\n")
                    f.write(f"{start_str} --> {end_str}\n")
                    f.write(f"{sentence}\n\n")
                    
                    current_time += sentence_duration
            
            logger.success(f"字幕生成成功: {subtitle_path}")
            
            return {
                "success": True,
                "path": str(subtitle_path),
                "sentence_count": len(sentences),
                "duration": duration
            }
            
        except Exception as e:
            logger.error(f"字幕生成失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "path": None
            }
    
    def _select_and_prepare_bgm(self, metadata: Dict, video_duration: float) -> Dict[str, Any]:
        """选择并准备背景音乐"""
        try:
            bgm_type = metadata.get("bgm_type", "轻快")
            emotion = metadata.get("emotion", "中性")
            
            # 音乐库映射
            music_library = {
                "轻快": ["upbeat1.mp3", "upbeat2.mp3"],
                "舒缓": ["calm1.mp3", "calm2.mp3"],
                "激昂": ["epic1.mp3", "epic2.mp3"],
                "科技感": ["tech1.mp3", "tech2.mp3"],
                "自然": ["nature1.mp3", "nature2.mp3"]
            }
            
            # 选择音乐文件
            music_files = music_library.get(bgm_type, music_library["轻快"])
            music_dir = self.assets_dir / "music"
            
            # 检查是否有本地音乐文件
            available_music = []
            for music_file in music_files:
                music_path = music_dir / music_file
                if music_path.exists():
                    available_music.append(str(music_path))
            
            # 如果没有本地音乐，使用默认或从网络获取
            if not available_music:
                logger.warning("无本地背景音乐，将创建无声背景")
                return {
                    "success": False,
                    "error": "无可用背景音乐",
                    "path": None
                }
            
            # 选择第一个可用的音乐
            bgm_path = available_music[0]
            
            # 创建临时音乐文件（裁剪到视频长度）
            temp_dir = tempfile.mkdtemp()
            temp_bgm_path = Path(temp_dir) / "bgm_processed.mp3"
            
            # 裁剪音乐到视频时长
            cmd = [
                self.ffmpeg_path,
                "-i", bgm_path,
                "-t", str(video_duration),
                "-af", "volume=0.2",  # 降低音量到20%
                "-y",
                str(temp_bgm_path)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0 and temp_bgm_path.exists():
                logger.success(f"背景音乐准备完成: {temp_bgm_path}")
                return {
                    "success": True,
                    "path": str(temp_bgm_path),
                    "original_path": bgm_path,
                    "type": bgm_type,
                    "volume": 0.2
                }
            else:
                logger.warning(f"背景音乐处理失败，使用原始文件: {result.stderr[:100]}")
                return {
                    "success": True,
                    "path": bgm_path,
                    "type": bgm_type,
                    "volume": 0.3  # 原始文件音量稍高
                }
                
        except Exception as e:
            logger.warning(f"背景音乐选择失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "path": None
            }
    
    def _prepare_video_background(self, 
                                  avatar_video_path: Optional[str],
                                  duration: float,
                                  metadata: Dict) -> Dict[str, Any]:
        """准备视频背景（数字人视频或静态背景）"""
        try:
            # 如果有数字人视频，使用它
            if avatar_video_path and Path(avatar_video_path).exists():
                # 检查视频时长是否足够
                video_duration = self._get_video_duration(avatar_video_path)
                if video_duration >= duration:
                    logger.info(f"使用数字人视频作为背景: {avatar_video_path}")
                    return {
                        "success": True,
                        "path": avatar_video_path,
                        "type": "avatar",
                        "duration": video_duration
                    }
                else:
                    logger.warning(f"数字人视频时长不足 ({video_duration}s < {duration}s)")
            
            # 否则创建纯色背景
            temp_dir = tempfile.mkdtemp()
            bg_path = Path(temp_dir) / "background.mp4"
            
            # 根据情感基调选择背景颜色
            emotion = metadata.get("emotion", "中性")
            color_map = {
                "积极": "0x2ECC71",  # 绿色
                "专业": "0x3498DB",  # 蓝色
                "轻松": "0xF1C40F",  # 黄色
                "教育": "0x9B59B6",  # 紫色
                "激励": "0xE74C3C",  # 红色
                "中性": "0x2C3E50"   # 深蓝灰
            }
            
            bg_color = color_map.get(emotion, color_map["中性"])
            
            # 创建纯色背景视频
            resolution = self.config.get("video", {}).get("resolution", "720x1280")
            width, height = map(int, resolution.split('x'))
            fps = self.config.get("video", {}).get("fps", 30)
            
            cmd = [
                self.ffmpeg_path,
                "-f", "lavfi",
                "-i", f"color=c={bg_color}:s={width}x{height}:d={duration}",
                "-c:v", "libx264",
                "-t", str(duration),
                "-pix_fmt", "yuv420p",
                "-y",
                str(bg_path)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0 and bg_path.exists():
                logger.info(f"创建纯色背景: {bg_color}, {duration}秒")
                return {
                    "success": True,
                    "path": str(bg_path),
                    "type": "solid_color",
                    "color": bg_color,
                    "duration": duration
                }
            else:
                logger.error(f"背景创建失败: {result.stderr[:100]}")
                # 尝试更简单的方法
                return self._create_simple_background(duration, temp_dir)
                
        except Exception as e:
            logger.error(f"背景准备失败: {e}")
            return self._create_simple_background(duration, tempfile.mkdtemp())
    
    def _get_video_duration(self, video_path: str) -> float:
        """获取视频时长"""
        try:
            cmd = [
                "ffprobe",
                "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                video_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                return float(result.stdout.strip())
            return 0.0
        except:
            return 0.0
    
    def _create_simple_background(self, duration: float, temp_dir: str) -> Dict[str, Any]:
        """创建简单背景（备用方法）"""
        try:
            bg_path = Path(temp_dir) / "simple_bg.mp4"
            
            # 使用最简单的命令
            cmd = [
                self.ffmpeg_path,
                "-f", "lavfi",
                "-i", f"color=c=0x2C3E50:s=720x1280:d={duration}",
                "-y",
                str(bg_path)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0 and bg_path.exists():
                return {
                    "success": True,
                    "path": str(bg_path),
                    "type": "simple_color",
                    "color": "0x2C3E50",
                    "duration": duration
                }
            else:
                # 最后的手段：创建静态图片视频
                return self._create_static_image_background(duration, temp_dir)
                
        except Exception as e:
            logger.error(f"简单背景创建失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "path": None
            }
    
    def _create_static_image_background(self, duration: float, temp_dir: str) -> Dict[str, Any]:
        """创建静态图片背景"""
        try:
            # 创建简单黑色背景
            bg_path = Path(temp_dir) / "static_bg.mp4"
            
            cmd = [
                self.ffmpeg_path,
                "-loop", "1",
                "-i", "https://via.placeholder.com/720x1280/2C3E50/FFFFFF?text=AI+口播",
                "-c:v", "libx264",
                "-t", str(duration),
                "-pix_fmt", "yuv420p",
                "-y",
                str(bg_path)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0 and bg_path.exists():
                return {
                    "success": True,
                    "path": str(bg_path),
                    "type": "static_image",
                    "duration": duration
                }
            else:
                # 创建纯黑背景
                cmd = [
                    self.ffmpeg_path,
                    "-f", "lavfi",
                    "-i", "color=c=black:s=720x1280",
                    "-t", str(duration),
                    "-y",
                    str(bg_path)
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                
                return {
                    "success": result.returncode == 0,
                    "path": str(bg_path) if bg_path.exists() else None,
                    "type": "black",
                    "duration": duration
                }
                
        except Exception as e:
            logger.error(f"静态背景创建失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "path": None
            }
    
    def _compose_final_video(self,
                            video_background: str,
                            audio_path: str,
                            subtitle_path: Optional[str],
                            bgm_path: Optional[str],
                            output_path: Path,
                            audio_duration: float,
                            metadata: Dict) -> Dict[str, Any]:
        """合成最终视频"""
        try:
            if not video_background or not Path(video_background).exists():
                return {
                    "success": False,
                    "error": "视频背景不存在",
                    "path": None
                }
            
            if not audio_path or not Path(audio_path).exists():
                return {
                    "success": False,
                    "error": "音频文件不存在",
                    "path": None
                }
            
            logger.info(f"开始合成最终视频: {output_path}")
            logger.info(f"背景: {video_background}")
            logger.info(f"音频: {audio_path}")
            logger.info(f"字幕: {subtitle_path}")
            logger.info(f"BGM: {bgm_path}")
            
            # 构建复杂的FFmpeg命令
            filter_complex_parts = []
            
            # 基础：背景视频流
            filter_complex_parts.append("[0:v]scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1[vbg]")
            
            # 如果有字幕
            if subtitle_path and Path(subtitle_path).exists():
                filter_complex_parts.append("[vbg]subtitles='{}':force_style='FontName=Microsoft YaHei,FontSize=36,PrimaryColour=&HFFFFFF&,OutlineColour=&H000000&,BorderStyle=3,Outline=1,Shadow=0,MarginV=80'[vsub]".format(
                    subtitle_path.replace("'", "'\\''")
                ))
                video_input = "[vsub]"
            else:
                video_input = "[vbg]"
            
            # 如果有背景音乐
            if bgm_path and Path(bgm_path).exists():
                # 合并主音频和背景音乐
                filter_complex_parts.append("[1:a]volume=1.0[a1]")
                filter_complex_parts.append("[2:a]volume=0.2[a2]")
                filter_complex_parts.append("[a1][a2]amix=inputs=2:duration=first:dropout_transition=2[amixed]")
                
                # 构建命令
                cmd = [
                    self.ffmpeg_path,
                    "-i", video_background,      # 输入0：视频背景
                    "-i", audio_path,           # 输入1：主音频
                    "-i", bgm_path,             # 输入2：背景音乐
                    "-filter_complex", ";".join(filter_complex_parts),
                    "-map", video_input,
                    "-map", "[amixed]",
                    "-c:v", "libx264",
                    "-c:a", "aac",
                    "-preset", "medium",
                    "-crf", "23",
                    "-shortest",
                    "-y",
                    str(output_path)
                ]
            else:
                # 只有主音频
                cmd = [
                    self.ffmpeg_path,
                    "-i", video_background,
                    "-i", audio_path,
                    "-filter_complex", ";".join(filter_complex_parts),
                    "-map", video_input,
                    "-map", "1:a",
                    "-c:v", "libx264",
                    "-c:a", "aac",
                    "-preset", "medium",
                    "-crf", "23",
                    "-shortest",
                    "-y",
                    str(output_path)
                ]
            
            logger.debug(f"执行FFmpeg命令: {' '.join(cmd)}")
            
            # 执行命令
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5分钟超时
            )
            
            if result.returncode == 0 and output_path.exists():
                output_size = output_path.stat().st_size
                logger.success(f"视频合成成功: {output_path} ({output_size:,}字节)")
                
                return {
                    "success": True,
                    "path": str(output_path),
                    "size": output_size,
                    "duration": audio_duration,
                    "command": " ".join(cmd)
                }
            else:
                error_msg = result.stderr[-500:] if result.stderr else "未知错误"
                logger.error(f"视频合成失败: {error_msg}")
                
                # 尝试简化方法
                return self._simple_video_compose(
                    video_background, audio_path, output_path
                )
                
        except subprocess.TimeoutExpired:
            logger.error("视频合成超时")
            return {
                "success": False,
                "error": "合成超时",
                "path": None
            }
        except Exception as e:
            logger.error(f"视频合成异常: {e}")
            return {
                "success": False,
                "error": str(e),
                "path": None
            }
    
    def _simple_video_compose(self, video_path: str, audio_path: str, output_path: Path) -> Dict[str, Any]:
        """简化视频合成（备用方法）"""
        try:
            cmd = [
                self.ffmpeg_path,
                "-i", video_path,
                "-i", audio_path,
                "-c:v", "copy",
                "-c:a", "aac",
                "-map", "0:v:0",
                "-map", "1:a:0",
                "-shortest",
                "-y",
                str(output_path)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0 and output_path.exists():
                logger.warning(f"使用简化方法合成视频成功: {output_path}")
                return {
                    "success": True,
                    "path": str(output_path),
                    "method": "simple",
                    "size": output_path.stat().st_size
                }
            else:
                return {
                    "success": False,
                    "error": f"简化方法失败: {result.stderr[:200] if result.stderr else '未知错误'}",
                    "path": None
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"简化方法异常: {e}",
                "path": None
            }
    
    def _generate_cover_suggestions(self, script: str, metadata: Dict) -> List[str]:
        """生成封面图建议"""
        try:
            title = metadata.get("title", "AI口播")
            emotion = metadata.get("emotion", "专业")
            cover_style = metadata.get("cover_style", "文字突出")
            keywords = metadata.get("keywords", ["AI", "口播"])
            
            prompt = f"""根据以下信息生成3个视频封面图设计建议：

视频标题: {title}
情感基调: {emotion}
封面风格: {cover_style}
关键词: {', '.join(keywords)}
文案摘要: {script[:200]}...

请提供3个具体的设计建议，每个建议包含：
1. 视觉风格描述（如：极简风、科技感、温馨、专业等）
2. 主要元素（如：文字排版、人物形象、抽象图形等）
3. 配色方案
4. 一句话描述

请用清晰的格式回复，便于设计师理解。"""

            response = self.llm.chat_simple(prompt)
            
            # 简单分割建议
            suggestions = []
            lines = response.split('\n')
            current_suggestion = []
            
            for line in lines:
                line = line.strip()
                if line and (line.startswith('1.') or line.startswith('2.') or line.startswith('3.')):
                    if current_suggestion:
                        suggestions.append('\n'.join(current_suggestion))
                        current_suggestion = []
                if line:
                    current_suggestion.append(line)
            
            if current_suggestion:
                suggestions.append('\n'.join(current_suggestion))
            
            # 确保至少有3个建议
            while len(suggestions) < 3:
                suggestions.append(f"建议 {len(suggestions)+1}: 使用{emotion}风格的{cover_style}设计，突出'{title}'主题")
            
            return suggestions[:3]  # 最多返回3个
            
        except Exception as e:
            logger.warning(f"封面建议生成失败: {e}")
            return [
                "建议1: 使用简洁文字排版，突出视频标题，搭配与内容相关的背景色",
                "建议2: 结合关键词设计抽象图形背景，文字采用对比色突出",
                "建议3: 使用与情感基调相符的图片背景，标题文字加粗显示"
            ]


def create_video_from_script(script: str, **kwargs) -> Dict[str, Any]:
    """
    快捷函数：从文案创建视频
    """
    processor = VideoPostProcessor(**kwargs)
    return processor.create_video_from_script(script, **kwargs)