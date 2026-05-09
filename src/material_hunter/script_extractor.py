"""脚本提取器 - 从视频链接提取口播文案

功能：
1. 下载视频（支持抖音、B站、YouTube等）
2. 提取音频并转文字（使用Whisper或类似服务）
3. 使用LLM整理成通顺口播文案
"""

import os
import re
import tempfile
import subprocess
from pathlib import Path
from typing import Optional, Dict, Any
from urllib.parse import urlparse

import requests
from loguru import logger
from ..common.llm_client_simple import get_simple_llm_client


class ScriptExtractor:
    """素材捕手 - 自动从视频提取口播文案"""
    
    def __init__(self, 
                 download_tool: str = "yt-dlp",
                 whisper_service: str = "openai",
                 cache_dir: Optional[str] = None):
        """
        初始化脚本提取器
        
        Args:
            download_tool: 视频下载工具，支持 "yt-dlp", "pytube" 或 "direct"
            whisper_service: 语音识别服务，支持 "openai", "local", "azure"
            cache_dir: 缓存目录
        """
        self.download_tool = download_tool
        self.whisper_service = whisper_service
        self.cache_dir = cache_dir or Path(tempfile.gettempdir()) / "koubo_ai_cache"
        Path(self.cache_dir).mkdir(parents=True, exist_ok=True)
        
        self.llm = get_simple_llm_client()
        logger.info(f"脚本提取器初始化完成: download_tool={download_tool}, whisper_service={whisper_service}")
    
    def extract_from_url(self, video_url: str) -> Dict[str, Any]:
        """
        从视频URL提取文案
        
        Args:
            video_url: 视频链接
            
        Returns:
            {
                "success": bool,
                "original_text": str,      # 原始识别文本
                "cleaned_text": str,       # 清理后的文案
                "video_path": str,         # 下载的视频路径
                "audio_path": str,         # 提取的音频路径
                "duration": float,         # 视频时长（秒）
                "platform": str,           # 平台名称
                "error": str               # 错误信息（如有）
            }
        """
        try:
            # 1. 解析平台
            platform = self._detect_platform(video_url)
            logger.info(f"开始提取视频文案: {platform} - {video_url[:50]}...")
            
            # 2. 下载视频
            video_path = self._download_video(video_url, platform)
            if not video_path or not Path(video_path).exists():
                return {
                    "success": False,
                    "error": "视频下载失败",
                    "platform": platform
                }
            
            # 3. 提取音频
            audio_path = self._extract_audio(video_path)
            if not audio_path or not Path(audio_path).exists():
                return {
                    "success": False,
                    "error": "音频提取失败",
                    "video_path": video_path,
                    "platform": platform
                }
            
            # 4. 语音识别
            transcription_result = self._transcribe_audio(audio_path)
            if not transcription_result.get("success"):
                return {
                    "success": False,
                    "error": transcription_result.get("error", "语音识别失败"),
                    "video_path": video_path,
                    "audio_path": audio_path,
                    "platform": platform
                }
            
            original_text = transcription_result.get("text", "")
            duration = transcription_result.get("duration", 0)
            
            # 5. 文案清理和整理
            cleaned_text = self._clean_and_format_text(original_text)
            
            # 6. 使用LLM优化文案结构
            optimized_text = self._optimize_with_llm(cleaned_text)
            
            return {
                "success": True,
                "original_text": original_text,
                "cleaned_text": cleaned_text,
                "optimized_text": optimized_text,
                "video_path": video_path,
                "audio_path": audio_path,
                "duration": duration,
                "platform": platform,
                "metadata": {
                    "url": video_url,
                    "tool": self.download_tool,
                    "service": self.whisper_service
                }
            }
            
        except Exception as e:
            logger.error(f"文案提取失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "platform": self._detect_platform(video_url) if 'video_url' in locals() else "unknown"
            }
    
    def _detect_platform(self, url: str) -> str:
        """检测视频平台"""
        url_lower = url.lower()
        
        platform_patterns = {
            "douyin": [r"douyin\.com", r"iesdouyin\.com", r"抖音"],
            "bilibili": [r"bilibili\.com", r"b23\.tv", r"哔哩哔哩"],
            "youtube": [r"youtube\.com", r"youtu\.be", r"youtube-nocookie\.com"],
            "kuaishou": [r"kuaishou\.com", r"快手"],
            "weibo": [r"weibo\.com", r"微博"],
            "xigua": [r"ixigua\.com", r"西瓜视频"],
            "tiktok": [r"tiktok\.com", r"musical\.ly"]
        }
        
        for platform, patterns in platform_patterns.items():
            for pattern in patterns:
                if re.search(pattern, url_lower):
                    return platform
        
        # 尝试从域名判断
        domain = urlparse(url).netloc.lower()
        if "douyin" in domain:
            return "douyin"
        elif "bilibili" in domain or "b23" in domain:
            return "bilibili"
        elif "youtube" in domain or "youtu" in domain:
            return "youtube"
        elif "kuaishou" in domain:
            return "kuaishou"
        
        return "unknown"
    
    def _download_video(self, url: str, platform: str) -> Optional[str]:
        """下载视频文件"""
        try:
            # 生成缓存文件名
            import hashlib
            url_hash = hashlib.md5(url.encode()).hexdigest()[:12]
            filename = f"{platform}_{url_hash}.mp4"
            output_path = Path(self.cache_dir) / filename
            
            # 如果已缓存，直接返回
            if output_path.exists():
                logger.info(f"使用缓存视频: {output_path}")
                return str(output_path)
            
            logger.info(f"开始下载视频: {platform} - {url[:50]}...")
            
            # 根据平台和工具选择下载方法
            if self.download_tool == "yt-dlp":
                return self._download_with_ytdlp(url, output_path)
            elif self.download_tool == "pytube":
                return self._download_with_pytube(url, output_path)
            elif self.download_tool == "direct":
                return self._download_direct(url, output_path)
            else:
                # 默认尝试直接下载
                return self._download_direct(url, output_path)
                
        except Exception as e:
            logger.error(f"视频下载失败: {e}")
            return None
    
    def _download_with_ytdlp(self, url: str, output_path: Path) -> Optional[str]:
        """使用yt-dlp下载视频"""
        try:
            # 检查yt-dlp是否可用
            result = subprocess.run(["which", "yt-dlp"], capture_output=True, text=True)
            if result.returncode != 0:
                logger.warning("yt-dlp未安装，尝试安装...")
                subprocess.run(["pip", "install", "yt-dlp", "--quiet"], check=False)
            
            # 下载视频
            cmd = [
                "yt-dlp",
                "-f", "best[ext=mp4]",  # 最佳mp4格式
                "--no-playlist",        # 不下载播放列表
                "-o", str(output_path),
                url
            ]
            
            logger.debug(f"执行命令: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0 and output_path.exists():
                logger.success(f"视频下载成功: {output_path}")
                return str(output_path)
            else:
                logger.error(f"yt-dlp下载失败: {result.stderr[:200]}")
                return None
                
        except subprocess.TimeoutExpired:
            logger.error("视频下载超时")
            return None
        except Exception as e:
            logger.error(f"yt-dlp下载异常: {e}")
            return None
    
    def _download_with_pytube(self, url: str, output_path: Path) -> Optional[str]:
        """使用pytube下载视频（仅限YouTube）"""
        try:
            from pytube import YouTube
            
            yt = YouTube(url)
            stream = yt.streams.filter(progressive=True, file_extension='mp4').order_by('resolution').desc().first()
            
            if stream:
                stream.download(output_path=str(output_path.parent), filename=output_path.name)
                logger.success(f"视频下载成功: {output_path}")
                return str(output_path)
            else:
                logger.error("未找到合适的视频流")
                return None
                
        except ImportError:
            logger.warning("pytube未安装，尝试安装...")
            subprocess.run(["pip", "install", "pytube", "--quiet"], check=False)
            return self._download_with_pytube(url, output_path)
        except Exception as e:
            logger.error(f"pytube下载失败: {e}")
            return None
    
    def _download_direct(self, url: str, output_path: Path) -> Optional[str]:
        """直接下载（适用于简单视频链接）"""
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            
            response = requests.get(url, headers=headers, stream=True, timeout=60)
            response.raise_for_status()
            
            with open(output_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            logger.success(f"直接下载成功: {output_path}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"直接下载失败: {e}")
            return None
    
    def _extract_audio(self, video_path: str) -> Optional[str]:
        """从视频中提取音频"""
        try:
            audio_path = Path(video_path).with_suffix(".mp3")
            
            # 使用ffmpeg提取音频
            cmd = [
                "ffmpeg",
                "-i", video_path,
                "-q:a", "0",           # 最高质量
                "-map", "a",
                "-y",                  # 覆盖输出
                str(audio_path)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0 and audio_path.exists():
                logger.debug(f"音频提取成功: {audio_path}")
                return str(audio_path)
            else:
                logger.error(f"音频提取失败: {result.stderr[:200]}")
                return None
                
        except FileNotFoundError:
            logger.error("ffmpeg未安装")
            return None
        except Exception as e:
            logger.error(f"音频提取异常: {e}")
            return None
    
    def _transcribe_audio(self, audio_path: str) -> Dict[str, Any]:
        """语音识别转文字"""
        try:
            # 检查音频文件
            if not Path(audio_path).exists():
                return {"success": False, "error": "音频文件不存在"}
            
            # 获取音频时长
            duration = self._get_audio_duration(audio_path)
            
            # 根据配置选择语音识别服务
            if self.whisper_service == "openai":
                return self._transcribe_with_openai(audio_path, duration)
            elif self.whisper_service == "local":
                return self._transcribe_with_local_whisper(audio_path, duration)
            else:
                # 默认使用OpenAI Whisper API
                return self._transcribe_with_openai(audio_path, duration)
                
        except Exception as e:
            logger.error(f"语音识别失败: {e}")
            return {"success": False, "error": str(e)}
    
    def _get_audio_duration(self, audio_path: str) -> float:
        """获取音频时长"""
        try:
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
            else:
                return 0.0
        except:
            return 0.0
    
    def _transcribe_with_openai(self, audio_path: str, duration: float) -> Dict[str, Any]:
        """使用OpenAI Whisper API转文字"""
        try:
            import openai
            from dotenv import load_dotenv
            
            load_dotenv()
            api_key = os.getenv("OPENAI_API_KEY")
            
            if not api_key:
                logger.warning("OPENAI_API_KEY未设置，使用简单文本替代")
                return {
                    "success": True,
                    "text": "[语音识别需要OPENAI_API_KEY]",
                    "duration": duration
                }
            
            client = openai.OpenAI(api_key=api_key)
            
            with open(audio_path, "rb") as audio_file:
                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language="zh",  # 指定中文
                    response_format="text"
                )
            
            text = str(transcript)
            logger.success(f"语音识别完成: {len(text)}字符")
            
            return {
                "success": True,
                "text": text,
                "duration": duration,
                "model": "whisper-1"
            }
            
        except ImportError:
            logger.warning("openai库未安装")
            return {
                "success": True,
                "text": "[需要安装openai库进行语音识别]",
                "duration": duration
            }
        except Exception as e:
            logger.error(f"OpenAI Whisper API错误: {e}")
            return {"success": False, "error": str(e)}
    
    def _transcribe_with_local_whisper(self, audio_path: str, duration: float) -> Dict[str, Any]:
        """使用本地Whisper模型转文字"""
        try:
            import whisper
            
            # 加载模型（首次运行会下载模型）
            model = whisper.load_model("base")
            
            # 转文字
            result = model.transcribe(audio_path, language="zh")
            text = result["text"]
            
            logger.success(f"本地Whisper识别完成: {len(text)}字符")
            
            return {
                "success": True,
                "text": text,
                "duration": duration,
                "model": "whisper-base"
            }
            
        except ImportError:
            logger.warning("whisper库未安装，尝试安装...")
            try:
                subprocess.run(["pip", "install", "openai-whisper", "--quiet"], check=False)
                return self._transcribe_with_local_whisper(audio_path, duration)
            except:
                return {"success": False, "error": "whisper库安装失败"}
        except Exception as e:
            logger.error(f"本地Whisper识别失败: {e}")
            return {"success": False, "error": str(e)}
    
    def _clean_and_format_text(self, text: str) -> str:
        """清理和格式化识别文本"""
        if not text or text.strip() == "":
            return ""
        
        # 移除多余空格和换行
        text = re.sub(r'\s+', ' ', text)
        
        # 移除常见语音识别标记
        patterns_to_remove = [
            r'\[.*?\]',          # [音乐]、[笑声]等
            r'\(.*?\)',          # (背景音)
            r'【.*?】',          # 【环境音】
            r'♪.*?♪',            # 音乐符号
            r'转写.*?:',         # 转写提示
            r'字幕.*?:',
        ]
        
        for pattern in patterns_to_remove:
            text = re.sub(pattern, '', text)
        
        # 分割句子（简单中文句号分割）
        sentences = re.split(r'[。！？；]', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # 重新组合成段落（每3-5句为一段）
        cleaned_text = ""
        for i, sentence in enumerate(sentences):
            cleaned_text += sentence
            if i < len(sentences) - 1:
                # 每3句换行
                if (i + 1) % 3 == 0:
                    cleaned_text += "。\n\n"
                else:
                    cleaned_text += "。"
        
        return cleaned_text.strip()
    
    def _optimize_with_llm(self, text: str) -> str:
        """使用LLM优化文案结构"""
        if not text or len(text) < 10:
            return text
        
        try:
            prompt = f"""你是一位专业的口播文案编辑。请对以下语音识别文本进行优化，使其成为通顺、流畅的口播文案。

要求：
1. 保持原文的核心信息和观点
2. 修正语法错误和不通顺的句子
3. 优化语言节奏，使其适合口播
4. 可以适当调整句子顺序，增强逻辑性
5. 不要添加原文中没有的内容

语音识别原文：
{text}

优化后的口播文案："""
            
            optimized_text = self.llm.chat_simple(prompt)
            
            # 确保返回的文本不为空
            if optimized_text and len(optimized_text.strip()) > 10:
                return optimized_text.strip()
            else:
                logger.warning("LLM优化返回空文本，使用原始文本")
                return text
                
        except Exception as e:
            logger.warning(f"LLM优化失败，使用原始文本: {e}")
            return text


def extract_script_from_url(video_url: str, **kwargs) -> Dict[str, Any]:
    """
    快捷函数：从视频URL提取文案
    """
    extractor = ScriptExtractor(**kwargs)
    return extractor.extract_from_url(video_url)