#!/usr/bin/env python3
"""
情感分析改进测试 - 重点解决悲伤文案识别问题
"""
import sys
sys.path.insert(0, "src")

import re
from snownlp import SnowNLP
from typing import Dict, List
from dataclasses import dataclass


@dataclass
class SimpleEmotionResult:
    emotion_type: str
    intensity: float
    confidence: float
    keywords: List[str]
    method: str


class ImprovedEmotionAnalyzer:
    """改进版情感分析器 - 专门优化中文情感识别"""
    
    # 加强版关键词词典
    SAD_KEYWORDS = [
        "伤心", "难过", "痛苦", "悲伤", "心痛", "流泪", "哭泣", "失落", "失望", "忧郁",
        "忧郁", "伤感", "哀伤", "悲情", "眼泪", "哭", "痛", "愁", "忧", "郁",
        "丧", "悲哀", "心碎", "绝望", "悲痛", "哀痛", "凄惨", "凄凉", "孤寂", "孤独",
        "沉重", "难受", "心酸", "心累", "心碎", "无助", "无奈", "心塞", "憋屈", "委屈"
    ]
    
    HAPPY_KEYWORDS = [
        "开心", "快乐", "高兴", "欢乐", "喜悦", "兴奋", "愉悦", "幸福", "美好", "美妙",
        "欢快", "愉快", "惊喜", "庆祝", "成功", "胜利", "优秀", "棒", "好", "爱", "喜",
        "笑", "欢乐", "狂欢", "欢庆", "欣喜", "狂喜", "舒畅", "爽快", "美满", "甜蜜",
        "精彩", "完美", "出色", "优秀", "美好", "愉快", "舒畅", "舒服", "爽", "棒极了"
    ]
    
    INSPIRATIONAL_KEYWORDS = [
        "加油", "努力", "奋斗", "拼搏", "坚持", "成功", "突破", "挑战", "战胜", "胜利",
        "梦想", "目标", "未来", "前进", "进步", "成长", "提升", "超越", "不怕", "勇敢",
        "坚强", "毅力", "信念", "希望", "决心", "拼搏", "奋发", "进取", "崛起", "奋斗",
        "努力", "向上", "正能量", "励志", "鼓舞", "激励", "鞭策", "打气", "鼓劲", "加油"
    ]
    
    TENSE_KEYWORDS = [
        "紧张", "害怕", "恐惧", "恐慌", "焦虑", "担忧", "不安", "危险", "危机", "紧急",
        "可怕", "恐怖", "惊吓", "惊悚", "悬念", "疑团", "神秘", "未知", "黑暗", "夜",
        "惊险", "惊骇", "惊恐", "惊慌", "心慌", "心悸", "忐忑", "惶惑", "惊疑", "惊惧",
        "担心", "忧虑", "害怕", "恐惧", "恐慌", "惊惶", "惊愕", "震惊", "惊吓", "惊慌"
    ]
    
    # 否定词
    NEGATION_WORDS = ["不", "没", "无", "非", "未", "勿", "莫", "休", "别", "甭", "未", "没有"]
    
    def __init__(self):
        print("改进版情感分析器初始化完成")
    
    def analyze(self, text: str) -> SimpleEmotionResult:
        """改进的情感分析方法"""
        if not text or not isinstance(text, str):
            return self._default_result()
        
        # 1. 关键词分析（优先）
        keyword_result = self._keyword_analysis(text)
        
        # 2. SnowNLP分析
        snow_result = self._snownlp_analysis(text)
        
        # 3. 规则分析（否定词、加强词等）
        rule_result = self._rule_analysis(text)
        
        # 4. 融合结果
        final_result = self._fuse_results(text, keyword_result, snow_result, rule_result)
        
        print(f"分析结果: 文本={text[:30]}..., 情感={final_result.emotion_type}, "
              f"强度={final_result.intensity:.2f}, 置信度={final_result.confidence:.2f}")
        
        return final_result
    
    def _keyword_analysis(self, text: str) -> Dict:
        """关键词分析 - 加强版"""
        text_lower = text.lower()
        
        # 统计每种情感关键词出现的次数
        sad_count = sum(1 for word in self.SAD_KEYWORDS if word in text or word in text_lower)
        happy_count = sum(1 for word in self.HAPPY_KEYWORDS if word in text or word in text_lower)
        insp_count = sum(1 for word in self.INSPIRATIONAL_KEYWORDS if word in text or word in text_lower)
        tense_count = sum(1 for word in self.TENSE_KEYWORDS if word in text or word in text_lower)
        
        # 找出出现的关键词
        sad_words = [word for word in self.SAD_KEYWORDS if word in text or word in text_lower]
        happy_words = [word for word in self.HAPPY_KEYWORDS if word in text or word in text_lower]
        insp_words = [word for word in self.INSPIRATIONAL_KEYWORDS if word in text or word in text_lower]
        tense_words = [word for word in self.TENSE_KEYWORDS if word in text or word in text_lower]
        
        counts = {
            "悲伤": sad_count,
            "开心": happy_count,
            "激励": insp_count,
            "紧张": tense_count
        }
        
        max_count = max(counts.values())
        
        if max_count == 0:
            return {
                "emotion": "中性",
                "confidence": 0.3,
                "keywords": [],
                "counts": counts
            }
        
        # 找到主要情感
        if max_count == sad_count:
            primary = "悲伤"
            keywords = sad_words
        elif max_count == happy_count:
            primary = "开心"
            keywords = happy_words
        elif max_count == insp_count:
            primary = "激励"
            keywords = insp_words
        else:
            primary = "紧张"
            keywords = tense_words
        
        # 计算置信度
        total_words = len(text) / 5  # 每5个字考虑一个关键词
        confidence = min(max_count / max(total_words, 1), 1.0)
        
        return {
            "emotion": primary,
            "confidence": confidence * 0.8,  # 关键词分析置信度权重
            "keywords": keywords,
            "counts": counts
        }
    
    def _snownlp_analysis(self, text: str) -> Dict:
        """SnowNLP分析 - 改进版"""
        try:
            s = SnowNLP(text)
            sentiment_score = s.sentiments  # 0-1，越接近1越正面
            
            # 更精细的映射
            if sentiment_score < 0.2:
                emotion = "悲伤"
                intensity = 1.0 - sentiment_score * 2  # 0.6-1.0
            elif sentiment_score < 0.4:
                emotion = "悲伤"
                intensity = 0.8 - (sentiment_score - 0.2) * 2  # 0.6-0.8
            elif sentiment_score < 0.6:
                emotion = "中性"
                intensity = 0.5
            elif sentiment_score < 0.8:
                emotion = "开心"
                intensity = 0.4 + (sentiment_score - 0.6) * 2  # 0.4-0.8
            else:
                emotion = "开心"
                intensity = 0.6 + (sentiment_score - 0.8) * 2  # 0.6-1.0
            
            # SnowNLP置信度
            confidence = abs(sentiment_score - 0.5) * 2  # 0-1
            
            return {
                "emotion": emotion,
                "intensity": intensity,
                "confidence": confidence * 0.7,  # SnowNLP置信度权重
                "score": sentiment_score
            }
            
        except Exception as e:
            print(f"SnowNLP分析失败: {e}")
            return {
                "emotion": "中性",
                "intensity": 0.5,
                "confidence": 0.3,
                "score": 0.5
            }
    
    def _rule_analysis(self, text: str) -> Dict:
        """规则分析 - 检查否定词、标点等"""
        # 检查否定词
        has_negation = any(neg_word in text for neg_word in self.NEGATION_WORDS)
        
        # 标点符号分析
        exclamation_count = text.count('!') + text.count('！')
        question_count = text.count('?') + text.count('？')
        ellipsis_count = text.count('...') + text.count('……')
        
        # 情绪词强度调节
        intensity_adjustment = 1.0
        
        if has_negation:
            # 否定词可能反转情感
            intensity_adjustment *= 0.7
        
        if exclamation_count > 2:
            # 感叹号多，情感强烈
            intensity_adjustment *= 1.2
        
        if question_count > 2:
            # 疑问句多，可能表达不确定或紧张
            intensity_adjustment *= 0.9
        
        if ellipsis_count > 1:
            # 省略号多，可能表达犹豫、沉思
            intensity_adjustment *= 0.8
        
        return {
            "has_negation": has_negation,
            "exclamation_count": exclamation_count,
            "question_count": question_count,
            "ellipsis_count": ellipsis_count,
            "intensity_adjustment": max(0.3, min(intensity_adjustment, 1.5))
        }
    
    def _fuse_results(self, text: str, keyword_result: Dict, snow_result: Dict, rule_result: Dict) -> SimpleEmotionResult:
        """融合多种分析结果"""
        
        # 如果关键词分析置信度高，优先使用
        if keyword_result["confidence"] > 0.6:
            primary_emotion = keyword_result["emotion"]
            confidence = keyword_result["confidence"]
            
            # 结合SnowNLP结果
            if snow_result["confidence"] > 0.5 and snow_result["emotion"] == primary_emotion:
                confidence = (confidence + snow_result["confidence"]) / 2
                intensity = (snow_result["intensity"] + 0.7) / 2  # 关键词强度假设为0.7
            else:
                intensity = 0.7
                
            keywords = keyword_result["keywords"]
            
        # 否则使用SnowNLP结果
        elif snow_result["confidence"] > 0.4:
            primary_emotion = snow_result["emotion"]
            confidence = snow_result["confidence"]
            intensity = snow_result["intensity"]
            keywords = keyword_result["keywords"][:3]  # 取前3个关键词
            
        # 否则使用关键词结果（即使置信度低）
        else:
            primary_emotion = keyword_result["emotion"]
            confidence = keyword_result["confidence"]
            intensity = 0.6
            keywords = keyword_result["keywords"]
        
        # 应用规则调整
        intensity *= rule_result["intensity_adjustment"]
        intensity = max(0.1, min(intensity, 1.0))
        
        # 特殊规则：如果文本中有明显的悲伤关键词但SnowNLP认为是开心，修正为悲伤
        sad_count = keyword_result["counts"]["悲伤"]
        happy_count = keyword_result["counts"]["开心"]
        
        if sad_count >= 2 and primary_emotion == "开心" and snow_result.get("score", 0.5) < 0.6:
            print(f"  特殊规则：{sad_count}个悲伤关键词，修正情感为悲伤")
            primary_emotion = "悲伤"
            intensity = max(0.7, intensity)
            confidence = max(confidence, 0.6)
        
        # 检查是否为混合情感
        emotion_counts = keyword_result["counts"]
        max_count = max(emotion_counts.values())
        total_emotions = sum(emotion_counts.values())
        
        if total_emotions > 0:
            diversity = len([c for c in emotion_counts.values() if c > 0])
            if diversity >= 2 and max_count / total_emotions < 0.7:
                # 多种情感混合
                if confidence > 0.6:
                    # 保持主要情感，但降低置信度
                    confidence *= 0.8
                else:
                    # 置信度低，标记为混合
                    primary_emotion = "混合"
        
        return SimpleEmotionResult(
            emotion_type=primary_emotion,
            intensity=intensity,
            confidence=confidence,
            keywords=keywords,
            method="融合分析"
        )
    
    def _default_result(self) -> SimpleEmotionResult:
        """返回默认结果"""
        return SimpleEmotionResult(
            emotion_type="中性",
            intensity=0.5,
            confidence=0.3,
            keywords=[],
            method="默认"
        )


