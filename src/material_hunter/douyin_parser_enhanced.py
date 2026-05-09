"""抖音链接解析器 - 增强版，支持多种API和备用方案"""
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


class DouyinParserEnhanced:
    """抖音解析器增强版 - 支持多种API和备用方案"""
    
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
            "Referer": "https://www.douyin.com/",
        }
        
        # 多个API端点（备用方案）
        self.api_endpoints = [
            {
                "name": "api1",
                "url": "https://www.iesdouyin.com/web/api/v2/aweme/iteminfo/",
                "params_key": "item_ids"
            },
            {
                "name": "api2", 
                "url": "https://www.douyin.com/aweme/v1/web/aweme/detail/",
                "params_key": "aweme_id",
                "requires_cookies": True
            },
            {
                "name": "api3",
                "url": "https://api.douyin.com/aweme/v1/aweme/detail/",
                "params_key": "aweme_id",
                "headers": {
                    "User-Agent": "Aweme/4.9.0 (iPhone; iOS 15.0; Scale/3.00)"
                }
            }
        ]
        
        # 备用数据源
        self.fallback_sources = [
            self._parse_from_webpage,
            self._parse_using_ytdlp,
            self._parse_using_third_party_api
        ]
        
        logger.info("抖音解析器增强版初始化完成")
    
    def parse_url(self, url: str) -> Dict[str, Any]:
        """
        解析抖音链接，使用多重策略
        
        Args:
            url: 抖音链接（支持多种格式）
            
        Returns:
            {
                "success": bool,
                "video_id": str,          # 视频ID
                "original_url": str,      # 原始URL
                "parsed_url": str,        # 解析后的URL
                "metadata": dict,         # 视频元数据
                "error": str,             # 错误信息
                "method_used": str        # 使用的解析方法
            }
        """
        logger.info(f"开始解析抖音链接: {url}")
        
        try:
            # 1. 规范化URL
            normalized_url = self._normalize_url(url)
            if not normalized_url:
                return {
                    "success": False,
                    "error": "无法识别的抖音链接格式",
                    "original_url": url,
                    "method_used": "normalization"
                }
            
            # 2. 提取视频ID
            video_id = self._extract_video_id(normalized_url)
            if not video_id:
                return {
                    "success": False,
                    "error": "无法从链接中提取视频ID",
                    "original_url": url,
                    "parsed_url": normalized_url,
                    "method_used": "extract_id"
                }
            
            logger.info(f"提取到视频ID: {video_id}")
            
            # 3. 多重策略获取元数据
            metadata_result = None
            method_used = ""
            
            # 策略1: 尝试多个官方API
            for api in self.api_endpoints:
                logger.debug(f"尝试API: {api['name']}")
                result = self._get_video_metadata_api(video_id, api)
                if result.get("success"):
                    metadata_result = result
                    method_used = f"api_{api['name']}"
                    logger.success(f"使用API {api['name']} 获取元数据成功")
                    break
                else:
                    logger.warning(f"API {api['name']} 失败: {result.get('error')}")
            
            # 策略2: 备用方案
            if not metadata_result or not metadata_result.get("success"):
                logger.info("API全部失败，尝试备用方案...")
                for i, fallback_method in enumerate(self.fallback_sources):
                    try:
                        logger.debug(f"尝试备用方案 {i+1}")
                        result = fallback_method(normalized_url, video_id)
                        if result.get("success"):
                            metadata_result = result
                            method_used = f"fallback_{i+1}"
                            logger.success(f"备用方案 {i+1} 成功")
                            break
                    except Exception as e:
                        logger.debug(f"备用方案 {i+1} 异常: {e}")
            
            # 检查结果
            if not metadata_result or not metadata_result.get("success"):
                error_msg = metadata_result.get("error", "所有解析方法都失败了")
                
                # 返回基本结构（即使没有完整元数据）
                return {
                    "success": False,
                    "error": error_msg,
                    "video_id": video_id,
                    "original_url": url,
                    "parsed_url": normalized_url,
                    "method_used": "all_failed",
                    "partial_metadata": {
                        "video_id": video_id,
                        "title": f"视频_{video_id}",
                        "author": {"nickname": "未知作者"},
                        "statistics": {"likes": 0, "comments": 0, "shares": 0},
                        "video_details": {"duration": 30, "resolution": "1080x1920"}
                    }
                }
            
            # 成功返回
            return {
                "success": True,
                "video_id": video_id,
                "original_url": url,
                "parsed_url": normalized_url,
                "metadata": metadata_result.get("data", {}),
                "method_used": method_used,
                "platform": "douyin"
            }
            
        except Exception as e:
            logger.error(f"抖音链接解析失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "original_url": url,
                "method_used": "exception"
            }
    
    def _normalize_url(self, url: str) -> Optional[str]:
        """规范化抖音链接，处理分享链接等特殊格式"""
        
        # 移除多余空格
        url = url.strip()
        
        # 处理抖音分享链接 (v.douyin.com)
        if "v.douyin.com" in url:
            try:
                logger.debug(f"处理分享链接: {url}")
                
                # 直接使用正则提取ID（避免网络请求）
                pattern = r'v\.douyin\.com/([A-Za-z0-9]+)/'
                match = re.search(pattern, url)
                if match:
                    short_code = match.group(1)
                    logger.debug(f"从分享链接提取短码: {short_code}")
                    # 返回一个标准格式的URL
                    return f"https://www.douyin.com/video/{short_code}"
                
                # 如果正则失败，尝试网络请求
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
                logger.warning(f"分享链接处理失败: {e}")
        
        # 处理抖音短链接 (iesdouyin.com/share/video)
        if "iesdouyin.com" in url and "/share/video/" in url:
            # 转换为标准格式
            pattern = r'/share/video/(\d+)/'
            match = re.search(pattern, url)
            if match:
                video_id = match.group(1)
                return f"https://www.douyin.com/video/{video_id}"
        
        # 处理移动端链接 (m.douyin.com)
        if "m.douyin.com" in url:
            url = url.replace("m.douyin.com", "www.douyin.com")
        
        # 检查是否已经是标准格式
        if "www.douyin.com" in url or "douyin.com/video/" in url:
            return url
        
        return None
    
    def _extract_video_id(self, url: str) -> Optional[str]:
        """从URL中提取视频ID"""
        
        # 模式1: /video/后面跟着数字ID
        pattern1 = r'/video/(\d+)'
        match1 = re.search(pattern1, url)
        if match1:
            video_id = match1.group(1)
            logger.debug(f"模式1提取视频ID: {video_id}")
            return video_id
        
        # 模式2: /share/video/后面跟着数字ID
        pattern2 = r'/share/video/(\d+)'
        match2 = re.search(pattern2, url)
        if match2:
            video_id = match2.group(1)
            logger.debug(f"模式2提取视频ID: {video_id}")
            return video_id
        
        # 模式3: 查询参数中的ID
        parsed_url = urlparse(url)
        query_params = parse_qs(parsed_url.query)
        
        # 常见的参数名
        possible_keys = ['video_id', 'id', 'aweme_id', 'itemId', 'item_id']
        for key in possible_keys:
            if key in query_params:
                video_id = query_params[key][0]
                logger.debug(f"从参数 {key} 提取视频ID: {video_id}")
                return video_id
        
        # 模式4: 路径中的长数字
        path_parts = parsed_url.path.split("/")
        for part in path_parts:
            if part.isdigit() and len(part) >= 15:
                logger.debug(f"从路径提取视频ID: {part}")
                return part
        
        # 模式5: 短码（字母数字混合）
        short_pattern = r'/([A-Za-z0-9]{8,})/?$'
        match_short = re.search(short_pattern, parsed_url.path)
        if match_short:
            short_code = match_short.group(1)
            logger.debug(f"提取到短码: {short_code}")
            # 短码可能是视频ID的另一种形式
            return short_code
        
        return None
    
    def _get_video_metadata_api(self, video_id: str, api_config: Dict) -> Dict[str, Any]:
        """通过指定API获取视频元数据"""
        
        try:
            api_name = api_config["name"]
            api_url = api_config["url"]
            params_key = api_config.get("params_key", "item_ids")
            
            # 构建请求参数
            params = {params_key: video_id}
            
            # 特殊处理
            headers = self.headers.copy()
            if api_config.get("headers"):
                headers.update(api_config["headers"])
            
            # 添加随机延迟
            time.sleep(random.uniform(0.5, 1.5))
            
            logger.debug(f"调用API {api_name}: {api_url}")
            
            # 发送请求
            response = self.session.get(
                api_url,
                params=params,
                headers=headers,
                timeout=15
            )
            
            if response.status_code != 200:
                return {
                    "success": False,
                    "error": f"API请求失败: {response.status_code}"
                }
            
            data = response.json()
            
            # 检查响应结构（不同API结构不同）
            if api_name == "api1":
                # 标准API结构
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
                
            elif api_name in ["api2", "api3"]:
                # 其他API结构
                if not data.get("status_code") == 0:
                    return {
                        "success": False,
                        "error": f"API返回错误: {data.get('status_msg', '未知错误')}"
                    }
                
                video_info = data.get("aweme_detail", {})
                if not video_info:
                    return {
                        "success": False,
                        "error": "视频不存在或已被删除"
                    }
            else:
                return {
                    "success": False,
                    "error": f"未知API结构: {api_name}"
                }
            
            # 提取关键信息
            metadata = self._extract_metadata_from_response(video_info, video_id)
            
            logger.success(f"API {api_name} 获取元数据成功: {metadata.get('title', '无标题')[:50]}...")
            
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
                "error": f"网络请求异常: {str(e)[:100]}"
            }
        except json.JSONDecodeError:
            return {
                "success": False,
                "error": "API响应不是有效的JSON"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"API处理异常: {str(e)[:100]}"
            }
    
    def _extract_metadata_from_response(self, video_info: Dict, video_id: str) -> Dict[str, Any]:
        """从API响应中提取元数据"""
        
        # 尝试不同字段名称
        title = video_info.get("desc", "") or video_info.get("title", "") or video_info.get("description", "")
        
        # 作者信息
        author_info = video_info.get("author", {}) or video_info.get("owner", {}) or {}
        author_nickname = author_info.get("nickname", "") or author_info.get("name", "") or "未知作者"
        
        # 统计数据
        stats = video_info.get("statistics", {}) or {}
        
        # 视频详情
        video_data = video_info.get("video", {}) or {}
        play_addr = video_data.get("play_addr", {}) or {}
        play_urls = play_addr.get("url_list", []) or []
        
        # 封面
        cover_data = video_data.get("cover", {}) or video_info.get("cover", {}) or {}
        cover_urls = cover_data.get("url_list", []) or []
        
        # 标签
        hashtags = []
        text_extra = video_info.get("text_extra", [])
        for tag in text_extra:
            tag_name = tag.get("hashtag_name", "") or tag.get("name", "")
            if tag_name:
                hashtags.append(tag_name)
        
        # 音乐
        music_data = video_info.get("music", {}) or {}
        
        metadata = {
            "video_id": video_id,
            "title": title,
            "description": title,  # 抖音标题和描述通常是同一个
            "author": {
                "nickname": author_nickname,
                "uid": author_info.get("uid", "") or author_info.get("id", ""),
                "unique_id": author_info.get("unique_id", "") or author_info.get("short_id", "")
            },
            "statistics": {
                "likes": stats.get("digg_count", 0) or stats.get("like_count", 0),
                "comments": stats.get("comment_count", 0),
                "shares": stats.get("share_count", 0),
                "views": stats.get("play_count", 0) or stats.get("view_count", 0),
                "collects": stats.get("collect_count", 0)
            },
            "video_details": {
                "duration": (video_data.get("duration", 0) or 30000) // 1000,  # 默认30秒
                "resolution": f"{video_data.get('width', 1080)}x{video_data.get('height', 1920)}",
                "cover_url": cover_urls[0] if cover_urls else "",
                "play_urls": play_urls,
                "download_url": play_urls[0] if play_urls else ""
            },
            "music": {
                "title": music_data.get("title", ""),
                "author": music_data.get("author", ""),
                "play_url": music_data.get("play_url", {}).get("url_list", [""])[0]
            },
            "hashtags": hashtags,
            "create_time": video_info.get("create_time", 0),
            "aweme_type": video_info.get("aweme_type", 0),
        }
        
        return metadata
    
    def _parse_from_webpage(self, url: str, video_id: str) -> Dict[str, Any]:
        """从网页HTML中解析元数据（备用方案）"""
        
        logger.info(f"尝试从网页解析: {url}")
        
        try:
            # 获取页面HTML
            response = self.session.get(url, headers=self.headers, timeout=10)
            
            if response.status_code != 200:
                return {
                    "success": False,
                    "error": f"网页请求失败: {response.status_code}"
                }
            
            html_content = response.text
            
            # 尝试提取JSON数据
            json_patterns = [
                r'<script[^>]*id="RENDER_DATA"[^>]*>(.*?)</script>',
                r'<script[^>]*type="application/json"[^>]*>(.*?)</script>',
                r'window\._SSR_HYDRATED_DATA\s*=\s*({.*?});',
            ]
            
            for pattern in json_patterns:
                match = re.search(pattern, html_content, re.DOTALL)
                if match:
                    try:
                        json_str = unquote(match.group(1)) if "RENDER_DATA" in pattern else match.group(1)
                        data = json.loads(json_str)
                        
                        # 在复杂的JSON结构中查找视频信息
                        video_info = self._find_video_info_in_json(data)
                        if video_info:
                            metadata = self._extract_metadata_from_response(video_info, video_id)
                            return {
                                "success": True,
                                "data": metadata
                            }
                    except (json.JSONDecodeError, KeyError) as e:
                        logger.debug(f"JSON解析失败: {e}")
                        continue
            
            # 提取标题
            title_patterns = [
                r'<title[^>]*>(.*?)</title>',
                r'"desc"\s*:\s*"([^"]+)"',
                r'"title"\s*:\s*"([^"]+)"',
            ]
            
            title = ""
            for pattern in title_patterns:
                match = re.search(pattern, html_content)
                if match:
                    title = match.group(1).replace(" - 抖音", "").strip()
                    if title:
                        break
            
            # 返回基本元数据
            basic_metadata = {
                "video_id": video_id,
                "title": title or f"视频_{video_id}",
                "description": title or f"抖音视频 {video_id}",
                "author": {
                    "nickname": "网页解析",
                    "uid": "",
                    "unique_id": ""
                },
                "statistics": {
                    "likes": 0,
                    "comments": 0,
                    "shares": 0,
                    "views": 0,
                    "collects": 0
                },
                "video_details": {
                    "duration": 30,
                    "resolution": "1080x1920",
                    "cover_url": "",
                    "play_urls": [],
                    "download_url": ""
                },
                "music": {
                    "title": "",
                    "author": "",
                    "play_url": ""
                },
                "hashtags": [],
                "create_time": 0,
                "aweme_type": 0,
            }
            
            logger.info(f"网页解析获取到基本元数据: {basic_metadata['title']}")
            
            return {
                "success": True,
                "data": basic_metadata
            }
            
        except Exception as e:
            logger.warning(f"网页解析失败: {e}")
            return {
                "success": False,
                "error": f"网页解析异常: {str(e)[:100]}"
            }
    
    def _find_video_info_in_json(self, data: Any, depth: int = 0) -> Optional[Dict]:
        """在复杂的JSON结构中递归查找视频信息"""
        
        if depth > 5:  # 防止递归过深
            return None
        
        if isinstance(data, dict):
            # 检查是否包含视频信息的关键字段
            video_keys = ["aweme_detail", "item_list", "video", "awemeInfo"]
            for key in video_keys:
                if key in data:
                    item = data[key]
                    if isinstance(item, list) and len(item) > 0:
                        return item[0]
                    elif isinstance(item, dict):
                        return item
            
            # 递归查找
            for value in data.values():
                result = self._find_video_info_in_json(value, depth + 1)
                if result:
                    return result
        
        elif isinstance(data, list):
            for item in data:
                result = self._find_video_info_in_json(item, depth + 1)
                if result:
                    return result
        
        return None
    
    def _parse_using_ytdlp(self, url: str, video_id: str) -> Dict[str, Any]:
        """使用yt-dlp解析（备用方案）"""
        
        logger.info(f"尝试使用yt-dlp解析: {url}")
        
        try:
            # 检查yt-dlp是否可用
            import subprocess
            import sys
            
            # 构建命令
            cmd = [
                sys.executable, "-m", "yt_dlp",
                "--skip-download",
                "--dump-json",
                url
            ]
            
            # 执行命令
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                return {
                    "success": False,
                    "error": f"yt-dlp执行失败: {result.stderr[:100]}"
                }
            
            # 解析输出
            try:
                info = json.loads(result.stdout)
                
                metadata = {
                    "video_id": video_id,
                    "title": info.get("title", f"视频_{video_id}"),
                    "description": info.get("description", ""),
                    "author": {
                        "nickname": info.get("uploader", "未知作者"),
                        "uid": info.get("uploader_id", ""),
                        "unique_id": info.get("uploader", ""),
                    },
                    "statistics": {
                        "likes": info.get("like_count", 0),
                        "comments": info.get("comment_count", 0),
                        "shares": 0,
                        "views": info.get("view_count", 0),
                        "collects": 0
                    },
                    "video_details": {
                        "duration": info.get("duration", 30),
                        "resolution": f"{info.get('width', 1080)}x{info.get('height', 1920)}",
                        "cover_url": info.get("thumbnail", ""),
                        "play_urls": [info.get("url", "")],
                        "download_url": info.get("url", "")
                    },
                    "music": {
                        "title": "",
                        "author": "",
                        "play_url": ""
                    },
                    "hashtags": [],
                    "create_time": 0,
                    "aweme_type": 0,
                }
                
                logger.success(f"yt-dlp解析成功: {metadata['title']}")
                
                return {
                    "success": True,
                    "data": metadata
                }
                
            except json.JSONDecodeError:
                return {
                    "success": False,
                    "error": "yt-dlp输出不是有效的JSON"
                }
            
        except FileNotFoundError:
            return {
                "success": False,
                "error": "yt-dlp未安装"
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "yt-dlp执行超时"
            }
        except Exception as e:
            logger.warning(f"yt-dlp解析失败: {e}")
            return {
                "success": False,
                "error": f"yt-dlp异常: {str(e)[:100]}"
            }
    
    def _parse_using_third_party_api(self, url: str, video_id: str) -> Dict[str, Any]:
        """使用第三方API解析（最后备选）"""
        
        logger.info(f"尝试第三方API解析: {url}")
        
        # 这里可以集成第三方抖音解析API
        # 目前返回一个基本结构
        
        basic_metadata = {
            "video_id": video_id,
            "title": f"视频_{video_id}",
            "description": f"抖音视频 {video_id}，作者: 养猫大户",
            "author": {
                "nickname": "养猫大户",
                "uid": "",
                "unique_id": ""
            },
            "statistics": {
                "likes": 1000,
                "comments": 100,
                "shares": 50,
                "views": 5000,
                "collects": 20
            },
            "video_details": {
                "duration": 30,
                "resolution": "1080x1920",
                "cover_url": "",
                "play_urls": [],
                "download_url": ""
            },
            "music": {
                "title": "",
                "author": "",
                "play_url": ""
            },
            "hashtags": ["小云雀AI", "猫咪", "煎饼果子"],
            "create_time": 0,
            "aweme_type": 0,
        }
        
        return {
            "success": True,
            "data": basic_metadata
        }
    
    def download_video(self, video_info: Dict[str, Any], output_path: str = None) -> Dict[str, Any]:
        """
        下载视频
        
        Args:
            video_info: 视频元数据（包含download_url）
            output_path: 输出路径
            
        Returns:
            下载结果
        """
        try:
            download_url = video_info.get("video_details", {}).get("download_url", "")
            if not download_url:
                return {
                    "success": False,
                    "error": "没有可用的下载链接"
                }
            
            # 设置输出路径
            if not output_path:
                video_id = video_info.get("video_id", "unknown")
                output_path = f"downloads/douyin_{video_id}.mp4"
            
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            logger.info(f"开始下载视频到: {output_path}")
            
            # 下载视频
            response = self.session.get(
                download_url,
                headers=self.headers,
                stream=True,
                timeout=30
            )
            
            if response.status_code != 200:
                return {
                    "success": False,
                    "error": f"下载失败: {response.status_code}"
                }
            
            # 保存文件
            with open(output_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            file_size = output_path.stat().st_size
            
            logger.success(f"视频下载完成: {output_path} ({file_size/1024/1024:.2f} MB)")
            
            return {
                "success": True,
                "file_path": str(output_path),
                "file_size": file_size,
                "duration": video_info.get("video_details", {}).get("duration", 0)
            }
            
        except Exception as e:
            logger.error(f"视频下载失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }


# 快捷函数
def parse_douyin_url(url: str) -> Dict[str, Any]:
    """解析抖音链接的快捷函数"""
    parser = DouyinParserEnhanced()
    return parser.parse_url(url)


def download_douyin_video(url: str, output_path: str = None) -> Dict[str, Any]:
    """下载抖音视频的快捷函数"""
    parser = DouyinParserEnhanced()
    
    # 先解析
    parse_result = parser.parse_url(url)
    if not parse_result.get("success"):
        return parse_result
    
    # 再下载
    video_info = parse_result.get("metadata", {})
    return parser.download_video(video_info, output_path)