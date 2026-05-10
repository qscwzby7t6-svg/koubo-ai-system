"""增强版情感分析模块 - 高质量高标准实现
核心功能：伤心的文案 → 伤心的视频 → 忧伤的BGM
"""
import re
import json
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from enum import Enum
from snownlp import SnowNLP
from loguru import logger


class EmotionType(Enum):
    """情感类型枚举"""
    SAD = "悲伤"          # 悲伤、忧郁、伤感
    HAPPY = "开心"        # 快乐、喜悦、兴奋
    INSPIRATIONAL = "激励" # 励志、鼓舞、振奋
    TENSE = "紧张"        # 紧张、焦虑、恐惧
    NEUTRAL = "中性"      # 平静、客观、中性
    MIXED = "混合"        # 混合情感
    UNKNOWN = "未知"      # 无法识别


@dataclass
class EmotionAnalysisResult:
    """情感分析结果数据类"""
    emotion_type: EmotionType
    emotion_intensity: float  # 0-1
    confidence: float        # 0-1
    primary_keywords: List[str]
    secondary_emotions: List[Tuple[EmotionType, float]]  # 次要情感及强度
    snow_nlp_score: float
    analysis_method: str
    emotion_breakdown: Dict[str, float]  # 各情感成分占比
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        result = asdict(self)
        result['emotion_type'] = self.emotion_type.value
        result['secondary_emotions'] = [
            (emotion.value, intensity) 
            for emotion, intensity in self.secondary_emotions
        ]
        return result


@dataclass
class VideoStyleConfig:
    """视频风格配置"""
    name: str
    description: str
    color_palette: List[str]  # 颜色调色板
    color_tone: str           # 颜色基调
    saturation: str           # 饱和度
    motion_rhythm: str        # 运动节奏
    scene_types: List[str]    # 场景类型
    transition_style: str     # 转场风格
    filter_effect: str        # 滤镜效果
    font_family: str          # 字体
    font_color: str           # 字体颜色
    font_size: int            # 字体大小
    animation_type: str       # 动画类型
    background_type: str      # 背景类型


@dataclass  
class BGMConfig:
    """BGM配置"""
    name: str
    description: str
    music_type: str
    tempo_bpm: str
    key_type: str             # 调性
    instruments: List[str]    # 乐器
    volume_level: float       # 音量级别 0-1
    fade_in_out: float        # 淡入淡出时长
    mood_description: str     # 情绪描述
    file_path: Optional[str] = None  # 文件路径（可选）


