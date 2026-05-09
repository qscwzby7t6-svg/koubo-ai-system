"""商业TTS API客户端 - Fish Audio / OpenAI TTS / 降级方案"""
import os
import requests
import json
from pathlib import Path
from loguru import logger
from ..common.config import get_tts_config

class TTSClient:
    def __init__(self, provider=None):
        cfg = get_tts_config()
        self.provider = provider or cfg.get("provider", "fish_audio")
        logger.info(f"TTS客户端初始化: provider={self.provider}")
    
    def synthesize(self, text: str, output_path: str, 
                   voice: str = None, speed: float = None) -> bool:
        """
        语音合成
        
        Args:
            text: 要合成的文本
            output_path: 输出音频文件路径
            voice: 声音ID
            speed: 语速
            
        Returns:
            是否成功
        """
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        if self.provider == "baidu":
            return self._baidu_synthesize(text, output_path, voice, speed)
        elif self.provider == "fish_audio":
            return self._fish_audio_synthesize(text, output_path, voice, speed)
        elif self.provider == "openai":
            return self._openai_synthesize(text, output_path, voice, speed)
        elif self.provider == "edge_tts":
            return self._edge_tts_synthesize(text, output_path, voice, speed)
        else:
            logger.error(f"不支持的TTS提供商: {self.provider}")
            return False
    
    def _baidu_synthesize(self, text, output_path, voice, speed):
        """百度智能云语音合成"""
        api_key = os.getenv("BAIDU_API_KEY")
        secret_key = os.getenv("BAIDU_SECRET_KEY")
        
        if not api_key or not secret_key:
            logger.warning("百度智能云API密钥未设置，降级到edge-tts")
            return self._edge_tts_synthesize(text, output_path, voice, speed)
        
        cfg = get_tts_config()
        voice = voice or cfg.get("default_voice", "zh-CN-XiaoxiaoNeural")
        speed = speed or cfg.get("speed", 1.0)
        
        try:
            # 百度语音合成API
            import urllib.parse
            import time
            import hashlib
            
            # 获取access_token
            token_url = "https://aip.baidubce.com/oauth/2.0/token"
            token_params = {
                "grant_type": "client_credentials",
                "client_id": api_key,
                "client_secret": secret_key
            }
            
            token_response = requests.get(token_url, params=token_params, timeout=30)
            if token_response.status_code != 200:
                logger.error(f"百度token获取失败: {token_response.status_code} {token_response.text[:200]}")
                return self._edge_tts_synthesize(text, output_path, voice, speed)
            
            token_data = token_response.json()
            access_token = token_data.get("access_token")
            if not access_token:
                logger.error("百度access_token获取失败")
                return self._edge_tts_synthesize(text, output_path, voice, speed)
            
            # 语音合成请求
            tts_url = "https://tsn.baidu.com/text2audio"
            
            # 准备参数
            tts_params = {
                "tex": text,
                "tok": access_token,
                "cuid": "koubo_ai_client",
                "ctp": "1",  # 客户端类型: 1-web
                "lan": "zh",  # 语言: 中文
                "spd": str(int(speed * 5)),  # 语速: 0-15
                "pit": "5",  # 音调: 0-15
                "vol": "5",  # 音量: 0-15
                "per": "0",  # 发音人: 0-女声,1-男声,3-情感男声,4-情感女声
                "aue": "3"   # 音频格式: 3-mp3
            }
            
            response = requests.post(tts_url, data=tts_params, timeout=120)
            
            if response.status_code == 200:
                # 检查响应是否是音频文件
                content_type = response.headers.get('Content-Type', '')
                if 'audio' in content_type or 'mp3' in content_type:
                    with open(output_path, "wb") as f:
                        f.write(response.content)
                    logger.success(f"百度语音合成成功: {output_path}")
                    return True
                else:
                    # 可能是错误信息
                    error_text = response.text[:200]
                    logger.warning(f"百度TTS返回非音频内容: {error_text}")
                    return self._edge_tts_synthesize(text, output_path, voice, speed)
            else:
                logger.warning(f"百度TTS API错误 {response.status_code}: {response.text[:200]}")
                return self._edge_tts_synthesize(text, output_path, voice, speed)
                
        except Exception as e:
            logger.warning(f"百度TTS调用失败: {e}")
            return self._edge_tts_synthesize(text, output_path, voice, speed)
    
    def _fish_audio_synthesize(self, text, output_path, voice, speed):
        """Fish Audio API合成"""
        api_key = os.getenv("FISH_AUDIO_API_KEY")
        if not api_key:
            logger.warning("FISH_AUDIO_API_KEY未设置，降级到edge-tts")
            return self._edge_tts_synthesize(text, output_path, voice, speed)
        
        cfg = get_tts_config()
        voice = voice or cfg.get("default_voice", "default")
        speed = speed or cfg.get("speed", 1.0)
        
        try:
            # 尝试更可靠的API端点
            url = "https://api.fish.audio/v1/tts/generate"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "koubo-ai/1.0"
            }
            payload = {
                "text": text,
                "voice": voice,
                "speed": speed,
                "model": cfg.get("model", "fish-speech-1")
            }
            
            # 使用更长的超时时间
            response = requests.post(url, headers=headers, json=payload, timeout=120)
            
            if response.status_code == 200:
                with open(output_path, "wb") as f:
                    f.write(response.content)
                logger.success(f"Fish Audio合成成功: {output_path}")
                return True
            else:
                logger.warning(f"Fish Audio API错误 {response.status_code}: {response.text[:200]}")
                # 降级到edge-tts
                return self._edge_tts_synthesize(text, output_path, "zh-CN-XiaoxiaoNeural", speed)
                
        except requests.exceptions.SSLError as e:
            logger.warning(f"Fish Audio SSL错误: {e}")
            # 尝试不使用SSL
            try:
                url = "http://api.fish.audio/v1/tts/generate"
                response = requests.post(url, headers=headers, json=payload, timeout=120, verify=False)
                if response.status_code == 200:
                    with open(output_path, "wb") as f:
                        f.write(response.content)
                    logger.success(f"Fish Audio合成成功（HTTP）: {output_path}")
                    return True
            except Exception as e2:
                logger.warning(f"Fish Audio HTTP也失败: {e2}")
                
            return self._edge_tts_synthesize(text, output_path, "zh-CN-XiaoxiaoNeural", speed)
        except Exception as e:
            logger.warning(f"Fish Audio调用失败: {e}")
            return self._edge_tts_synthesize(text, output_path, "zh-CN-XiaoxiaoNeural", speed)
    
    def _openai_synthesize(self, text, output_path, voice, speed):
        """OpenAI TTS API合成"""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            logger.warning("OPENAI_API_KEY未设置，降级到edge-tts")
            return self._edge_tts_synthesize(text, output_path, voice, speed)
        
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            
            voice = voice or "alloy"
            speed = speed or 1.0
            
            response = client.audio.speech.create(
                model="tts-1",
                voice=voice,
                input=text,
                speed=speed
            )
            
            response.stream_to_file(output_path)
            logger.success(f"OpenAI TTS合成成功: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"OpenAI TTS调用失败: {e}")
            return self._edge_tts_synthesize(text, output_path, voice, speed)
    
    def _edge_tts_synthesize(self, text, output_path, voice, speed):
        """Edge TTS降级方案（免费但效果一般）"""
        import asyncio
        
        try:
            import edge_tts
        except ImportError:
            logger.info("安装edge-tts...")
            os.system("pip install edge-tts --quiet")
            import edge_tts
        
        voice = voice or "zh-CN-XiaoxiaoNeural"
        speed = speed or 1.0
        rate = f"{int((speed - 1.0) * 100):+d}%"
        
        async def _synthesize():
            communicate = edge_tts.Communicate(text, voice, rate=rate)
            await communicate.save(output_path)
        
        try:
            asyncio.run(_synthesize())
            logger.success(f"Edge TTS合成成功: {output_path}")
            return True
        except Exception as e:
            logger.error(f"Edge TTS合成失败: {e}")
            return False

# 全局单例
_tts_client = None

def get_tts_client() -> TTSClient:
    global _tts_client
    if _tts_client is None:
        _tts_client = TTSClient()
    return _tts_client
