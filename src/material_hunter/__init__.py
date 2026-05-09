"""素材捕手模块 - 自动从视频中提取口播文案"""
from .script_extractor import ScriptExtractor, extract_script_from_url

__all__ = ["ScriptExtractor", "extract_script_from_url"]