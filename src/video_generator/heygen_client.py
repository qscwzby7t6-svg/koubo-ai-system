"""HeyGen数字人API客户端"""
import os
import time
import requests
from pathlib import Path
from loguru import logger
from ..common.config import get_avatar_config

class HeyGenClient:
    def __init__(self):
        cfg = get_avatar_config()
        self.api_key = os.getenv("HEYGEN_API_KEY")
        self.base_url = "https://api.heygen.com"
        self.default_avatar_id = cfg.get("default_avatar_id", "")
        logger.info(f"HeyGen客户端初始化: avatar_id={self.default_avatar_id or '未设置'}")
    
    def generate_video(self, audio_path: str = None, text: str = None,
                       avatar_id: str = None, output_path: str = None) -> dict:
        """
        生成数字人视频
        
        Args:
            audio_path: 音频文件路径（驱动数字人）
            text: 文本（如果不用音频，直接用文本驱动）
            avatar_id: 数字人形象ID
            output_path: 输出视频路径
            
        Returns:
            {"success": bool, "video_path": str, "video_id": str}
        """
        if not self.api_key:
            logger.warning("HEYGEN_API_KEY未设置，无法调用HeyGen")
            return {"success": False, "error": "API Key未配置"}
        
        avatar_id = avatar_id or self.default_avatar_id
        if not avatar_id:
            logger.error("未设置avatar_id，无法生成数字人视频")
            return {"success": False, "error": "avatar_id未配置"}
        
        try:
            # 方式1：文本驱动（推荐，更简单）
            if text and not audio_path:
                video_id = self._create_video_by_text(text, avatar_id)
            # 方式2：音频驱动
            elif audio_path:
                video_id = self._create_video_by_audio(audio_path, avatar_id)
            else:
                return {"success": False, "error": "需要提供text或audio_path"}
            
            if not video_id:
                return {"success": False, "error": "视频创建失败"}
            
            # 等待视频生成完成
            video_url = self._wait_for_completion(video_id)
            
            if not video_url:
                return {"success": False, "error": "视频生成超时"}
            
            # 下载视频
            if output_path:
                self._download_video(video_url, output_path)
                return {"success": True, "video_path": output_path, "video_id": video_id}
            else:
                return {"success": True, "video_url": video_url, "video_id": video_id}
                
        except Exception as e:
            logger.error(f"HeyGen视频生成失败: {e}")
            return {"success": False, "error": str(e)}
    
    def _create_video_by_text(self, text: str, avatar_id: str) -> str:
        """通过文本创建数字人视频"""
        url = f"{self.base_url}/v2/video/generate"
        
        headers = {
            "X-Api-Key": self.api_key,
            "Content-Type": "application/json"
        }
        
        payload = {
            "test": False,
            "video_inputs": [{
                "character": {
                    "type": "avatar",
                    "avatar_id": avatar_id,
                    "avatar_style": "normal"
                },
                "voice": {
                    "type": "text",
                    "input_text": text,
                    "voice_id": "2b8ba6a6-1c85-4bab-8f5c-507f1a8cwriterG",  # 默认中文女声
                }
            }],
            "dimension": {"width": 720, "height": 1280}
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            video_id = data.get("data", {}).get("video_id")
            logger.info(f"HeyGen视频创建成功: video_id={video_id}")
            return video_id
        else:
            logger.error(f"HeyGen API错误: {response.status_code} {response.text[:200]}")
            return None
    
    def _create_video_by_audio(self, audio_path: str, avatar_id: str) -> str:
        """通过音频创建数字人视频（需要先上传音频）"""
        logger.warning("音频驱动模式需要HeyGen企业版API，建议使用文本驱动")
        return None
    
    def _wait_for_completion(self, video_id: str, timeout: int = 300) -> str:
        """等待视频生成完成"""
        url = f"{self.base_url}/v1/video_status.get"
        
        headers = {"X-Api-Key": self.api_key}
        params = {"video_id": video_id}
        
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            response = requests.get(url, headers=headers, params=params, timeout=30)
            
            if response.status_code == 200:
                data = response.json().get("data", {})
                status = data.get("status")
                
                if status == "completed":
                    video_url = data.get("video_url")
                    logger.success(f"HeyGen视频生成完成: {video_url[:50]}...")
                    return video_url
                elif status == "failed":
                    logger.error(f"HeyGen视频生成失败: {data.get('error', '未知错误')}")
                    return None
                else:
                    logger.info(f"HeyGen视频生成中: status={status}")
            
            time.sleep(10)  # 每10秒检查一次
        
        logger.error("HeyGen视频生成超时")
        return None
    
    def _download_video(self, url: str, output_path: str) -> bool:
        """下载生成的视频"""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        response = requests.get(url, timeout=120)
        
        if response.status_code == 200:
            with open(output_path, "wb") as f:
                f.write(response.content)
            logger.success(f"视频下载完成: {output_path}")
            return True
        
        logger.error(f"视频下载失败: {response.status_code}")
        return False
    
    def list_avatars(self) -> list:
        """获取可用的数字人形象列表"""
        url = f"{self.base_url}/v1/avatar.list"
        headers = {"X-Api-Key": self.api_key}
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            if response.status_code == 200:
                avatars = response.json().get("data", {}).get("avatars", [])
                logger.info(f"获取到 {len(avatars)} 个数字人形象")
                return avatars
            else:
                logger.error(f"获取形象列表失败: {response.status_code}")
                return []
        except Exception as e:
            logger.error(f"获取形象列表失败: {e}")
            return []


# 全局单例
_heygen_client = None

def get_heygen_client() -> HeyGenClient:
    global _heygen_client
    if _heygen_client is None:
        _heygen_client = HeyGenClient()
    return _heygen_client
