"""LLM语义级仿写引擎 - 核心模块"""
import re
from loguru import logger
from ..common.llm_client_simple import get_simple_llm_client as get_llm_client

STYLE_PROMPTS = {
    "viral": """病毒式传播风格要求：
- 开头使用"震惊！""绝了！"等强情绪词汇
- 中间穿插"你知道吗？""你敢信？"等互动句
- 结尾加入"赶紧收藏！""关注我！"等行动号召
- 适当使用🔥💥✨🎯💪表情符号
- 每段不超过2句话，节奏紧凑""",

    "professional": """专业讲解风格要求：
- 使用准确的专业术语
- 论述逻辑严谨，有因果推导
- 可引用数据或案例支撑
- 语言简洁，不使用口语化表达
- 适当使用"首先...其次...最后..."结构""",

    "casual": """日常闲聊风格要求：
- 口语化，像朋友聊天一样
- 使用"咱们""其实""说白了"等口语词
- 语气轻松，带点幽默
- 偶尔反问，增强互动感
- 避免"因此""综上所述"等书面语""",

    "educational": """教学讲解风格要求：
- 分步骤讲解，使用"第一步""第二步"标记
- 每个要点后补充"注意："提醒
- 穿插"举个例子""打个比方"辅助理解
- 总结关键要点
- 语言清晰易懂，避免模糊表达"""
}

class SemanticRewriter:
    def __init__(self):
        self.llm = get_llm_client()
        logger.info("语义仿写引擎初始化完成")
    
    def rewrite(self, original_text: str, style: str = "casual",
                target_length: int = None, preserve_points: bool = True) -> dict:
        """
        语义级仿写
        
        Args:
            original_text: 原始文案
            style: 仿写风格 (viral/professional/casual/educational)
            target_length: 目标字数，None则保持原文长度
            preserve_points: 是否保留原文信息点
        
        Returns:
            {
                "original": str,
                "rewritten": str,
                "style": str,
                "original_length": int,
                "rewritten_length": int,
                "quality_score": float  # 0-1
            }
        """
        if style not in STYLE_PROMPTS:
            logger.warning(f"未知风格 {style}，使用casual")
            style = "casual"
        
        logger.info(f"开始语义仿写: style={style}, 原文长度={len(original_text)}")
        
        system_prompt = self._build_system_prompt(style, target_length, preserve_points)
        user_prompt = f"原始文案：\n{original_text}"
        
        try:
            rewritten = self.llm.chat(system_prompt, user_prompt)
            
            # 清理LLM可能添加的前缀
            rewritten = self._clean_llm_output(rewritten)
            
            result = {
                "original": original_text,
                "rewritten": rewritten,
                "style": style,
                "original_length": len(original_text),
                "rewritten_length": len(rewritten),
            }
            
            logger.success(f"仿写完成: {len(original_text)}→{len(rewritten)}字")
            return result
            
        except Exception as e:
            logger.error(f"仿写失败: {e}")
            return {
                "original": original_text,
                "rewritten": original_text,  # 降级返回原文
                "style": style,
                "original_length": len(original_text),
                "rewritten_length": len(original_text),
                "error": str(e)
            }
    
    def batch_rewrite(self, texts: list, style: str = "casual") -> list:
        """批量仿写"""
        results = []
        for i, text in enumerate(texts):
            logger.info(f"批量仿写进度: {i+1}/{len(texts)}")
            result = self.rewrite(text, style)
            results.append(result)
        return results
    
    def _build_system_prompt(self, style: str, target_length: int = None, 
                            preserve_points: bool = True) -> str:
        """构建系统提示词"""
        base = f"""你是一位顶尖的口播文案写手，拥有10年+的短视频文案创作经验。

你的任务是对用户提供的文案进行**语义级仿写**。

{STYLE_PROMPTS[style]}

仿写核心原则（必须严格遵守）：
1. 完全理解原文的核心观点和论述逻辑
2. 用全新的语言和句式重新表达，**禁止直接复制原句**
3. 保留原文所有关键信息点，不添加原文没有的信息
4. 符合{style}风格的语言节奏和表达习惯"""

        if target_length:
            base += f"\n5. 输出字数控制在{target_length}字左右"
        else:
            base += "\n5. 输出字数与原文相近（±20%以内）"
        
        if preserve_points:
            base += "\n6. 必须保留原文所有论据和信息点，不可遗漏"
        
        base += "\n\n直接输出仿写结果，不要包含任何前言、解释、标注或markdown格式。"
        
        return base
    
    def _clean_llm_output(self, text: str) -> str:
        """清理LLM输出"""
        # 移除可能的markdown格式
        text = re.sub(r'^```[\s\S]*?\n', '', text)
        text = re.sub(r'\n```$', '', text)
        
        # 移除常见前缀
        prefixes = [
            "仿写结果：", "仿写后：", "以下是仿写：", "改写后：",
            "好的，", "以下是", "根据您的要求",
        ]
        for prefix in prefixes:
            if text.startswith(prefix):
                text = text[len(prefix):].strip()
        
        # 移除首尾引号
        text = text.strip('"').strip("'").strip()
        
        return text.strip()
