"""全局配置加载器"""
import yaml
import os
from pathlib import Path
from loguru import logger

_CONFIG = None

def get_config() -> dict:
    """获取全局配置，懒加载"""
    global _CONFIG
    if _CONFIG is None:
        config_path = os.getenv("CONFIG_PATH", "/workspace/koubo-ai/config/settings.yaml")
        with open(config_path, "r", encoding="utf-8") as f:
            _CONFIG = yaml.safe_load(f)
        logger.info(f"配置加载完成: {config_path}")
    return _CONFIG

def get_llm_config() -> dict:
    return get_config()["llm"]

def get_tts_config() -> dict:
    return get_config()["tts"]

def get_avatar_config() -> dict:
    return get_config()["avatar"]

def get_video_config() -> dict:
    return get_config()["video"]

        
class Config:
    """配置管理器"""
    
    def __init__(self, config_path: str = None):
        self._config = None
        self._config_path = config_path or os.getenv("CONFIG_PATH", str(Path(__file__).parent.parent.parent / "config" / "settings.yaml"))
    
    def get(self, key: str, default=None):
        """获取配置值"""
        if self._config is None:
            self._load_config()
        
        # 支持嵌套路径如 "llm.provider"
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def _load_config(self):
        """加载配置文件"""
        try:
            import yaml
            with open(self._config_path, "r", encoding="utf-8") as f:
                self._config = yaml.safe_load(f)
        except Exception as e:
            print(f"加载配置文件失败: {e}")
            self._config = {}
    
    def __getitem__(self, key):
        """支持字典式访问"""
        return self.get(key)