class EnhancedEmotionAnalyzer:
    """增强版情感分析器"""
    
    # 扩展情感关键词词典
    EMOTION_KEYWORDS = {
        EmotionType.SAD: [
            "伤心", "难过", "痛苦", "悲伤", "心痛", "流泪", "哭泣", "失落", "失望", "忧郁",
            "忧郁", "伤感", "哀伤", "悲情", "心痛", "眼泪", "哭", "痛", "愁", "忧", "郁",
            "丧", "悲哀", "心碎", "绝望", "悲痛", "哀痛", "凄惨", "凄凉", "孤寂", "孤独"
        ],
        EmotionType.HAPPY: [
            "开心", "快乐", "高兴", "欢乐", "喜悦", "兴奋", "愉悦", "幸福", "美好", "美妙",
            "欢快", "愉快", "惊喜", "庆祝", "成功", "胜利", "优秀", "棒", "好", "爱", "喜",
            "笑", "欢乐", "狂欢", "欢庆", "欣喜", "狂喜", "舒畅", "爽快", "美满", "甜蜜"
        ],
        EmotionType.INSPIRATIONAL: [
            "加油", "努力", "奋斗", "拼搏", "坚持", "成功", "突破", "挑战", "战胜", "胜利",
            "梦想", "目标", "未来", "前进", "进步", "成长", "提升", "超越", "不怕", "勇敢",
            "坚强", "毅力", "信念", "希望", "勇气", "决心", "拼搏", "奋发", "进取", "崛起"
        ],
        EmotionType.TENSE: [
            "紧张", "害怕", "恐惧", "恐慌", "焦虑", "担忧", "不安", "危险", "危机", "紧急",
            "可怕", "恐怖", "惊吓", "惊悚", "悬念", "疑团", "神秘", "未知", "黑暗", "夜",
            "惊险", "惊骇", "惊恐", "惊慌", "心慌", "心悸", "忐忑", "惶惑", "惊疑", "惊惧"
        ],
        EmotionType.NEUTRAL: [
            "介绍", "说明", "讲解", "分析", "评价", "讨论", "分享", "记录", "观察", "研究",
            "新闻", "资讯", "知识", "学习", "教育", "科普", "技术", "方法", "步骤", "流程",
            "报告", "数据", "统计", "调查", "研究", "实验", "测试", "验证", "确认", "确定"
        ]
    }
    
    # 否定词列表（用于情感反转）
    NEGATION_WORDS = ["不", "没", "无", "非", "未", "勿", "莫", "休", "别", "甭"]
    
    # 加强词列表（用于情感强度调整）
    INTENSIFIER_WORDS = ["非常", "特别", "极其", "十分", "格外", "异常", "极度", "超级", "超", "很", "太", "真", "实在"]
    
    # 减弱词列表
    WEAKENER_WORDS = ["有点", "稍微", "略微", "稍稍", "稍许", "些许", "一定程度", "一定程度", "相对"]
    
    def __init__(self, config_path: Optional[str] = None):
        """初始化情感分析器"""
        self.config = self._load_config(config_path)
        self._build_keyword_patterns()
        logger.info("增强版情感分析器初始化完成")
    
    def analyze(self, text: str, language: str = "zh") -> EmotionAnalysisResult:
        """
        分析文本情感（多方法融合）
        
        Args:
            text: 文本内容
            language: 语言（目前仅支持中文）
            
        Returns:
            EmotionAnalysisResult: 情感分析结果
        """
        if not text or not isinstance(text, str):
            return self._default_result()
        
        # 1. 预处理文本
        cleaned_text = self._preprocess_text(text)
        
        # 2. 多方法分析
        snow_result = self._analyze_with_snownlp(cleaned_text)
        keyword_result = self._analyze_with_keywords(cleaned_text)
        rule_result = self._analyze_with_rules(cleaned_text)
        pattern_result = self._analyze_with_patterns(cleaned_text)
        
        # 3. 结果融合
        final_result = self._fuse_results(
            snow_result, keyword_result, rule_result, pattern_result, cleaned_text
        )
        
        # 4. 后处理：调整强度和置信度
        final_result = self._postprocess_result(final_result, cleaned_text)
        
        logger.info(f"情感分析完成: 长度={len(text)}, 情感={final_result.emotion_type.value}, "
                   f"强度={final_result.emotion_intensity:.2f}, 置信度={final_result.confidence:.2f}")
        
        return final_result
    
    def get_video_style(self, emotion_type: EmotionType, 
                       intensity: float = 0.5) -> VideoStyleConfig:
        """
        根据情感类型获取视频风格配置
        
        Args:
            emotion_type: 情感类型
            intensity: 情感强度（0-1）
            
        Returns:
            VideoStyleConfig: 视频风格配置
        """
        # 根据强度调整风格参数
        intensity_factor = self._adjust_by_intensity(intensity)
        
        if emotion_type == EmotionType.SAD:
            return VideoStyleConfig(
                name="忧郁深沉风格",
                description="适合悲伤、忧郁情感的视觉风格",
                color_palette=["#2C3E50", "#34495E", "#4A235A", "#1B2631", "#212F3D"],
                color_tone="冷色调",
                saturation=f"{int(30 + intensity_factor * 20)}%饱和度",
                motion_rhythm="缓慢平稳",
                scene_types=["阴雨天", "黄昏", "孤独场景", "安静室内", "落叶", "烛光"],
                transition_style="淡入淡出、溶解",
                filter_effect="暗淡、模糊、低对比",
                font_family="SimHei",
                font_color="#ECF0F1",
                font_size=48 + int(intensity_factor * 8),
                animation_type="淡入淡出、缓慢移动",
                background_type="渐变纯色+粒子效果"
            )
        elif emotion_type == EmotionType.HAPPY:
            return VideoStyleConfig(
                name="欢乐明亮风格",
                description="适合开心、欢乐情感的视觉风格",
                color_palette=["#F1C40F", "#E74C3C", "#E67E22", "#2ECC71", "#3498DB"],
                color_tone="暖色调",
                saturation=f"{int(70 + intensity_factor * 20)}%饱和度",
                motion_rhythm="轻快跳跃",
                scene_types=["阳光", "花朵", "笑脸", "庆祝场景", "户外活动", "气球"],
                transition_style="快速切换、缩放",
                filter_effect="明亮、鲜艳、高对比",
                font_family="STKaiti",
                font_color="#F1C40F",
                font_size=56 + int(intensity_factor * 12),
                animation_type="弹跳、旋转、放大",
                background_type="动态粒子+色彩变换"
            )
        elif emotion_type == EmotionType.INSPIRATIONAL:
            return VideoStyleConfig(
                name="励志激昂风格",
                description="适合激励、振奋情感的视觉风格",
                color_palette=["#F39C12", "#D35400", "#C0392B", "#27AE60", "#2980B9"],
                color_tone="金色红色系",
                saturation=f"{int(80 + intensity_factor * 15)}%饱和度",
                motion_rhythm="有力加速",
                scene_types=["日出", "高山", "奔跑", "攀登", "胜利场景", "旗帜"],
                transition_style="缩放推进、滑动",
                filter_effect="锐利、高对比、光影",
                font_family="STXingkai",
                font_color="#E74C3C",
                font_size=60 + int(intensity_factor * 15),
                animation_type="放大、推进、打字机",
                background_type="动态渐变+光线效果"
            )
        elif emotion_type == EmotionType.TENSE:
            return VideoStyleConfig(
                name="悬疑紧张风格",
                description="适合紧张、悬疑情感的视觉风格",
                color_palette=["#1C2833", "#2C2C2C", "#641E16", "#1B2631", "#0E0E0E"],
                color_tone="暗色调",
                saturation=f"{int(40 + intensity_factor * 20)}%饱和度",
                motion_rhythm="急促不规则",
                scene_types=["夜晚", "阴影", "快速切换", "特写镜头", "迷宫", "迷雾"],
                transition_style="闪切、快速转场、抖动",
                filter_effect="暗角、噪点、胶片感",
                font_family="SimSun",
                font_color="#ECF0F1",
                font_size=44 + int(intensity_factor * 10),
                animation_type="闪烁、抖动、快速出现",
                background_type="动态暗角+噪点效果"
            )
        else:  # NEUTRAL, MIXED, UNKNOWN
            return VideoStyleConfig(
                name="平和专业风格",
                description="适合中性、客观情感的视觉风格",
                color_palette=["#7F8C8D", "#95A5A6", "#BDC3C7", "#ECF0F1", "#D5DBDB"],
                color_tone="自然色调",
                saturation=f"{int(50 + intensity_factor * 20)}%饱和度",
                motion_rhythm="平稳流畅",
                scene_types=["自然风光", "城市街景", "办公场景", "学习环境", "图书馆", "会议室"],
                transition_style="平滑过渡、淡入淡出",
                filter_effect="自然、清晰、轻微锐化",
                font_family="Microsoft YaHei",
                font_color="#2C3E50",
                font_size=50 + int(intensity_factor * 10),
                animation_type="滑入、淡入、匀速移动",
                background_type="简洁渐变+轻微纹理"
            )
    
    def get_bgm_config(self, emotion_type: EmotionType, 
                      intensity: float = 0.5,
                      duration: float = 30.0) -> BGMConfig:
        """
        根据情感类型获取BGM配置
        
        Args:
            emotion_type: 情感类型
            intensity: 情感强度（0-1）
            duration: 视频时长（秒）
            
        Returns:
            BGMConfig: BGM配置
        """
        # 根据强度和时长调整参数
        intensity_factor = self._adjust_by_intensity(intensity)
        duration_factor = self._adjust_by_duration(duration)
        
        if emotion_type == EmotionType.SAD:
            return BGMConfig(
                name="忧伤沉思音乐",
                description="适合悲伤、忧郁情感的背景音乐",
                music_type="钢琴曲、小提琴慢板",
                tempo_bpm=f"{int(60 + intensity_factor * 10)} BPM",
                key_type="小调",
                instruments=["钢琴", "小提琴", "大提琴", "竖琴"],
                volume_level=0.2 + intensity_factor * 0.1,
                fade_in_out=2.0 + duration_factor * 1.0,
                mood_description="忧伤、沉思、怀念、伤感",
                file_path=None  # 实际应用中应指向具体文件
            )
        elif emotion_type == EmotionType.HAPPY:
            return BGMConfig(
                name="欢乐活泼音乐",
                description="适合开心、欢乐情感的背景音乐",
                music_type="流行乐、电子舞曲",
                tempo_bpm=f"{int(120 + intensity_factor * 20)} BPM",
                key_type="大调",
                instruments=["吉他", "鼓", "合成器", "贝斯", "铃铛"],
                volume_level=0.4 + intensity_factor * 0.1,
                fade_in_out=1.5 + duration_factor * 0.5,
                mood_description="欢乐、活泼、兴奋、愉悦",
                file_path=None
            )
        elif emotion_type == EmotionType.INSPIRATIONAL:
            return BGMConfig(
                name="励志激昂音乐",
                description="适合激励、振奋情感的背景音乐",
                music_type="交响乐、摇滚乐",
                tempo_bpm=f"{int(100 + intensity_factor * 20)} BPM",
                key_type="大调",
                instruments=["管弦乐", "电吉他", "鼓", "号角", "合唱"],
                volume_level=0.5 + intensity_factor * 0.1,
                fade_in_out=1.0 + duration_factor * 0.5,
                mood_description="振奋、激昂、充满力量、鼓舞",
                file_path=None
            )
        elif emotion_type == EmotionType.TENSE:
            return BGMConfig(
                name="悬疑紧张音乐",
                description="适合紧张、悬疑情感的背景音乐",
                music_type="悬疑音乐、电子氛围",
                tempo_bpm="不规则",
                key_type="不和谐、小调",
                instruments=["合成器", "打击乐", "电子音效", "环境音"],
                volume_level=0.3 + intensity_factor * 0.1,
                fade_in_out=0.5 + duration_factor * 0.3,
                mood_description="紧张、悬疑、神秘、不安",
                file_path=None
            )
        else:  # NEUTRAL, MIXED, UNKNOWN
            return BGMConfig(
                name="平和轻音乐",
                description="适合中性、客观情感的背景音乐",
                music_type="轻音乐、环境音",
                tempo_bpm=f"{int(80 + intensity_factor * 10)} BPM",
                key_type="混合",
                instruments=["钢琴", "吉他", "自然音效", "风铃"],
                volume_level=0.25 + intensity_factor * 0.05,
                fade_in_out=3.0 + duration_factor * 1.0,
                mood_description="平和、放松、专注、自然",
                file_path=None
            )
    
    def verify_emotion_consistency(self, text_emotion: EmotionType, 
                                  video_style: VideoStyleConfig,
                                  bgm_config: BGMConfig) -> Tuple[bool, str]:
        """
        验证情感一致性，返回结果和详细原因
        
        Args:
            text_emotion: 文案情感
            video_style: 视频风格配置
            bgm_config: BGM配置
            
        Returns:
            Tuple[bool, str]: (是否一致, 原因描述)
        """
        # 提取视频和BGM的情感类型
        video_emotion = self._extract_emotion_from_style_name(video_style.name)
        bgm_emotion = self._extract_emotion_from_style_name(bgm_config.name)
        
        # 检查一致性
        video_match = (video_emotion == text_emotion)
        bgm_match = (bgm_emotion == text_emotion)
        
        if video_match and bgm_match:
            return True, "✅ 情感完全一致：文案、视频、BGM情感匹配"
        elif not video_match and not bgm_match:
            return False, f"❌ 情感完全不匹配：文案({text_emotion.value}) vs 视频({video_emotion.value}) vs BGM({bgm_emotion.value})"
        elif not video_match:
            return False, f"❌ 视频情感不匹配：文案({text_emotion.value}) vs 视频({video_emotion.value})"
        else:  # not bgm_match
            return False, f"❌ BGM情感不匹配：文案({text_emotion.value}) vs BGM({bgm_emotion.value})"
    
    def analyze_emotion_transition(self, text: str, segment_length: int = 50) -> List[EmotionAnalysisResult]:
        """
        分析文本情感变化（适用于长文本）
        
        Args:
            text: 长文本
            segment_length: 分段长度（字符）
            
        Returns:
            List[EmotionAnalysisResult]: 各段情感分析结果
        """
        if len(text) <= segment_length:
            return [self.analyze(text)]
        
        segments = []
        for i in range(0, len(text), segment_length):
            segment = text[i:i + segment_length]
            if len(segment) >= 10:  # 至少10个字符才分析
                segments.append(self.analyze(segment))
        
        return segments
    
    # ========== 私有方法 ==========
    
    def _preprocess_text(self, text: str) -> str:
        """预处理文本"""
        # 移除多余空格和换行
        text = re.sub(r'\s+', ' ', text.strip())
        # 移除特殊字符但保留中文标点
        text = re.sub(r'[^\u4e00-\u9fff\w\s，。！？；：、,.!?;:\-\'"]', '', text)
        return text
    
    def _analyze_with_snownlp(self, text: str) -> Dict:
        """使用SnowNLP分析"""
        try:
            s = SnowNLP(text)
            sentiment_score = s.sentiments  # 0-1，越接近1越正面
            
            # 转换为情感类型和强度
            if sentiment_score < 0.3:
                emotion_type = EmotionType.SAD
                intensity = 1.0 - (sentiment_score / 0.3)
            elif sentiment_score > 0.7:
                emotion_type = EmotionType.HAPPY
                intensity = (sentiment_score - 0.7) / 0.3
            else:
                emotion_type = EmotionType.NEUTRAL
                intensity = 0.5
            
            confidence = abs(sentiment_score - 0.5) * 2
            
            return {
                "emotion_type": emotion_type,
                "intensity": min(intensity, 1.0),
                "confidence": min(confidence, 1.0),
                "score": sentiment_score,
                "method": "snownlp"
            }
        except Exception as e:
            logger.error(f"SnowNLP分析失败: {e}")
            return self._default_analysis_dict()
    
    def _analyze_with_keywords(self, text: str) -> Dict:
        """使用关键词分析"""
        text_lower = text.lower()
        
        emotion_scores = {}
        found_keywords = {}
        
        # 统计每种情感关键词
        for emotion_type, keywords in self.EMOTION_KEYWORDS.items():
            count = 0
            found = []
            for keyword in keywords:
                if keyword in text or keyword in text_lower:
                    count += 1
                    found.append(keyword)
            
            emotion_scores[emotion_type] = count
            found_keywords[emotion_type] = found
        
        # 找出主要情感
        max_score = max(emotion_scores.values())
        if max_score == 0:
            return {
                "emotion_type": EmotionType.NEUTRAL,
                "intensity": 0.5,
                "confidence": 0.3,
                "keywords": [],
                "method": "keywords"
            }
        
        # 可能有多个情感并列
        top_emotions = [e for e, score in emotion_scores.items() if score == max_score]
        
        if len(top_emotions) == 1:
            primary_emotion = top_emotions[0]
        else:
            # 多个并列，优先非中性情感
            non_neutral = [e for e in top_emotions if e != EmotionType.NEUTRAL]
            primary_emotion = non_neutral[0] if non_neutral else EmotionType.NEUTRAL
        
        # 计算强度和置信度
        total_keywords = sum(emotion_scores.values())
        intensity = min(max_score / max(total_keywords, 1) * 2, 1.0)  # 0-1
        confidence = min(max_score / max(len(text) / 10, 1), 1.0)    # 基于文本长度的置信度
        
        return {
            "emotion_type": primary_emotion,
            "intensity": intensity,
            "confidence": confidence,
            "keywords": found_keywords[primary_emotion],
            "method": "keywords"
        }
    
    def _analyze_with_rules(self, text: str) -> Dict:
        """使用规则分析（否定词、加强词等）"""
        # 检查否定词对情感的影响
        has_negation = any(neg_word in text for neg_word in self.NEGATION_WORDS)
        
        # 检查加强词
        intensifier_count = sum(1 for word in self.INTENSIFIER_WORDS if word in text)
        
        # 检查减弱词
        weakener_count = sum(1 for word in self.WEAKENER_WORDS if word in text)
        
        # 根据规则调整
        intensity_adjustment = 1.0
        if has_negation:
            intensity_adjustment *= 0.7  # 否定词降低强度
        
        intensity_adjustment += intensifier_count * 0.15
        intensity_adjustment -= weakener_count * 0.1
        intensity_adjustment = max(0.3, min(intensity_adjustment, 1.5))
        
        return {
            "intensity_adjustment": intensity_adjustment,
            "has_negation": has_negation,
            "intensifier_count": intensifier_count,
            "weakener_count": weakener_count,
            "method": "rules"
        }
    
    def _analyze_with_patterns(self, text: str) -> Dict:
        """使用模式分析（标点、长度等）"""
        # 标点符号分析
        exclamation_count = text.count('!') + text.count('！')
        question_count = text.count('?') + text.count('？')
        ellipsis_count = text.count('...') + text.count('……')
        
        # 文本长度影响
        length_factor = min(len(text) / 100, 1.0)
        
        # 根据模式推断情感
        if exclamation_count > 2:
            emotion_tendency = EmotionType.HAPPY if "开心" in text else EmotionType.INSPIRATIONAL
            intensity_factor = 0.8
        elif question_count > 2:
            emotion_tendency = EmotionType.TENSE
            intensity_factor = 0.7
        elif ellipsis_count > 1:
            emotion_tendency = EmotionType.SAD
            intensity_factor = 0.6
        else:
            emotion_tendency = EmotionType.NEUTRAL
            intensity_factor = 0.5
        
        return {
            "emotion_tendency": emotion_tendency,
            "intensity_factor": intensity_factor * length_factor,
            "exclamation_count": exclamation_count,
            "question_count": question_count,
            "ellipsis_count": ellipsis_count,
            "method": "patterns"
        }
    
    def _fuse_results(self, snow_result: Dict, keyword_result: Dict, 
                     rule_result: Dict, pattern_result: Dict, text: str) -> EmotionAnalysisResult:
        """融合多方法分析结果"""
        
        # 权重分配
        weights = {
            "keywords": 0.4,   # 关键词方法权重最高
            "snownlp": 0.3,    # SnowNLP次之
            "patterns": 0.2,   # 模式分析
            "rules": 0.1       # 规则调整
        }
        
        # 收集所有情感类型和强度
        emotion_candidates = []
        
        # 1. 关键词方法结果
        emotion_candidates.append((
            keyword_result["emotion_type"],
            keyword_result["intensity"] * weights["keywords"],
            keyword_result["confidence"]
        ))
        
        # 2. SnowNLP结果
        emotion_candidates.append((
            snow_result["emotion_type"],
            snow_result["intensity"] * weights["snownlp"],
            snow_result["confidence"]
        ))
        
        # 3. 模式分析结果
        emotion_candidates.append((
            pattern_result["emotion_tendency"],
            pattern_result["intensity_factor"] * weights["patterns"],
            0.6  # 模式分析默认置信度
        ))
        
        # 按强度加权选择主要情感
        emotion_scores = {}
        for emotion, intensity, confidence in emotion_candidates:
            if emotion not in emotion_scores:
                emotion_scores[emotion] = 0
            emotion_scores[emotion] += intensity * confidence
        
        # 选择得分最高的情感
        if emotion_scores:
            primary_emotion = max(emotion_scores.items(), key=lambda x: x[1])[0]
            primary_intensity = emotion_scores[primary_emotion]
        else:
            primary_emotion = EmotionType.NEUTRAL
            primary_intensity = 0.5
        
        # 应用规则调整
        intensity_adjustment = rule_result.get("intensity_adjustment", 1.0)
        adjusted_intensity = min(primary_intensity * intensity_adjustment, 1.0)
        
        # 计算置信度（多种方法的平均）
        confidence = (keyword_result["confidence"] * weights["keywords"] +
                     snow_result["confidence"] * weights["snownlp"] +
                     0.6 * weights["patterns"] +  # 模式分析置信度
                     0.7 * weights["rules"])       # 规则分析置信度
        
        # 收集次要情感
        secondary_emotions = []
        for emotion, score in emotion_scores.items():
            if emotion != primary_emotion and score > 0.2:
                secondary_emotions.append((emotion, min(score, 1.0)))
        
        # 按强度排序次要情感
        secondary_emotions.sort(key=lambda x: x[1], reverse=True)
        
        # 构建情感成分分析
        emotion_breakdown = {}
        total_score = sum(emotion_scores.values())
        if total_score > 0:
            for emotion, score in emotion_scores.items():
                emotion_breakdown[emotion.value] = score / total_score
        
        return EmotionAnalysisResult(
            emotion_type=primary_emotion,
            emotion_intensity=adjusted_intensity,
            confidence=min(confidence, 1.0),
            primary_keywords=keyword_result.get("keywords", []),
            secondary_emotions=secondary_emotions[:3],  # 最多保留3个次要情感
            snow_nlp_score=snow_result.get("score", 0.5),
            analysis_method="融合分析",
            emotion_breakdown=emotion_breakdown
        )
    
    def _postprocess_result(self, result: EmotionAnalysisResult, text: str) -> EmotionAnalysisResult:
        """后处理分析结果"""
        
        # 如果置信度太低，降级为未知情感
        if result.confidence < 0.3:
            result.emotion_type = EmotionType.UNKNOWN
            result.confidence = 0.3
        
        # 如果文本太短，降低置信度
        if len(text) < 10:
            result.confidence *= 0.8
        
        # 确保强度在合理范围内
        result.emotion_intensity = max(0.1, min(result.emotion_intensity, 1.0))
        
        return result
    
    def _adjust_by_intensity(self, intensity: float) -> float:
        """根据情感强度调整参数"""
        # 强度映射到调整因子（0-1）
        return intensity
    
    def _adjust_by_duration(self, duration: float) -> float:
        """根据时长调整参数"""
        # 时长映射到调整因子
        if duration < 15:
            return 0.3  # 短视频
        elif duration < 60:
            return 0.6  # 中等视频
        else:
            return 1.0  # 长视频
    
    def _extract_emotion_from_style_name(self, style_name: str) -> EmotionType:
        """从风格名称提取情感类型"""
        style_to_emotion = {
            "忧郁": EmotionType.SAD,
            "悲伤": EmotionType.SAD,
            "忧伤": EmotionType.SAD,
            "欢乐": EmotionType.HAPPY,
            "开心": EmotionType.HAPPY,
            "快乐": EmotionType.HAPPY,
            "励志": EmotionType.INSPIRATIONAL,
            "激励": EmotionType.INSPIRATIONAL,
            "激昂": EmotionType.INSPIRATIONAL,
            "悬疑": EmotionType.TENSE,
            "紧张": EmotionType.TENSE,
            "平和": EmotionType.NEUTRAL,
            "中性": EmotionType.NEUTRAL,
            "专业": EmotionType.NEUTRAL,
        }
        
        for keyword, emotion in style_to_emotion.items():
            if keyword in style_name:
                return emotion
        
        return EmotionType.NEUTRAL
    
    def _build_keyword_patterns(self):
        """构建关键词模式（用于快速匹配）"""
        self.keyword_patterns = {}
        for emotion, keywords in self.EMOTION_KEYWORDS.items():
            pattern = '|'.join(re.escape(keyword) for keyword in keywords)
            self.keyword_patterns[emotion] = re.compile(pattern)
    
    def _load_config(self, config_path: Optional[str]) -> Dict:
        """加载配置文件"""
        default_config = {
            "min_confidence_threshold": 0.3,
            "max_secondary_emotions": 3,
            "segment_length": 50,
            "intensity_adjustment_range": [0.3, 1.5],
            "enable_debug_logging": False
        }
        
        if config_path:
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except Exception as e:
                logger.warning(f"配置文件加载失败，使用默认配置: {e}")
        
        return default_config
    
    def _default_result(self) -> EmotionAnalysisResult:
        """返回默认结果"""
        return EmotionAnalysisResult(
            emotion_type=EmotionType.NEUTRAL,
            emotion_intensity=0.5,
            confidence=0.5,
            primary_keywords=[],
            secondary_emotions=[],
            snow_nlp_score=0.5,
            analysis_method="default",
            emotion_breakdown={EmotionType.NEUTRAL.value: 1.0}
        )
    
    def _default_analysis_dict(self) -> Dict:
        """返回默认分析字典"""
        return {
            "emotion_type": EmotionType.NEUTRAL,
            "intensity": 0.5,
            "confidence": 0.3,
            "score": 0.5,
            "method": "error"
        }


