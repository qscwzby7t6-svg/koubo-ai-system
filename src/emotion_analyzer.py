"""情感分析模块 - 基于文案情感生成匹配的视频和BGM
实现需求：伤心的文案 → 伤心的视频 → 忧伤的BGM
"""
import re
from typing import Dict, List, Optional, Tuple
from snownlp import SnowNLP
from loguru import logger


class EmotionAnalyzer:
    """情感分析器 - 支持中文文本情感分析和情感分类"""
    
    # 情感关键词词典（用于增强识别）
    EMOTION_KEYWORDS = {
        "悲伤": [
            "伤心", "难过", "痛苦", "悲伤", "心痛", "流泪", "哭泣", "失落", "失望", "忧郁",
            "忧郁", "伤感", "哀伤", "悲情", "心痛", "眼泪", "哭", "痛", "愁", "忧", "郁"
        ],
        "开心": [
            "开心", "快乐", "高兴", "欢乐", "喜悦", "兴奋", "愉悦", "幸福", "美好", "美妙",
            "欢快", "愉快", "惊喜", "庆祝", "成功", "胜利", "优秀", "棒", "好", "爱", "喜"
        ],
        "激励": [
            "加油", "努力", "奋斗", "拼搏", "坚持", "成功", "突破", "挑战", "战胜", "胜利",
            "梦想", "目标", "未来", "前进", "进步", "成长", "提升", "超越", "不怕", "勇敢"
        ],
        "紧张": [
            "紧张", "害怕", "恐惧", "恐慌", "焦虑", "担忧", "不安", "危险", "危机", "紧急",
            "可怕", "恐怖", "惊吓", "惊悚", "悬念", "疑团", "神秘", "未知", "黑暗", "夜"
        ],
        "中性": [
            "介绍", "说明", "讲解", "分析", "评价", "讨论", "分享", "记录", "观察", "研究",
            "新闻", "资讯", "知识", "学习", "教育", "科普", "技术", "方法", "步骤", "流程"
        ]
    }
    
    # 情感映射到视频风格
    EMOTION_VIDEO_STYLE_MAP = {
        "悲伤": {
            "name": "忧郁风格",
            "description": "适合悲伤情感的视觉风格",
            "color_tone": "冷色调",  # 蓝色、灰色、紫色
            "saturation": "低饱和度",
            "motion_rhythm": "缓慢平稳",
            "scene_type": ["阴雨天", "黄昏", "孤独场景", "安静室内"],
            "transition_style": "淡入淡出",
            "filter_effect": "暗淡、模糊"
        },
        "开心": {
            "name": "欢乐风格",
            "description": "适合开心情感的视觉风格",
            "color_tone": "暖色调",  # 黄色、橙色、红色
            "saturation": "高饱和度",
            "motion_rhythm": "轻快跳跃",
            "scene_type": ["阳光", "花朵", "笑脸", "庆祝场景", "户外活动"],
            "transition_style": "快速切换",
            "filter_effect": "明亮、鲜艳"
        },
        "激励": {
            "name": "励志风格",
            "description": "适合激励情感的视觉风格",
            "color_tone": "金色红色系",  # 金色、红色、橙色
            "saturation": "高对比度",
            "motion_rhythm": "有力加速",
            "scene_type": ["日出", "高山", "奔跑", "攀登", "胜利场景"],
            "transition_style": "缩放推进",
            "filter_effect": "锐利、高对比"
        },
        "紧张": {
            "name": "悬疑风格",
            "description": "适合紧张情感的视觉风格",
            "color_tone": "暗色调",  # 黑色、深蓝、暗红
            "saturation": "强对比",
            "motion_rhythm": "急促不规则",
            "scene_type": ["夜晚", "阴影", "快速切换", "特写镜头"],
            "transition_style": "闪切、快速转场",
            "filter_effect": "暗角、噪点"
        },
        "中性": {
            "name": "平和风格",
            "description": "适合中性情感的视觉风格",
            "color_tone": "自然色调",  # 绿色、棕色、米色
            "saturation": "中等饱和度",
            "motion_rhythm": "平稳流畅",
            "scene_type": ["自然风光", "城市街景", "办公场景", "学习环境"],
            "transition_style": "平滑过渡",
            "filter_effect": "自然、清晰"
        }
    }
    
    # 情感映射到BGM风格
    EMOTION_BGM_STYLE_MAP = {
        "悲伤": {
            "name": "忧伤音乐",
            "description": "适合悲伤情感的背景音乐",
            "music_type": "钢琴曲、小提琴慢板",
            "tempo_bpm": "慢 (60-80 BPM)",
            "key": "小调",
            "instruments": ["钢琴", "小提琴", "大提琴"],
            "volume_level": 0.2,  # 轻柔
            "fade_in_out": 2.0,  # 淡入淡出时长
            "mood": "忧伤、沉思、怀念"
        },
        "开心": {
            "name": "欢乐音乐",
            "description": "适合开心情感的背景音乐",
            "music_type": "流行乐、电子舞曲",
            "tempo_bpm": "快 (120-140 BPM)",
            "key": "大调",
            "instruments": ["吉他", "鼓", "合成器", "贝斯"],
            "volume_level": 0.4,  # 中等
            "fade_in_out": 1.5,
            "mood": "欢乐、活泼、兴奋"
        },
        "激励": {
            "name": "励志音乐",
            "description": "适合激励情感的背景音乐",
            "music_type": "交响乐、摇滚乐",
            "tempo_bpm": "有力 (100-120 BPM)",
            "key": "大调",
            "instruments": ["管弦乐", "电吉他", "鼓", "号角"],
            "volume_level": 0.5,  # 中等偏大
            "fade_in_out": 1.0,
            "mood": "振奋、激昂、充满力量"
        },
        "紧张": {
            "name": "悬疑音乐",
            "description": "适合紧张情感的背景音乐",
            "music_type": "悬疑音乐、电子氛围",
            "tempo_bpm": "不规则",
            "key": "不和谐",
            "instruments": ["合成器", "打击乐", "电子音效"],
            "volume_level": 0.3,  # 变化
            "fade_in_out": 0.5,
            "mood": "紧张、悬疑、神秘"
        },
        "中性": {
            "name": "轻音乐",
            "description": "适合中性情感的背景音乐",
            "music_type": "轻音乐、环境音",
            "tempo_bpm": "中 (80-100 BPM)",
            "key": "混合",
            "instruments": ["钢琴", "吉他", "自然音效"],
            "volume_level": 0.25,  # 低
            "fade_in_out": 3.0,
            "mood": "平和、放松、专注"
        }
    }
    
    def __init__(self):
        """初始化情感分析器"""
        logger.info("情感分析器初始化完成")
        
    def analyze(self, text: str) -> Dict:
        """
        分析文本情感
        
        Args:
            text: 中文文本
            
        Returns:
            Dict: 包含情感分析结果
            {
                "emotion_type": "悲伤/开心/激励/紧张/中性",
                "emotion_intensity": 0.8,  # 0-1
                "confidence": 0.9,  # 置信度
                "keywords_found": ["伤心", "难过"],  # 发现的关键词
                "snow_nlp_score": 0.3,  # SnowNLP原始分数
                "analysis_method": "snow_nlp+keywords"  # 分析方法
            }
        """
        if not text or not isinstance(text, str):
            return self._default_emotion_result("中性")
        
        # 1. SnowNLP基础情感分析
        snownlp_score = self._analyze_with_snownlp(text)
        
        # 2. 关键词情感分析
        keyword_analysis = self._analyze_with_keywords(text)
        
        # 3. 融合分析结果
        emotion_result = self._fuse_analysis_results(snownlp_score, keyword_analysis, text)
        
        logger.info(f"情感分析完成: 文案长度={len(text)}, 情感={emotion_result['emotion_type']}, "
                   f"强度={emotion_result['emotion_intensity']:.2f}")
        
        return emotion_result
    
    def get_video_style(self, emotion_type: str) -> Dict:
        """
        根据情感类型获取视频风格配置
        
        Args:
            emotion_type: 情感类型
            
        Returns:
            Dict: 视频风格配置
        """
        if emotion_type not in self.EMOTION_VIDEO_STYLE_MAP:
            emotion_type = "中性"
            
        return self.EMOTION_VIDEO_STYLE_MAP[emotion_type]
    
    def get_bgm_style(self, emotion_type: str, duration: float = 30.0) -> Dict:
        """
        根据情感类型和时长获取BGM配置
        
        Args:
            emotion_type: 情感类型
            duration: 视频时长(秒)
            
        Returns:
            Dict: BGM配置
        """
        if emotion_type not in self.EMOTION_BGM_STYLE_MAP:
            emotion_type = "中性"
            
        bgm_style = self.EMOTION_BGM_STYLE_MAP[emotion_type].copy()
        
        # 根据时长调整参数
        if duration > 60:  # 长视频
            bgm_style["volume_level"] = min(bgm_style["volume_level"] * 0.9, 0.4)
            bgm_style["fade_in_out"] = max(bgm_style["fade_in_out"], 3.0)
        elif duration < 15:  # 短视频
            bgm_style["volume_level"] = min(bgm_style["volume_level"] * 1.1, 0.5)
            bgm_style["fade_in_out"] = min(bgm_style["fade_in_out"], 1.5)
            
        return bgm_style
    
    def verify_emotion_consistency(self, text_emotion: str, video_style, bgm_style) -> bool:
        """
        验证情感一致性
        
        Args:
            text_emotion: 文案情感
            video_style: 视频风格（字符串或字典）
            bgm_style: BGM风格（字符串或字典）
            
        Returns:
            bool: 是否一致
        """
        # 提取情感类型
        expected_emotion = text_emotion
        
        # 处理视频风格
        if isinstance(video_style, dict) and 'name' in video_style:
            video_emotion = self._extract_emotion_from_style(video_style['name'])
        elif isinstance(video_style, str):
            video_emotion = self._extract_emotion_from_style(video_style)
        else:
            video_emotion = "中性"
        
        # 处理BGM风格
        if isinstance(bgm_style, dict) and 'name' in bgm_style:
            bgm_emotion = self._extract_emotion_from_style(bgm_style['name'])
        elif isinstance(bgm_style, str):
            bgm_emotion = self._extract_emotion_from_style(bgm_style)
        else:
            bgm_emotion = "中性"
        
        consistency = (video_emotion == expected_emotion and 
                      bgm_emotion == expected_emotion)
        
        if not consistency:
            logger.warning(f"情感一致性验证失败: "
                          f"文案={expected_emotion}, 视频={video_emotion}, BGM={bgm_emotion}")
        
        return consistency
    
    def _analyze_with_snownlp(self, text: str) -> float:
        """使用SnowNLP分析情感"""
        try:
            s = SnowNLP(text)
            sentiment_score = s.sentiments  # 0-1，越接近1越正面
            
            # SnowNLP返回的是正面情感概率，需要转换
            # 0-0.3: 负面, 0.3-0.7: 中性, 0.7-1: 正面
            return sentiment_score
            
        except Exception as e:
            logger.error(f"SnowNLP分析失败: {e}")
            return 0.5  # 中性作为默认值
    
    def _analyze_with_keywords(self, text: str) -> Dict:
        """使用关键词分析情感"""
        text_lower = text.lower()
        
        emotion_counts = {emotion: 0 for emotion in self.EMOTION_KEYWORDS}
        found_keywords = {emotion: [] for emotion in self.EMOTION_KEYWORDS}
        
        # 统计每种情感关键词出现的次数
        for emotion, keywords in self.EMOTION_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text or keyword in text_lower:
                    emotion_counts[emotion] += 1
                    found_keywords[emotion].append(keyword)
        
        # 找出出现次数最多的情感
        max_count = max(emotion_counts.values())
        if max_count == 0:
            return {"emotion_type": "中性", "confidence": 0.5, "keywords": []}
        
        # 可能有多个情感类型并列最高
        top_emotions = [e for e, count in emotion_counts.items() if count == max_count]
        
        # 如果只有一个最高，就选择它
        if len(top_emotions) == 1:
            emotion_type = top_emotions[0]
        else:
            # 多个并列，优先选择非中性情感
            non_neutral = [e for e in top_emotions if e != "中性"]
            emotion_type = non_neutral[0] if non_neutral else "中性"
        
        # 计算置信度：关键词数量占总关键词比例
        total_keywords = sum(emotion_counts.values())
        confidence = min(max_count / max(total_keywords, 1), 1.0)
        
        return {
            "emotion_type": emotion_type,
            "confidence": confidence,
            "keywords": found_keywords[emotion_type]
        }
    
    def _fuse_analysis_results(self, snownlp_score: float, keyword_analysis: Dict, text: str) -> Dict:
        """融合SnowNLP和关键词分析结果"""
        
        keyword_emotion = keyword_analysis["emotion_type"]
        keyword_confidence = keyword_analysis["confidence"]
        
        # 1. 首先检查是否有明确的关键词
        keyword_found = any(keyword_analysis["keywords"])
        
        if keyword_found:
            # 有关键词发现，优先使用关键词结果
            emotion_type = keyword_emotion
            confidence = max(keyword_confidence, 0.6)  # 提高置信度
            intensity = self._calculate_emotion_intensity(keyword_emotion, snownlp_score, text)
            
        # 2. 否则使用SnowNLP结果
        else:
            # 将SnowNLP分数映射到情感类型
            if snownlp_score < 0.3:
                emotion_type = "悲伤"
                confidence = (0.3 - snownlp_score) * 3  # 0-0.9
            elif snownlp_score > 0.7:
                emotion_type = "开心"
                confidence = (snownlp_score - 0.7) * 3  # 0-0.9
            else:
                emotion_type = "中性"
                confidence = 0.5
            
            intensity = snownlp_score if emotion_type == "开心" else 1 - snownlp_score
        
        # 检查文本中是否有明显的激励或紧张关键词
        if emotion_type in ["悲伤", "开心", "中性"]:
            # 再次检查特殊情感
            text_lower = text.lower()
            
            # 激励关键词检查 - 更强的关键词
            incentive_keywords = ["加油", "努力", "奋斗", "拼搏", "坚持", "胜利", "成功", "突破", "挑战", "战胜"]
            incentive_found = any(keyword in text or keyword in text_lower for keyword in incentive_keywords)
            
            # 紧张关键词检查 - 更强的关键词
            tension_keywords = ["紧张", "害怕", "恐惧", "危险", "危机", "恐慌", "焦虑", "不安", "可怕", "恐怖"]
            tension_found = any(keyword in text or keyword in text_lower for keyword in tension_keywords)
            
            # 悲伤关键词检查
            sad_keywords = ["伤心", "难过", "痛苦", "悲伤", "心痛", "流泪", "哭泣", "失落", "失望", "忧郁"]
            sad_found = any(keyword in text or keyword in text_lower for keyword in sad_keywords)
            
            # 开心关键词检查
            happy_keywords = ["开心", "快乐", "高兴", "欢乐", "喜悦", "兴奋", "愉悦", "幸福", "美好", "美妙"]
            happy_found = any(keyword in text or keyword in text_lower for keyword in happy_keywords)
            
            # 优先级：激励 > 紧张 > 悲伤 > 开心 > 中性
            if incentive_found:
                emotion_type = "激励"
                confidence = max(confidence, 0.7)
            elif tension_found:
                emotion_type = "紧张"
                confidence = max(confidence, 0.7)
            elif sad_found:
                emotion_type = "悲伤"
                confidence = max(confidence, 0.7)
            elif happy_found:
                emotion_type = "开心"
                confidence = max(confidence, 0.7)
        
        return {
            "emotion_type": emotion_type,
            "emotion_intensity": min(intensity, 1.0),
            "confidence": min(confidence, 1.0),
            "keywords_found": keyword_analysis["keywords"],
            "snow_nlp_score": snownlp_score,
            "analysis_method": "snow_nlp+keywords"
        }
    
    def _calculate_emotion_intensity(self, emotion_type: str, snownlp_score: float, text: str) -> float:
        """计算情感强度"""
        
        if emotion_type == "悲伤":
            # 悲伤：SnowNLP分数越低，强度越高
            intensity = 1.0 - snownlp_score
        elif emotion_type == "开心":
            # 开心：SnowNLP分数越高，强度越高
            intensity = snownlp_score
        elif emotion_type == "激励":
            # 激励：根据文本长度和关键词密度
            intensity = min(len(text) / 200, 0.8) + 0.2  # 0.2-1.0
        elif emotion_type == "紧张":
            # 紧张：根据标点符号密度
            punctuation_count = text.count("!") + text.count("?") + text.count("！") + text.count("？")
            intensity = min(punctuation_count / 10, 0.8) + 0.2
        else:  # 中性
            intensity = 0.5
            
        return min(intensity, 1.0)
    
    def _extract_emotion_from_style(self, style_str: str) -> str:
        """从风格字符串中提取情感类型"""
        # 情感到风格的映射
        style_to_emotion = {
            # 视频风格映射
            "忧郁风格": "悲伤",
            "忧郁": "悲伤",
            "悲伤": "悲伤",
            "欢乐风格": "开心",
            "欢乐": "开心",
            "开心": "开心",
            "励志风格": "激励",
            "励志": "激励",
            "激励": "激励",
            "悬疑风格": "紧张",
            "悬疑": "紧张",
            "紧张": "紧张",
            "平和风格": "中性",
            "平和": "中性",
            # BGM风格映射
            "忧伤音乐": "悲伤",
            "忧伤": "悲伤",
            "欢乐音乐": "开心",
            "励志音乐": "激励",
            "悬疑音乐": "紧张",
            "轻音乐": "中性",
        }
        
        if not style_str:
            return "中性"
        
        for style_name, emotion in style_to_emotion.items():
            if style_name in style_str:
                return emotion
        
        # 尝试从关键词提取
        for emotion in self.EMOTION_KEYWORDS:
            if emotion in style_str:
                return emotion
        
        return "中性"
    
    def _default_emotion_result(self, emotion_type: str = "中性") -> Dict:
        """返回默认情感结果"""
        return {
            "emotion_type": emotion_type,
            "emotion_intensity": 0.5,
            "confidence": 0.5,
            "keywords_found": [],
            "snow_nlp_score": 0.5,
            "analysis_method": "default"
        }


# 单元测试
if __name__ == "__main__":
    # 测试不同情感的文案
    test_cases = [
        ("今天好伤心，失去了最爱的人，眼泪止不住地流。", "悲伤"),
        ("太开心了！我考试通过了，庆祝一下！", "开心"),
        ("加油！坚持就是胜利，我们一起奋斗！", "激励"),
        ("好紧张啊，明天就要面试了，怎么办？", "紧张"),
        ("这是一个关于人工智能技术的介绍文档。", "中性")
    ]
    
    analyzer = EmotionAnalyzer()
    
    for text, expected_emotion in test_cases:
        result = analyzer.analyze(text)
        print(f"文案: {text[:30]}...")
        print(f"  预期: {expected_emotion}, 实际: {result['emotion_type']}")
        print(f"  强度: {result['emotion_intensity']:.2f}, 置信度: {result['confidence']:.2f}")
        print(f"  关键词: {result['keywords_found']}")
        print(f"  视频风格: {analyzer.get_video_style(result['emotion_type'])['name']}")
        print(f"  BGM风格: {analyzer.get_bgm_style(result['emotion_type'])['name']}")
        print("-" * 50)