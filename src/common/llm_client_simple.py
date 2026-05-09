"""简单的LLM客户端 - 绕过OpenAI库代理问题"""
import os
import json
import requests
from loguru import logger
from .config import get_llm_config

class SimpleLLMClient:
    def __init__(self, provider=None):
        cfg = get_llm_config()
        self.provider = provider or cfg.get("provider", "deepseek")
        
        if self.provider == "deepseek":
            self.base_url = cfg.get("base_url", "https://api.deepseek.com")
            self.model = cfg.get("model", "deepseek-chat")
            self.api_key = os.getenv("DEEPSEEK_API_KEY")
        elif self.provider == "openai":
            self.base_url = "https://api.openai.com"
            self.model = cfg.get("model", "gpt-4o")
            self.api_key = os.getenv("OPENAI_API_KEY")
        else:
            raise ValueError(f"不支持的LLM提供商: {self.provider}")
        
        if not self.api_key:
            logger.warning(f"{self.provider.upper()}_API_KEY未设置")
        
        logger.info(f"SimpleLLM客户端初始化: provider={self.provider}, model={self.model}")
    
    def chat(self, system_prompt: str, user_prompt: str, 
             temperature: float = None, max_tokens: int = None) -> str:
        """发送聊天请求"""
        cfg = get_llm_config()
        
        if not self.api_key:
            raise ValueError(f"{self.provider.upper()}_API_KEY未设置")
        
        # 🔥 关键修复：检查输入长度，防止API报错
        total_input_length = len(system_prompt) + len(user_prompt)
        MAX_INPUT_LENGTH = 16000  # DeepSeek安全限制
        
        if total_input_length > MAX_INPUT_LENGTH:
            logger.warning(f"输入过长: {total_input_length}字符 > {MAX_INPUT_LENGTH}限制")
            logger.warning("建议：1. 缩短输入文本 2. 分段处理 3. 精简原文")
            
            # 自动截断用户提示（保留系统提示完整）
            if len(user_prompt) > MAX_INPUT_LENGTH - len(system_prompt):
                max_user_length = MAX_INPUT_LENGTH - len(system_prompt) - 100
                user_prompt = user_prompt[:max_user_length] + "...（文本过长已截断）"
                logger.info(f"用户提示已自动截断至{len(user_prompt)}字符")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": "koubo-ai/1.0"
        }
        
        data = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": temperature or cfg.get("temperature", 0.7),
            "max_tokens": max_tokens or cfg.get("max_tokens", 2048),
            "stream": False
        }
        
        try:
            url = f"{self.base_url}/v1/chat/completions"
            response = requests.post(url, headers=headers, json=data, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                if "choices" in result and len(result["choices"]) > 0:
                    content = result["choices"][0]["message"]["content"]
                    logger.debug(f"LLM响应长度: {len(content)}字符")
                    return content
                else:
                    raise ValueError(f"响应格式异常: {result}")
            elif response.status_code == 402:
                raise ValueError("API余额不足，请充值")
            elif response.status_code == 401:
                raise ValueError("API密钥无效")
            elif response.status_code == 429:
                raise ValueError("请求频率限制")
            else:
                raise ValueError(f"HTTP错误 {response.status_code}: {response.text[:200]}")
                
        except requests.exceptions.Timeout:
            raise TimeoutError("请求超时")
        except requests.exceptions.ConnectionError:
            raise ConnectionError("连接错误")
        except Exception as e:
            raise Exception(f"API调用失败: {e}")
    
    def chat_simple(self, prompt: str) -> str:
        """简单对话，无system prompt"""
        if not self.api_key:
            raise ValueError(f"{self.provider.upper()}_API_KEY未设置")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": "koubo-ai/1.0"
        }
        
        data = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "max_tokens": 2048,
            "stream": False
        }
        
        try:
            url = f"{self.base_url}/v1/chat/completions"
            response = requests.post(url, headers=headers, json=data, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"]
            else:
                raise ValueError(f"HTTP错误 {response.status_code}: {response.text[:200]}")
                
        except Exception as e:
            raise Exception(f"API调用失败: {e}")


# 全局单例
_simple_llm_client = None

def get_simple_llm_client() -> SimpleLLMClient:
    global _simple_llm_client
    if _simple_llm_client is None:
        _simple_llm_client = SimpleLLMClient()
    return _simple_llm_client