# 单元测试
if __name__ == "__main__":
    # 创建测试实例
    analyzer = EnhancedEmotionAnalyzer()
    
    # 测试案例
    test_cases = [
        ("今天真的好伤心，失去了最爱的人，眼泪止不住地流，感觉世界都灰暗了。", EmotionType.SAD),
        ("太开心了！我中了大奖！今晚要开派对庆祝，我们一起唱歌跳舞！", EmotionType.HAPPY),
        ("不要放弃！每一次失败都是成长的机会。坚持下去，胜利就在前方！", EmotionType.INSPIRATIONAL),
        ("心跳加速，手心出汗，马上就要公布面试结果了，好紧张啊！", EmotionType.TENSE),
        ("人工智能技术的发展现状分析：从机器学习到深度学习的技术演进。", EmotionType.NEUTRAL),
        ("今天心情复杂，既开心又有点担忧，不知道未来会怎样。", EmotionType.MIXED),
    ]
    
    print("=" * 80)
    print("增强版情感分析器测试")
    print("=" * 80)
    
    for text, expected_emotion in test_cases:
        print(f"\n文案: {text[:50]}...")
        print(f"预期情感: {expected_emotion.value}")
        
        result = analyzer.analyze(text)
        
        print(f"分析结果: {result.emotion_type.value}")
        print(f"强度: {result.emotion_intensity:.2f}, 置信度: {result.confidence:.2f}")
        print(f"关键词: {result.primary_keywords}")
        print(f"情感成分: {result.emotion_breakdown}")
        
        if result.emotion_type == expected_emotion:
            print("✅ 情感匹配正确")
        else:
            print("❌ 情感匹配不正确")
        
        # 测试视频风格
        video_style = analyzer.get_video_style(result.emotion_type, result.emotion_intensity)
        print(f"视频风格: {video_style.name}")
        print(f"颜色基调: {video_style.color_tone}, 运动节奏: {video_style.motion_rhythm}")
        
        # 测试BGM配置
        bgm_config = analyzer.get_bgm_config(result.emotion_type, result.emotion_intensity)
        print(f"BGM配置: {bgm_config.name}")
        print(f"音乐类型: {bgm_config.music_type}, 节奏: {bgm_config.tempo_bpm}")
        
        # 测试一致性验证
        consistency, reason = analyzer.verify_emotion_consistency(
            result.emotion_type, video_style, bgm_config
        )
        print(f"一致性验证: {reason}")
        
        print("-" * 60)
    
    print("\n✅ 增强版情感分析器测试完成")