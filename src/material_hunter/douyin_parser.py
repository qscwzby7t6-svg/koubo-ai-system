"""抖音链接解析器 - 增强版抖音视频下载和元数据提取"""

import re
import json
import time
import random
import hashlib
from typing import Optional, Dict, Any
from urllib.parse import urlparse, parse_qs, unquote
import subprocess
from pathlib import Path

import requests
from loguru import logger


class DouyinParser:
    """抖音解析器 - 支持分享链接、页面链接等多种格式"""
    
    def __init__(self, use_proxy: bool = False):
        """
        初始化抖音解析器
        
        Args:
            use_proxy: 是否使用代理（某些地区需要）
        """
        self.use_proxy = use_proxy
        self.session = requests.Session()
        
        # 设置请求头
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        }
        
        # 抖音API端点
        self.api_endpoints = {
            "video_info": "https://www.iesdouyin.com/web/api/v2/aweme/iteminfo/",
            "share_redirect": "https://v.douyin.com/",  # 分享链接重定向
        }
        
        logger.info("抖音解析器初始化完成")
    
    def parse_url(self, url: str) -> Dict[str, Any]:
        """
        解析抖音链接，提取视频ID和元数据
        
        Args:
            url: 抖音链接（支持多种格式）
            
        Returns:
            {
                "success": bool,
                "video_id": str,          # 视频ID
                "original_url": str,      # 原始URL
                "parsed_url": str,        # 解析后的URL
                "metadata": dict,         # 视频元数据
                "error": str              # 错误信息
            }
        """
        try:
            # 1. 规范化URL
            normalized_url = self._normalize_url(url)
            if not normalized_url:
                return {
                    "success": False,
                    "error": "无法识别的抖音链接格式",
                    "original_url": url
                }
            
            # 2. 提取视频ID
            video_id = self._extract_video_id(normalized_url)
            if not video_id:
                return {
                    "success": False,
                    "error": "无法从链接中提取视频ID",
                    "original_url": url,
                    "parsed_url": normalized_url
                }
            
            # 3. 获取视频元数据
            metadata = self._get_video_metadata(video_id)
            if not metadata.get("success"):
                return {
                    "success": False,
                    "error": metadata.get("error", "获取视频信息失败"),
                    "video_id": video_id,
                    "original_url": url,
                    "parsed_url": normalized_url
                }
            
            return {
                "success": True,
                "video_id": video_id,
                "original_url": url,
                "parsed_url": normalized_url,
                "metadata": metadata.get("data", {}),
                "platform": "douyin"
            }
            
        except Exception as e:
            logger.error(f"抖音链接解析失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "original_url": url
            }
    
    def _normalize_url(self, url: str) -> Optional[str]:
        """规范化抖音链接，处理分享链接等特殊格式"""
        
        # 移除多余空格
        url = url.strip()
        
        # 处理抖音分享链接 (v.douyin.com)
        if "v.douyin.com" in url:
            try:
                # 访问分享链接获取重定向
                response = self.session.head(
                    url,
                    headers=self.headers,
                    allow_redirects=True,
                    timeout=10
                )
                
                if response.url:
                    normalized_url = str(response.url)
                    logger.debug(f"分享链接重定向: {url} -> {normalized_url}")
                    return normalized_url
                    
            except Exception as e:
                logger.warning(f"分享链接重定向失败: {e}")
        
        # 处理抖音短链接 (iesdouyin.com/share/video)
        if "iesdouyin.com" in url and "/share/video/" in url:
            # 直接返回原始链接（已包含视频ID）
            return url
        
        # 处理移动端链接 (m.douyin.com)
        if "m.douyin.com" in url:
            # 转换为桌面版链接
            url = url.replace("m.douyin.com", "www.douyin.com")
        
        # 检查是否为有效的抖音链接
        if any(domain in url for domain in ["douyin.com", "iesdouyin.com"]):
            return url
        
        # 抖音APP分享的纯文本链接（不带https://）
        if "抖音" in url and ("复制" in url or "口令" in url):
            # 尝试提取链接
            url_patterns = [
                r"(https?://[^\s]+)",  # HTTP链接
                r"(www\.[^\s]+)",      # 不带协议的域名
                r"(v\.douyin\.com/[^\s]+)",  # 短链接
                r"(iesdouyin\.com/[^\s]+)"   # 短链接
            ]
            
            for pattern in url_patterns:
                match = re.search(pattern, url)
                if match:
                    found_url = match.group(1)
                    if not found_url.startswith(("http://", "https://")):
                        found_url = "https://" + found_url
                    return self._normalize_url(found_url)
        
        return None
    
    def _extract_video_id(self, url: str) -> Optional[str]:
        """从抖音链接中提取视频ID"""
        
        patterns = [
            # 格式1: https://www.douyin.com/video/7311234567890123456
            r"/video/(\d+)",
            
            # 格式2: https://www.iesdouyin.com/share/video/7311234567890123456
            r"/share/video/(\d+)",
            
            # 格式3: https://v.douyin.com/AbCdEfG/ (重定向后)
            r"/video/(\d+)(?:\?|/|$)",
            
            # 格式4: 查询参数中的video_id
            r"[?&]video_id=(\d+)",
            
            # 格式5: 抖音APP分享的特殊格式
            r"/(\d+)/?$",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                video_id = match.group(1)
                # 验证视频ID格式（通常是19位数字）
                if video_id.isdigit() and len(video_id) >= 15:
                    logger.debug(f"提取到视频ID: {video_id} (模式: {pattern})")
                    return video_id
        
        # 尝试从URL路径中提取
        path_parts = urlparse(url).path.split("/")
        for part in path_parts:
            if part.isdigit() and len(part) >= 15:
                logger.debug(f"从路径提取到视频ID: {part}")
                return part
        
        return None
    
    def _get_video_metadata(self, video_id: str) -> Dict[str, Any]:
        """通过抖音API获取视频元数据"""
        
        try:
            # 构建API URL
            api_url = f"{self.api_endpoints['video_info']}?item_ids={video_id}"
            
            # 添加随机延迟，避免请求过快
            time.sleep(random.uniform(0.5, 1.5))
            
            # 发送请求
            response = self.session.get(
                api_url,
                headers=self.headers,
                timeout=15
            )
            
            if response.status_code != 200:
                return {
                    "success": False,
                    "error": f"API请求失败: {response.status_code}"
                }
            
            data = response.json()
            
            # 检查响应结构
            if not data.get("status_code") == 0:
                return {
                    "success": False,
                    "error": f"API返回错误: {data.get('status_msg', '未知错误')}"
                }
            
            items = data.get("item_list", [])
            if not items:
                return {
                    "success": False,
                    "error": "视频不存在或已被删除"
                }
            
            video_info = items[0]
            
            # 提取关键信息
            metadata = {
                "video_id": video_id,
                "title": video_info.get("desc", ""),
                "author": {
                    "nickname": video_info.get("author", {}).get("nickname", ""),
                    "uid": video_info.get("author", {}).get("uid", ""),
                    "unique_id": video_info.get("author", {}).get("unique_id", "")
                },
                "statistics": {
                    "likes": video_info.get("statistics", {}).get("digg_count", 0),
                    "comments": video_info.get("statistics", {}).get("comment_count", 0),
                    "shares": video_info.get("statistics", {}).get("share_count", 0),
                    "views": video_info.get("statistics", {}).get("play_count", 0),
                    "collects": video_info.get("statistics", {}).get("collect_count", 0)
                },
                "video_details": {
                    "duration": video_info.get("duration", 0) // 1000,  # 毫秒转秒
                    "resolution": f"{video_info.get('video', {}).get('width', 0)}x{video_info.get('video', {}).get('height', 0)}",
                    "cover_url": video_info.get("video", {}).get("cover", {}).get("url_list", [""])[0],
                    "play_urls": video_info.get("video", {}).get("play_addr", {}).get("url_list", [])
                },
                "music": {
                    "title": video_info.get("music", {}).get("title", ""),
                    "author": video_info.get("music", {}).get("author", ""),
                    "play_url": video_info.get("music", {}).get("play_url", {}).get("url_list", [""])[0]
                },
                "hashtags": [
                    tag.get("hashtag_name", "")
                    for tag in video_info.get("text_extra", [])
                    if tag.get("hashtag_name")
                ],
                "create_time": video_info.get("create_time", 0),
                "aweme_type": video_info.get("aweme_type", 0),  # 视频类型（0:普通视频，其他为特殊类型）
            }
            
            logger.success(f"获取到视频元数据: {metadata['title'][:50]}...")
            
            return {
                "success": True,
                "data": metadata
            }
            
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": "API请求超时"
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": f"网络请求错误: {e}"
            }
        except (json.JSONDecodeError, KeyError) as e:
            return {
                "success": False,
                "error": f"API响应解析失败: {e}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"获取元数据失败: {e}"
            }
    
    def download_video(self, video_id: str, output_path: Optional[str] = None) -> Dict[str, Any]:
        """
        下载抖音视频
        
        Args:
            video_id: 视频ID
            output_path: 输出路径（可选）
            
        Returns:
            {
                "success": bool,
                "video_path": str,
                "metadata": dict,
                "error": str
            }
        """
        try:
            # 1. 获取视频元数据（包含播放链接）
            metadata_result = self._get_video_metadata(video_id)
            if not metadata_result.get("success"):
                return {
                    "success": False,
                    "error": f"获取视频信息失败: {metadata_result.get('error')}"
                }
            
            metadata = metadata_result["data"]
            play_urls = metadata["video_details"]["play_urls"]
            
            if not play_urls:
                return {
                    "success": False,
                    "error": "未找到视频播放链接"
                }
            
            # 2. 选择播放链接（通常第一个是可用的）
            play_url = play_urls[0]
            logger.info(f"获取到视频播放链接: {play_url[:80]}...")
            
            # 3. 生成输出路径
            if not output_path:
                # 使用视频标题作为文件名
                safe_title = re.sub(r'[^\w\u4e00-\u9fff\-\.]', '_', metadata["title"])[:100]
                if not safe_title.strip():
                    safe_title = f"douyin_{video_id}"
                
                output_path = f"/tmp/douyin_{video_id}_{safe_title}.mp4"
            
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 4. 下载视频
            logger.info(f"开始下载视频到: {output_path}")
            
            # 使用requests下载（支持重试）
            success = self._download_with_requests(play_url, str(output_path))
            
            if success and output_path.exists() and output_path.stat().st_size > 1024:
                return {
                    "success": True,
                    "video_path": str(output_path),
                    "metadata": metadata,
                    "file_size": output_path.stat().st_size,
                    "duration": metadata["video_details"]["duration"]
                }
            else:
                # 尝试使用yt-dlp作为备用方案
                logger.warning("直接下载失败，尝试使用yt-dlp...")
                return self._download_with_ytdlp(video_id, str(output_path), metadata)
            
        except Exception as e:
            logger.error(f"视频下载失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "video_id": video_id
            }
    
    def _download_with_requests(self, url: str, output_path: str, max_retries: int = 3) -> bool:
        """使用requests库下载视频"""
        
        for attempt in range(max_retries):
            try:
                response = self.session.get(
                    url,
                    headers=self.headers,
                    stream=True,
                    timeout=30
                )
                response.raise_for_status()
                
                with open(output_path, "wb") as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                
                logger.debug(f"视频下载完成: {output_path}")
                return True
                
            except Exception as e:
                logger.warning(f"下载失败 (尝试 {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(random.uniform(1, 3))
                else:
                    return False
    
    def _download_with_ytdlp(self, video_id: str, output_path: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """使用yt-dlp下载视频（备用方案）"""
        
        try:
            # 检查yt-dlp是否可用
            result = subprocess.run(["which", "yt-dlp"], capture_output=True, text=True)
            if result.returncode != 0:
                logger.warning("yt-dlp未安装，尝试安装...")
                subprocess.run(["pip", "install", "yt-dlp", "--quiet"], check=False)
            
            # 构建视频URL
            video_url = f"https://www.douyin.com/video/{video_id}"
            
            # 下载命令
            cmd = [
                "yt-dlp",
                "-f", "best[ext=mp4]",  # 最佳mp4格式
                "--no-playlist",
                "-o", output_path,
                video_url
            ]
            
            logger.debug(f"执行yt-dlp命令: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0 and Path(output_path).exists():
                return {
                    "success": True,
                    "video_path": output_path,
                    "metadata": metadata,
                    "method": "yt-dlp"
                }
            else:
                return {
                    "success": False,
                    "error": f"yt-dlp下载失败: {result.stderr[:200]}"
                }
                
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "视频下载超时"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"yt-dlp下载异常: {e}"
            }


# 快捷函数
def parse_douyin_url(url: str) -> Dict[str, Any]:
    """解析抖音链接（快捷函数）"""
    parser = DouyinParser()
    return parser.parse_url(url)


def download_douyin_video(url: str, output_path: Optional[str] = None) -> Dict[str, Any]:
    """下载抖音视频（快捷函数）"""
    parser = DouyinParser()
    
    # 先解析链接
    parse_result = parser.parse_url(url)
    if not parse_result["success"]:
        return parse_result
    
    # 下载视频
    return parser.download_video(parse_result["video_id"], output_path)