def test_specific_cases():
    """测试特定案例"""
    print("=" * 80)
    print("特定案例测试")
    print("=" * 80)
    
    analyzer = ImprovedEmotionAnalyzer()
    
    # 重点测试悲伤文案
    sad_cases = [
        ("今天真的很难过，失去了最重要的人。眼泪止不住地流，感觉整个世界都失去了色彩。", "悲伤"),
        ("心里好难受，感觉自己好失败，一切都没有意义了。", "悲伤"),
        ("失恋了，心情沉重，感觉心都碎了。", "悲伤"),
        ("悲伤的夜晚，孤独的我，想起了过去的点点滴滴。", "悲伤"),
        ("眼泪不停地流，心痛得无法呼吸。", "悲伤"),
    ]
    
    happy_cases = [
        ("太开心了！我通过了重要考试！今晚要开派对庆祝！", "开心"),
        ("好消息！我中奖了！真的太高兴了！", "开心"),
        ("今天是个好日子，心情特别愉快！", "开心"),
        ("和朋友一起玩得太开心了，笑声不断！", "开心"),
        ("成功的喜悦让我感到无比幸福！", "开心"),
    ]
    
    insp_cases = [
        ("不要放弃！坚持下去，胜利就在前方！", "激励"),
        ("加油！努力奋斗，实现自己的梦想！", "激励"),
        ("每一次挑战都是成长的机会，勇敢面对！", "激励"),
        ("相信自己，你可以做到！", "激励"),
        ("永不言败，坚持就是胜利！", "激励"),
    ]
    
    tense_cases = [
        ("心跳加速，手心出汗，马上就要公布结果了。", "紧张"),
        ("好紧张啊，感觉心都要跳出来了！", "紧张"),
        ("面对未知的挑战，我感到非常紧张。", "紧张"),
        ("紧张得睡不着觉，一直在想明天的面试。", "紧张"),
        ("恐惧让我无法呼吸，好害怕。", "紧张"),
    ]
    
    neutral_cases = [
        ("人工智能技术的发展现状分析报告。", "中性"),
        ("今天气温20度，天气晴朗，适合出行。", "中性"),
        ("这个问题的解决方案包括三个步骤。", "中性"),
        ("根据统计数据，我们可以得出以下结论。", "中性"),
        ("本报告将对相关技术进行详细分析。", "中性"),
    ]
    
    all_cases = sad_cases + happy_cases + insp_cases + tense_cases + neutral_cases
    
    print(f"总测试案例数: {len(all_cases)}")
    
    passed = 0
    by_emotion = {}
    
    for text, expected in all_cases:
        result = analyzer.analyze(text)
        
        emotion = expected
        if emotion not in by_emotion:
            by_emotion[emotion] = {"total": 0, "correct": 0}
        
        by_emotion[emotion]["total"] += 1
        
        if result.emotion_type == expected:
            status = "✅"
            by_emotion[emotion]["correct"] += 1
            passed += 1
        else:
            status = "❌"
        
        if result.emotion_type != expected:
            print(f"{status} 文案: {text[:30]}...")
            print(f"  预期: {expected}, 实际: {result.emotion_type}, 强度: {result.intensity:.2f}")
            print(f"  关键词: {result.keywords}")
    
    print(f"\n{'='*80}")
    print("测试结果统计:")
    print(f"{'='*80}")
    
    for emotion, stats in by_emotion.items():
        if stats["total"] > 0:
            accuracy = stats["correct"] / stats["total"] * 100
            print(f"{emotion}: {accuracy:.1f}% ({stats['correct']}/{stats['total']})")
    
    total_accuracy = passed / len(all_cases) * 100
    print(f"\n总准确率: {total_accuracy:.1f}% ({passed}/{len(all_cases)})")
    
    # 重点检查悲伤文案识别
    if "悲伤" in by_emotion:
        sad_accuracy = by_emotion["悲伤"]["correct"] / by_emotion["悲伤"]["total"] * 100
        print(f"\n悲伤文案识别准确率: {sad_accuracy:.1f}%")
        
        if sad_accuracy < 80:
            print("⚠️ 悲伤文案识别准确率需要提高")
            print("建议:")
            print("1. 增加更多悲伤相关关键词")
            print("2. 调整SnowNLP权重")
            print("3. 添加特殊规则处理")
    
    return total_accuracy >= 80


def main():
    """主测试"""
    print("改进版情感分析器测试")
    print("重点解决悲伤文案识别问题")
    print("=" * 100)
    
    success = test_specific_cases()
    
    if success:
        print("\n🎉 改进版情感分析器测试通过！")
        print("\n✅ 主要改进:")
        print("1. 加强关键词词典，特别是悲伤相关词汇")
        print("2. 改进SnowNLP情感映射规则")
        print("3. 添加特殊规则：悲伤关键词修正")
        print("4. 多方法融合，置信度控制")
        print("5. 情感强度动态调整")
        return 0
    else:
        print("\n⚠️ 改进版情感分析器需要进一步优化")
        print("\n建议:")
        print("1. 使用更精确的情感分类模型")
        print("2. 考虑上下文和句式分析")
        print("3. 增加情感词典覆盖率")
        print("4. 使用深度学习模型进行情感分析")
        return 1


if __name__ == "__main__":
    sys.exit(main())