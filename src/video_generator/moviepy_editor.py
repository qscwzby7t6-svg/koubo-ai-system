"""MoviePy视频编辑器 - 自动剪辑、字幕合成、背景音乐匹配"""

import os
import json
import random
import tempfile
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple
from datetime import timedelta

from loguru import logger

try:
    from moviepy.editor import *
    MOVIEPY_AVAILABLE = True
except ImportError:
    logger.warning("MoviePy未安装，视频编辑功能受限")
    MOVIEPY_AVAILABLE = False


class MoviePyEditor:
    """MoviePy视频编辑器 - 提供完整的视频制作功能"""
    
    def __init__(self, assets_dir: Optional[str] = None):
        """
        初始化视频编辑器
        
        Args:
            assets_dir: 素材库目录（包含背景音乐、视频素材等）
        """
        if not MOVIEPY_AVAILABLE:
            raise ImportError("MoviePy库未安装，请运行: pip install moviepy")
        
        self.assets_dir = Path(assets_dir or "/workspace/koubo-ai/assets")
        self.temp_dir = Path(tempfile.gettempdir()) / "koubo_video_editor"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        # 素材库结构
        self.music_dir = self.assets_dir / "music"
        self.video_clips_dir = self.assets_dir / "video_clips"
        self.images_dir = self.assets_dir / "images"
        self.fonts_dir = self.assets_dir / "fonts"
        
        # 创建默认目录
        for dir_path in [self.music_dir, self.video_clips_dir, self.images_dir, self.fonts_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        # 默认字体（如果不存在则使用系统字体）
        self.default_font = self._find_font()
        
        logger.info(f"MoviePy视频编辑器初始化完成，素材目录: {self.assets_dir}")
    
    def _find_font(self) -> str:
        """查找可用的中文字体"""
        
        # 优先使用自带字体
        font_paths = [
            self.fonts_dir / "simhei.ttf",  # 黑体
            self.fonts_dir / "simsun.ttc",  # 宋体
            self.fonts_dir / "msyh.ttc",    # 微软雅黑
        ]
        
        for font_path in font_paths:
            if font_path.exists():
                return str(font_path)
        
        # 尝试系统字体
        system_fonts = [
            "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/System/Library/Fonts/PingFang.ttc",  # macOS
            "C:/Windows/Fonts/msyh.ttc",           # Windows
        ]
        
        for font_path in system_fonts:
            if Path(font_path).exists():
                return font_path
        
        # 使用MoviePy默认字体
        return None
    
    def create_video_with_audio(
        self,
        audio_path: str,
        output_path: str,
        background_type: str = "color",
        bg_color: Tuple[int, int, int] = (20, 20, 30),
        duration: Optional[float] = None,
        resolution: Tuple[int, int] = (1080, 1920)
    ) -> Dict[str, Any]:
        """
        创建带音频的视频（音频驱动）
        
        Args:
            audio_path: 音频文件路径
            output_path: 输出视频路径
            background_type: 背景类型 ("color", "image", "video")
            bg_color: 背景颜色（RGB）
            duration: 视频时长（秒），None则使用音频时长
            resolution: 视频分辨率（宽, 高）
            
        Returns:
            {
                "success": bool,
                "output_path": str,
                "duration": float,
                "error": str
            }
        """
        try:
            # 加载音频
            audio_clip = AudioFileClip(audio_path)
            video_duration = duration or audio_clip.duration
            
            # 创建背景
            if background_type == "color":
                # 纯色背景
                bg_clip = ColorClip(
                    size=resolution,
                    color=bg_color,
                    duration=video_duration
                )
            elif background_type == "image":
                # 图片背景
                bg_clip = self._create_image_background(resolution, video_duration)
            elif background_type == "video":
                # 视频背景
                bg_clip = self._create_video_background(resolution, video_duration)
            else:
                # 默认纯色背景
                bg_clip = ColorClip(
                    size=resolution,
                    color=bg_color,
                    duration=video_duration
                )
            
            # 设置音频
            bg_clip = bg_clip.set_audio(audio_clip)
            
            # 导出视频
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 设置输出参数
            temp_output = self.temp_dir / f"temp_{output_path.name}"
            
            bg_clip.write_videofile(
                str(temp_output),
                fps=24,
                codec="libx264",
                audio_codec="aac",
                temp_audiofile=str(self.temp_dir / "temp_audio.m4a"),
                remove_temp=True,
                verbose=False,
                logger=None
            )
            
            # 重命名到最终输出路径
            temp_output.rename(output_path)
            
            return {
                "success": True,
                "output_path": str(output_path),
                "duration": video_duration,
                "resolution": f"{resolution[0]}x{resolution[1]}",
                "background_type": background_type
            }
            
        except Exception as e:
            logger.error(f"创建视频失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "audio_path": audio_path
            }
    
    def _create_image_background(self, resolution: Tuple[int, int], duration: float) -> VideoClip:
        """创建图片背景"""
        
        # 查找可用的背景图片
        image_files = list(self.images_dir.glob("*.jpg")) + list(self.images_dir.glob("*.png"))
        
        if image_files:
            # 随机选择一张图片
            image_path = random.choice(image_files)
            img_clip = ImageClip(str(image_path))
            
            # 调整图片大小以匹配分辨率
            img_clip = img_clip.resize(resolution)
            img_clip = img_clip.set_duration(duration)
            
            return img_clip
        else:
            # 没有图片则使用默认颜色
            logger.warning("未找到背景图片，使用默认颜色")
            return ColorClip(
                size=resolution,
                color=(30, 30, 40),
                duration=duration
            )
    
    def _create_video_background(self, resolution: Tuple[int, int], duration: float) -> VideoClip:
        """创建视频背景"""
        
        # 查找可用的视频素材
        video_files = list(self.video_clips_dir.glob("*.mp4"))
        
        if video_files:
            # 随机选择一个视频素材
            video_path = random.choice(video_files)
            video_clip = VideoFileClip(str(video_path))
            
            # 调整视频长度和大小
            if video_clip.duration < duration:
                # 循环播放
                loops = int(duration / video_clip.duration) + 1
                clips = [video_clip] * loops
                video_clip = concatenate_videoclips(clips)
            
            # 裁剪到所需时长
            video_clip = video_clip.subclip(0, min(duration, video_clip.duration))
            
            # 调整分辨率
            video_clip = video_clip.resize(resolution)
            
            return video_clip
        else:
            # 没有视频素材则使用颜色背景
            logger.warning("未找到视频素材，使用默认颜色背景")
            return self._create_image_background(resolution, duration)
    
    def add_subtitles(
        self,
        video_path: str,
        text: str,
        output_path: str,
        font_size: int = 70,
        font_color: str = "white",
        bg_color: Optional[str] = "black",
        bg_opacity: float = 0.7,
        position: str = "bottom",
        margin: int = 50
    ) -> Dict[str, Any]:
        """
        为视频添加字幕
        
        Args:
            video_path: 输入视频路径
            text: 字幕文本
            output_path: 输出视频路径
            font_size: 字体大小
            font_color: 字体颜色
            bg_color: 背景颜色（None表示无背景）
            bg_opacity: 背景透明度（0-1）
            position: 字幕位置 ("top", "center", "bottom")
            margin: 边缘间距（像素）
            
        Returns:
            处理结果字典
        """
        try:
            # 加载视频
            video_clip = VideoFileClip(video_path)
            duration = video_clip.duration
            
            # 分割文本为句子（中文句号分割）
            sentences = [s.strip() for s in text.split("。") if s.strip()]
            if not sentences:
                sentences = [text]
            
            # 计算每句话的显示时间
            sentence_duration = duration / len(sentences) if len(sentences) > 0 else duration
            
            # 创建字幕剪辑列表
            subtitle_clips = []
            
            for i, sentence in enumerate(sentences):
                if not sentence:
                    continue
                
                # 创建文本剪辑
                txt_clip = TextClip(
                    sentence,
                    fontsize=font_size,
                    color=font_color,
                    font=self.default_font,
                    size=(video_clip.w - margin * 2, None),
                    method="caption"
                )
                
                # 添加背景（可选）
                if bg_color:
                    # 创建背景矩形
                    txt_width, txt_height = txt_clip.size
                    bg_clip = ColorClip(
                        size=(txt_width + 40, txt_height + 20),
                        color=self._hex_to_rgb(bg_color) if bg_color.startswith("#") else bg_color,
                        duration=sentence_duration
                    )
                    bg_clip = bg_clip.set_opacity(bg_opacity)
                    
                    # 组合文字和背景
                    txt_with_bg = CompositeVideoClip(
                        [bg_clip, txt_clip.set_position("center")],
                        size=(txt_width + 40, txt_height + 20)
                    )
                else:
                    txt_with_bg = txt_clip
                
                # 设置位置
                if position == "top":
                    y_pos = margin
                elif position == "center":
                    y_pos = (video_clip.h - txt_with_bg.h) // 2
                else:  # bottom
                    y_pos = video_clip.h - txt_with_bg.h - margin
                
                x_pos = (video_clip.w - txt_with_bg.w) // 2
                
                # 设置时间和位置
                txt_with_bg = txt_with_bg.set_position((x_pos, y_pos))
                txt_with_bg = txt_with_bg.set_start(i * sentence_duration)
                txt_with_bg = txt_with_bg.set_duration(sentence_duration)
                
                subtitle_clips.append(txt_with_bg)
            
            # 合并所有字幕
            if subtitle_clips:
                final_subtitles = CompositeVideoClip(subtitle_clips, size=video_clip.size)
                
                # 将字幕叠加到视频上
                final_clip = CompositeVideoClip([video_clip, final_subtitles])
            else:
                final_clip = video_clip
            
            # 导出视频
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            temp_output = self.temp_dir / f"subtitled_{output_path.name}"
            
            final_clip.write_videofile(
                str(temp_output),
                fps=24,
                codec="libx264",
                audio_codec="aac",
                temp_audiofile=str(self.temp_dir / "temp_audio.m4a"),
                remove_temp=True,
                verbose=False,
                logger=None
            )
            
            # 重命名
            temp_output.rename(output_path)
            
            return {
                "success": True,
                "output_path": str(output_path),
                "original_duration": duration,
                "subtitles_count": len(sentences),
                "font_size": font_size
            }
            
        except Exception as e:
            logger.error(f"添加字幕失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "video_path": video_path
            }
    
    def _hex_to_rgb(self, hex_color: str) -> Tuple[int, int, int]:
        """将十六进制颜色转换为RGB"""
        hex_color = hex_color.lstrip("#")
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def add_background_music(
        self,
        video_path: str,
        music_path: Optional[str] = None,
        output_path: str = None,
        volume: float = 0.3,
        fade_duration: float = 2.0
    ) -> Dict[str, Any]:
        """
        为视频添加背景音乐
        
        Args:
            video_path: 输入视频路径
            music_path: 背景音乐路径（None则从素材库选择）
            output_path: 输出视频路径
            volume: 背景音乐音量（0-1）
            fade_duration: 淡入淡出时长（秒）
            
        Returns:
            处理结果字典
        """
        try:
            # 加载视频
            video_clip = VideoFileClip(video_path)
            video_duration = video_clip.duration
            
            # 选择背景音乐
            if not music_path:
                music_path = self._select_background_music(video_duration)
            
            if not music_path or not Path(music_path).exists():
                return {
                    "success": False,
                    "error": "未找到合适的背景音乐",
                    "video_path": video_path
                }
            
            # 加载背景音乐
            bgm_clip = AudioFileClip(music_path)
            
            # 调整音乐长度
            if bgm_clip.duration < video_duration:
                # 循环音乐
                loops = int(video_duration / bgm_clip.duration) + 1
                clips = [bgm_clip] * loops
                bgm_clip = concatenate_audioclips(clips)
            
            # 裁剪到视频时长
            bgm_clip = bgm_clip.subclip(0, video_duration)
            
            # 调整音量
            bgm_clip = bgm_clip.volumex(volume)
            
            # 添加淡入淡出效果
            if fade_duration > 0:
                bgm_clip = bgm_clip.audio_fadein(fade_duration)
                bgm_clip = bgm_clip.audio_fadeout(fade_duration)
            
            # 合并音频（如果原视频有音频）
            if video_clip.audio:
                # 混合音频
                mixed_audio = CompositeAudioClip([video_clip.audio, bgm_clip])
                final_clip = video_clip.set_audio(mixed_audio)
            else:
                # 直接使用背景音乐
                final_clip = video_clip.set_audio(bgm_clip)
            
            # 导出视频
            if not output_path:
                output_path = str(Path(video_path).with_stem(f"{Path(video_path).stem}_with_bgm"))
            
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            temp_output = self.temp_dir / f"with_bgm_{output_path.name}"
            
            final_clip.write_videofile(
                str(temp_output),
                fps=24,
                codec="libx264",
                audio_codec="aac",
                temp_audiofile=str(self.temp_dir / "temp_audio.m4a"),
                remove_temp=True,
                verbose=False,
                logger=None
            )
            
            # 重命名
            temp_output.rename(output_path)
            
            return {
                "success": True,
                "output_path": str(output_path),
                "music_path": music_path,
                "original_duration": video_duration,
                "volume": volume
            }
            
        except Exception as e:
            logger.error(f"添加背景音乐失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "video_path": video_path
            }
    
    def _select_background_music(self, target_duration: float) -> Optional[str]:
        """从素材库选择合适的背景音乐"""
        
        # 查找可用的音乐文件
        music_files = list(self.music_dir.glob("*.mp3")) + list(self.music_dir.glob("*.wav"))
        
        if not music_files:
            logger.warning("素材库中没有背景音乐文件")
            return None
        
        # 根据视频时长选择合适的音乐
        suitable_music = []
        
        for music_file in music_files:
            try:
                audio_clip = AudioFileClip(str(music_file))
                music_duration = audio_clip.duration
                
                # 计算时长匹配度
                if music_duration >= target_duration * 0.8:  # 音乐时长至少为视频时长的80%
                    suitable_music.append((music_file, abs(music_duration - target_duration)))
                    
                audio_clip.close()
            except:
                continue
        
        if suitable_music:
            # 选择时长最接近的音乐
            suitable_music.sort(key=lambda x: x[1])
            return str(suitable_music[0][0])
        
        # 如果没有合适的音乐，返回最长的音乐
        logger.warning("没有完全匹配时长的音乐，使用最长的音乐")
        longest_music = max(music_files, key=lambda x: x.stat().st_size)
        return str(longest_music)
    
    def trim_video(
        self,
        video_path: str,
        output_path: str,
        start_time: float = 0,
        end_time: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        裁剪视频
        
        Args:
            video_path: 输入视频路径
            output_path: 输出视频路径
            start_time: 开始时间（秒）
            end_time: 结束时间（秒），None则裁剪到视频结尾
            
        Returns:
            处理结果字典
        """
        try:
            # 加载视频
            video_clip = VideoFileClip(video_path)
            
            # 检查时间范围
            if end_time is None:
                end_time = video_clip.duration
            
            if start_time < 0:
                start_time = 0
            
            if end_time > video_clip.duration:
                end_time = video_clip.duration
            
            if start_time >= end_time:
                return {
                    "success": False,
                    "error": f"开始时间({start_time})不能大于等于结束时间({end_time})"
                }
            
            # 裁剪视频
            trimmed_clip = video_clip.subclip(start_time, end_time)
            
            # 导出视频
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            temp_output = self.temp_dir / f"trimmed_{output_path.name}"
            
            trimmed_clip.write_videofile(
                str(temp_output),
                fps=24,
                codec="libx264",
                audio_codec="aac",
                temp_audiofile=str(self.temp_dir / "temp_audio.m4a"),
                remove_temp=True,
                verbose=False,
                logger=None
            )
            
            # 重命名
            temp_output.rename(output_path)
            
            return {
                "success": True,
                "output_path": str(output_path),
                "original_duration": video_clip.duration,
                "trimmed_duration": trimmed_clip.duration,
                "start_time": start_time,
                "end_time": end_time
            }
            
        except Exception as e:
            logger.error(f"裁剪视频失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "video_path": video_path
            }
    
    def resize_video(
        self,
        video_path: str,
        output_path: str,
        target_resolution: Tuple[int, int] = (1080, 1920),
        keep_aspect_ratio: bool = True
    ) -> Dict[str, Any]:
        """
        调整视频分辨率
        
        Args:
            video_path: 输入视频路径
            output_path: 输出视频路径
            target_resolution: 目标分辨率（宽, 高）
            keep_aspect_ratio: 是否保持宽高比
            
        Returns:
            处理结果字典
        """
        try:
            # 加载视频
            video_clip = VideoFileClip(video_path)
            
            # 调整分辨率
            if keep_aspect_ratio:
                # 保持宽高比，添加黑色边框
                resized_clip = video_clip.resize(height=target_resolution[1])
                
                # 计算边框大小
                width_diff = target_resolution[0] - resized_clip.w
                if width_diff > 0:
                    # 需要添加左右边框
                    left_border = ColorClip(
                        size=(width_diff // 2, target_resolution[1]),
                        color=(0, 0, 0),
                        duration=video_clip.duration
                    )
                    right_border = ColorClip(
                        size=(width_diff - width_diff // 2, target_resolution[1]),
                        color=(0, 0, 0),
                        duration=video_clip.duration
                    )
                    
                    # 合并边框和视频
                    final_clip = CompositeVideoClip([
                        left_border.set_position((0, 0)),
                        resized_clip.set_position((width_diff // 2, 0)),
                        right_border.set_position((width_diff // 2 + resized_clip.w, 0))
                    ], size=target_resolution)
                else:
                    # 视频宽度大于目标宽度，需要裁剪
                    crop_width = -width_diff
                    resized_clip = resized_clip.crop(x1=crop_width // 2, width=target_resolution[0])
                    final_clip = resized_clip
            else:
                # 直接调整大小（可能变形）
                final_clip = video_clip.resize(target_resolution)
            
            # 导出视频
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            temp_output = self.temp_dir / f"resized_{output_path.name}"
            
            final_clip.write_videofile(
                str(temp_output),
                fps=24,
                codec="libx264",
                audio_codec="aac",
                temp_audiofile=str(self.temp_dir / "temp_audio.m4a"),
                remove_temp=True,
                verbose=False,
                logger=None
            )
            
            # 重命名
            temp_output.rename(output_path)
            
            return {
                "success": True,
                "output_path": str(output_path),
                "original_resolution": f"{video_clip.w}x{video_clip.h}",
                "target_resolution": f"{target_resolution[0]}x{target_resolution[1]}",
                "kept_aspect_ratio": keep_aspect_ratio
            }
            
        except Exception as e:
            logger.error(f"调整视频分辨率失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "video_path": video_path
            }


# 快捷函数
def create_video_with_subtitles(
    audio_path: str,
    text: str,
    output_path: str,
    add_bgm: bool = True,
    **kwargs
) -> Dict[str, Any]:
    """
    快捷函数：创建带字幕的视频
    
    Args:
        audio_path: 音频路径
        text: 字幕文本
        output_path: 输出视频路径
        add_bgm: 是否添加背景音乐
        **kwargs: 其他参数
        
    Returns:
        处理结果字典
    """
    try:
        editor = MoviePyEditor()
        
        # 步骤1：创建基础视频
        video_result = editor.create_video_with_audio(
            audio_path=audio_path,
            output_path=output_path,
            **kwargs.get("video_options", {})
        )
        
        if not video_result["success"]:
            return video_result
        
        temp_video = video_result["output_path"]
        
        # 步骤2：添加字幕
        subtitles_result = editor.add_subtitles(
            video_path=temp_video,
            text=text,
            output_path=output_path,
            **kwargs.get("subtitle_options", {})
        )
        
        if not subtitles_result["success"]:
            return subtitles_result
        
        final_video = subtitles_result["output_path"]
        
        # 步骤3：添加背景音乐（可选）
        if add_bgm:
            bgm_result = editor.add_background_music(
                video_path=final_video,
                output_path=output_path,
                **kwargs.get("bgm_options", {})
            )
            
            if not bgm_result["success"]:
                logger.warning(f"背景音乐添加失败: {bgm_result.get('error')}")
                # 继续使用有字幕但没有背景音乐的版本
            else:
                final_video = bgm_result["output_path"]
        
        return {
            "success": True,
            "output_path": final_video,
            "steps": {
                "video_creation": video_result,
                "subtitles": subtitles_result,
                "bgm": bgm_result if add_bgm else "skipped"
            }
        }
        
    except Exception as e:
        logger.error(f"创建带字幕视频失败: {e}")
        return {
            "success": False,
            "error": str(e)
        }