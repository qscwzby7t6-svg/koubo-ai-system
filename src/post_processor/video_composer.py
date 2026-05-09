"""视频后期处理 - 字幕叠加 + BGM + 封面"""
import os
import subprocess
from pathlib import Path
from loguru import logger
from ..common.config import get_video_config

class VideoComposer:
    def __init__(self):
        self.config = get_video_config()
        logger.info("视频合成器初始化完成")
    
    def add_subtitles(self, video_path: str, text: str, 
                      output_path: str, font_size: int = 36) -> bool:
        """
        使用FFmpeg添加字幕（SRT方式）
        
        Args:
            video_path: 输入视频路径
            text: 字幕文本
            output_path: 输出视频路径
            font_size: 字体大小
            
        Returns:
            是否成功
        """
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        # 生成SRT字幕文件
        srt_path = self._generate_srt(text, video_path)
        
        if not srt_path:
            return False
        
        try:
            cmd = [
                "ffmpeg", "-i", video_path,
                "-vf", f"subtitles={srt_path}:force_style='FontSize={font_size},PrimaryColour=&HFFFFFF&,OutlineColour=&H000000&,Outline=2'",
                "-c:a", "copy",
                "-y", output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                logger.success(f"字幕添加成功: {output_path}")
                return True
            else:
                logger.error(f"FFmpeg字幕添加失败: {result.stderr[:200]}")
                return False
                
        except Exception as e:
            logger.error(f"字幕添加失败: {e}")
            return False
    
    def add_bgm(self, video_path: str, bgm_path: str, 
                output_path: str, volume: float = 0.3) -> bool:
        """添加背景音乐"""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        try:
            cmd = [
                "ffmpeg", "-i", video_path, "-i", bgm_path,
                "-filter_complex", f"[1:a]volume={volume}[bgm];[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=3[aout]",
                "-map", "0:v", "-map", "[aout]",
                "-c:v", "copy", "-c:a", "aac",
                "-shortest",
                "-y", output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                logger.success(f"BGM添加成功: {output_path}")
                return True
            else:
                logger.error(f"FFmpeg BGM添加失败: {result.stderr[:200]}")
                return False
                
        except Exception as e:
            logger.error(f"BGM添加失败: {e}")
            return False
    
    def combine_avatar_audio(self, avatar_video_path: str, audio_path: str,
                             output_path: str) -> bool:
        """将数字人视频与合成音频合并"""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        try:
            cmd = [
                "ffmpeg", "-i", avatar_video_path, "-i", audio_path,
                "-c:v", "libx264", "-c:a", "aac",
                "-map", "0:v", "-map", "1:a",
                "-shortest",
                "-y", output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                logger.success(f"音视频合并成功: {output_path}")
                return True
            else:
                logger.error(f"音视频合并失败: {result.stderr[:200]}")
                return False
                
        except Exception as e:
            logger.error(f"音视频合并失败: {e}")
            return False
    
    def _generate_srt(self, text: str, video_path: str) -> str:
        """
        根据文本和视频时长生成SRT字幕文件
        
        简单策略：按标点分句，均匀分配时间
        """
        import re
        
        # 获取视频时长
        duration = self._get_video_duration(video_path)
        if duration <= 0:
            return None
        
        # 分句
        sentences = re.split(r'[。！？；\n]', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return None
        
        # 计算每句时长
        time_per_sentence = duration / len(sentences)
        
        # 生成SRT
        srt_path = "/tmp/koubo_ai_subtitles.srt"
        with open(srt_path, "w", encoding="utf-8") as f:
            for i, sentence in enumerate(sentences):
                start_time = i * time_per_sentence
                end_time = (i + 1) * time_per_sentence
                
                f.write(f"{i+1}\n")
                f.write(f"{self._format_srt_time(start_time)} --> {self._format_srt_time(end_time)}\n")
                f.write(f"{sentence}\n\n")
        
        logger.info(f"SRT字幕生成完成: {len(sentences)}句, 总时长{duration:.1f}秒")
        return srt_path
    
    def _get_video_duration(self, video_path: str) -> float:
        """获取视频时长（秒）"""
        try:
            cmd = [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                video_path
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            return float(result.stdout.strip())
        except:
            return 0.0
    
    def _format_srt_time(self, seconds: float) -> str:
        """格式化SRT时间"""
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds % 1) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
