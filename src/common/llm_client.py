"""LLM API统一客户端，支持DeepSeek/GPT-4o/Claude"""
import os
from openai import OpenAI
from loguru import logger
from .config import get_llm_config

class LLMClient:
    def __init__(self, provider=None):
        cfg = get_llm_config()
        self.provider = provider or cfg.get("provider", "deepseek")
        
        if self.provider == "deepseek":
            self.client = OpenAI(
                api_key=os.getenv("DEEPSEEK_API_KEY"),
                base_url=cfg.get("base_url", "https://api.deepseek.com"),
                default_headers={"User-Agent": "koubo-ai/1.0"}
            )
            self.model = cfg.get("model", "deepseek-chat")
        elif self.provider == "openai":
            self.client = OpenAI(
                api_key=os.getenv("OPENAI_API_KEY"),
                default_headers={"User-Agent": "koubo-ai/1.0"}
            )
            self.model = cfg.get("model", "gpt-4o")
        else:
            raise ValueError(f"不支持的LLM提供商: {self.provider}")
        
        logger.info(f"LLM客户端初始化: provider={self.provider}, model={self.model}")
    
    def chat(self, system_prompt: str, user_prompt: str, 
             temperature: float = None, max_tokens: int = None) -> str:
        """发送聊天请求"""
        cfg = get_llm_config()
        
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
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature or cfg.get("temperature", 0.7),
                max_tokens=max_tokens or cfg.get("max_tokens", 2048)
            )
            
            result = response.choices[0].message.content
            logger.debug(f"LLM响应长度: {len(result)}字符")
            return result
            
        except Exception as e:
            error_msg = str(e)
            if "context length" in error_msg or "too long" in error_msg or "400" in error_msg:
                logger.error(f"API输入长度错误: {error_msg[:200]}")
                logger.error(f"系统提示长度: {len(system_prompt)}字符")
                logger.error(f"用户提示长度: {len(user_prompt)}字符")
                logger.error("建议：将输入文本控制在8000字符以内，或分段处理")
                raise ValueError("输入文本过长，超过API限制。请缩短文本或分段处理。")
            else:
                raise e
    
    def chat_simple(self, prompt: str) -> str:
        """简单对话，无system prompt"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=2048
        )
        return response.choices[0].message.content


# 全局单例
_llm_client = None

def get_llm_client() -> LLMClient:
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client
