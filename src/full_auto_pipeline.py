"""全自动化流水线 - 从抖音链接到多平台发布的完整流程"""

import os
import sys
import json
import time
import tempfile
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List, Tuple

from loguru import logger

# 导入核心模块
from .material_hunter.script_extractor import ScriptExtractor
from .material_hunter.douyin_parser import DouyinParser
from .common.llm_client_simple import get_simple_llm_client
from .video_generator.moviepy_editor import MoviePyEditor, create_video_with_subtitles
from .publisher.social_media_publisher import SocialMediaPublisher


class FullAutoPipeline:
    """全自动化流水线 - 一站式视频创作和发布系统"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化全自动流水线
        
        Args:
            config: 配置字典
        """
        self.config = config or {}
        
        # 初始化各个模块
        self.llm = get_simple_llm_client()
        
        # 创建临时工作目录
        self.work_dir = Path(tempfile.mkdtemp(prefix="koubo_full_auto_"))
        logger.info(f"工作目录: {self.work_dir}")
        
        # 子目录
        self.input_dir = self.work_dir / "input"
        self.output_dir = self.work_dir / "output"
        self.cache_dir = self.work_dir / "cache"
        
        for dir_path in [self.input_dir, self.output_dir, self.cache_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        logger.success("全自动化流水线初始化完成")
    
    def run_from_douyin_url(
        self,
        douyin_url: str,
        target_platforms: List[str] = None,
        style: str = "viral",
        video_style: str = "modern",
        auto_publish: bool = False
    ) -> Dict[str, Any]:
        """
        从抖音链接开始的全自动流程
        
        Args:
            douyin_url: 抖音链接
            target_platforms: 目标发布平台
            style: 文案风格 (viral, professional, casual, humorous)
            video_style: 视频风格 (modern, minimal, energetic, cinematic)
            auto_publish: 是否尝试自动发布
            
        Returns:
            完整执行结果
        """
        # 记录开始时间
        start_time = time.time()
        
        result = {
            "status": "started",
            "timestamp": datetime.now().isoformat(),
            "input_url": douyin_url,
            "work_dir": str(self.work_dir),
            "steps": {}
        }
        
        try:
            # ==================== 步骤1: 抖音链接解析 ====================
            logger.info("=" * 50)
            logger.info("步骤1/6: 抖音链接解析")
            logger.info("=" * 50)
            
            step1_result = self._step1_parse_douyin_url(douyin_url)
            result["steps"]["parse_douyin"] = step1_result
            
            if not step1_result.get("success"):
                result["status"] = "failed"
                result["error"] = step1_result.get("error")
                logger.error("抖音链接解析失败，流程终止")
                return result
            
            # ==================== 步骤2: 视频下载 ====================
            logger.info("=" * 50)
            logger.info("步骤2/6: 视频下载")
            logger.info("=" * 50)
            
            video_id = step1_result["video_id"]
            step2_result = self._step2_download_video(video_id, step1_result["metadata"])
            result["steps"]["download_video"] = step2_result
            
            if not step2_result.get("success"):
                result["status"] = "failed"
                result["error"] = step2_result.get("error")
                logger.error("视频下载失败，流程终止")
                return result
            
            # ==================== 步骤3: 文案提取和优化 ====================
            logger.info("=" * 50)
            logger.info("步骤3/6: 文案提取和优化")
            logger.info("=" * 50)
            
            video_path = step2_result["video_path"]
            step3_result = self._step3_extract_and_optimize_script(video_path, style)
            result["steps"]["extract_script"] = step3_result
            
            if not step3_result.get("success"):
                result["status"] = "failed"
                result["error"] = step3_result.get("error")
                logger.error("文案提取失败，流程终止")
                return result
            
            # ==================== 步骤4: 生成口播音频 ====================
            logger.info("=" * 50)
            logger.info("步骤4/6: 生成口播音频")
            logger.info("=" * 50)
            
            optimized_text = step3_result["optimized_text"]
            step4_result = self._step4_generate_audio(optimized_text)
            result["steps"]["generate_audio"] = step4_result
            
            if not step4_result.get("success"):
                result["status"] = "failed"
                result["error"] = step4_result.get("error")
                logger.error("音频生成失败，流程终止")
                return result
            
            # ==================== 步骤5: 视频制作 ====================
            logger.info("=" * 50)
            logger.info("步骤5/6: 视频制作")
            logger.info("=" * 50)
            
            audio_path = step4_result["audio_path"]
            step5_result = self._step5_create_video(audio_path, optimized_text, video_style)
            result["steps"]["create_video"] = step5_result
            
            if not step5_result.get("success"):
                result["status"] = "failed"
                result["error"] = step5_result.get("error")
                logger.error("视频制作失败，流程终止")
                return result
            
            # ==================== 步骤6: 发布准备 ====================
            logger.info("=" * 50)
            logger.info("步骤6/6: 发布准备")
            logger.info("=" * 50)
            
            final_video_path = step5_result["final_video_path"]
            title = self._generate_video_title(optimized_text)
            description = self._generate_video_description(optimized_text)
            
            target_platforms = target_platforms or ["douyin", "bilibili", "xiaohongshu"]
            
            step6_result = self._step6_prepare_publish(
                final_video_path,
                title,
                description,
                target_platforms,
                auto_publish
            )
            result["steps"]["prepare_publish"] = step6_result
            
            # 计算总耗时
            total_time = time.time() - start_time
            
            result.update({
                "status": "completed",
                "total_time_seconds": total_time,
                "total_time_formatted": self._format_time(total_time),
                "final_outputs": {
                    "original_video": step2_result["video_path"],
                    "optimized_script": step3_result["optimized_text"],
                    "audio_file": step4_result["audio_path"],
                    "final_video": step5_result["final_video_path"],
                    "publish_package": step6_result.get("package_dir")
                }
            })
            
            logger.success(f"🎉 全自动化流程完成！总耗时: {self._format_time(total_time)}")
            
            # 生成执行报告
            self._generate_execution_report(result)
            
            return result
            
        except Exception as e:
            logger.error(f"全自动化流程执行失败: {e}")
            result.update({
                "status": "failed",
                "error": str(e),
                "total_time_seconds": time.time() - start_time
            })
            return result
    
    def _step1_parse_douyin_url(self, douyin_url: str) -> Dict[str, Any]:
        """步骤1: 解析抖音链接"""
        try:
            parser = DouyinParser()
            result = parser.parse_url(douyin_url)
            
            if result["success"]:
                logger.success(f"抖音链接解析成功: {result['video_id']}")
                logger.info(f"视频标题: {result['metadata']['title'][:100]}...")
                logger.info(f"作者: {result['metadata']['author']['nickname']}")
                logger.info(f"点赞数: {result['metadata']['statistics']['likes']}")
            
            return result
            
        except Exception as e:
            logger.error(f"抖音链接解析失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "url": douyin_url
            }
    
    def _step2_download_video(self, video_id: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """步骤2: 下载视频"""
        try:
            parser = DouyinParser()
            
            # 生成输出文件名
            safe_title = self._sanitize_filename(metadata["title"])
            if not safe_title:
                safe_title = f"douyin_{video_id}"
            
            output_path = self.input_dir / f"{safe_title}.mp4"
            
            result = parser.download_video(video_id, str(output_path))
            
            if result["success"]:
                logger.success(f"视频下载成功: {output_path}")
                logger.info(f"文件大小: {result.get('file_size', 0) // 1024 // 1024}MB")
                logger.info(f"视频时长: {result.get('duration', 0)}秒")
            
            return result
            
        except Exception as e:
            logger.error(f"视频下载失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "video_id": video_id
            }
    
    def _step3_extract_and_optimize_script(self, video_path: str, style: str) -> Dict[str, Any]:
        """步骤3: 提取和优化文案"""
        try:
            # 初始化文案提取器
            extractor = ScriptExtractor(
                download_tool="direct",
                whisper_service="local"  # 使用本地Whisper
            )
            
            # 提取文案
            extract_result = extractor.extract_from_url(f"file://{video_path}")
            
            if not extract_result["success"]:
                # 如果语音识别失败，尝试从元数据获取描述
                logger.warning("语音识别失败，使用视频标题作为文案")
                video_file = Path(video_path)
                title = video_file.stem.replace('_', ' ')
                
                extract_result = {
                    "success": True,
                    "optimized_text": title,
                    "original_text": title
                }
            
            # 获取优化后的文案
            optimized_text = extract_result.get("optimized_text", "")
            
            if not optimized_text or len(optimized_text) < 20:
                # 文案太短，进行增强
                enhanced_text = self._enhance_short_text(optimized_text, style)
                extract_result["enhanced_text"] = enhanced_text
                optimized_text = enhanced_text
            
            # 进一步优化文案风格
            final_text = self._optimize_script_style(optimized_text, style)
            
            result = {
                "success": True,
                "original_text": extract_result.get("original_text", ""),
                "optimized_text": final_text,
                "text_length": len(final_text),
                "video_path": video_path
            }
            
            logger.success(f"文案优化完成: {len(final_text)}字符")
            logger.debug(f"优化后文案: {final_text[:200]}...")
            
            return result
            
        except Exception as e:
            logger.error(f"文案提取优化失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "video_path": video_path
            }
    
    def _step4_generate_audio(self, text: str) -> Dict[str, Any]:
        """步骤4: 生成口播音频"""
        try:
            # 创建音频输出路径
            audio_filename = f"audio_{hash(text) & 0xffffffff}.mp3"
            audio_path = self.output_dir / audio_filename
            
            # 简化音频生成（使用现有TTS客户端）
            # 这里假设已经有了TTSClient模块
            try:
                from .audio_processor.tts_client import TTSClient
                tts_client = TTSClient()
                
                success = tts_client.synthesize(
                    text,
                    str(audio_path),
                    voice="zh-CN-XiaoxiaoNeural"  # 中文女声
                )
                
                if success:
                    logger.success(f"音频生成成功: {audio_path}")
                    return {
                        "success": True,
                        "audio_path": str(audio_path),
                        "text_length": len(text)
                    }
                else:
                    logger.warning("TTS生成失败，使用备用方案")
                    
            except ImportError:
                logger.warning("TTS客户端未找到，使用备用方案")
            
            # 备用方案：保存文本文件
            backup_path = audio_path.with_suffix(".txt")
            backup_path.write_text(text, encoding="utf-8")
            
            logger.warning(f"TTS不可用，保存文本到: {backup_path}")
            
            return {
                "success": True,
                "audio_path": str(backup_path),
                "text_length": len(text),
                "warning": "使用文本文件代替音频（TTS不可用）"
            }
            
        except Exception as e:
            logger.error(f"音频生成失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "text": text[:100]
            }
    
    def _step5_create_video(
        self,
        audio_path: str,
        text: str,
        video_style: str = "modern"
    ) -> Dict[str, Any]:
        """步骤5: 视频制作"""
        try:
            # 初始化视频编辑器
            editor = MoviePyEditor()
            
            # 根据风格选择配置
            style_configs = {
                "modern": {
                    "background_type": "color",
                    "bg_color": (25, 25, 35),
                    "font_color": "white",
                    "bg_color_subtitle": "black",
                    "bg_opacity": 0.7
                },
                "minimal": {
                    "background_type": "color",
                    "bg_color": (255, 255, 255),
                    "font_color": "black",
                    "bg_color_subtitle": None,
                    "bg_opacity": 0
                },
                "energetic": {
                    "background_type": "video",
                    "bg_color": (40, 40, 50),
                    "font_color": "yellow",
                    "bg_color_subtitle": "#FF5722",
                    "bg_opacity": 0.6
                },
                "cinematic": {
                    "background_type": "image",
                    "bg_color": (10, 10, 20),
                    "font_color": "white",
                    "bg_color_subtitle": "black",
                    "bg_opacity": 0.8
                }
            }
            
            config = style_configs.get(video_style, style_configs["modern"])
            
            # 生成视频文件名
            video_filename = f"final_video_{int(time.time())}.mp4"
            video_path = self.output_dir / video_filename
            
            # 创建视频
            result = create_video_with_subtitles(
                audio_path=audio_path,
                text=text,
                output_path=str(video_path),
                add_bgm=True,
                video_options={
                    "background_type": config["background_type"],
                    "bg_color": config["bg_color"],
                    "resolution": (1080, 1920)  # 竖屏1080x1920
                },
                subtitle_options={
                    "font_color": config["font_color"],
                    "bg_color": config["bg_color_subtitle"],
                    "bg_opacity": config["bg_opacity"],
                    "position": "bottom",
                    "font_size": 60
                },
                bgm_options={
                    "volume": 0.2,
                    "fade_duration": 1.5
                }
            )
            
            if result["success"]:
                logger.success(f"视频制作完成: {video_path}")
                
                # 获取视频信息
                try:
                    from moviepy.editor import VideoFileClip
                    video_clip = VideoFileClip(str(video_path))
                    duration = video_clip.duration
                    video_clip.close()
                except:
                    duration = 0
                
                return {
                    "success": True,
                    "final_video_path": str(video_path),
                    "duration": duration,
                    "resolution": "1080x1920",
                    "style": video_style
                }
            else:
                logger.error(f"视频制作失败: {result.get('error')}")
                return result
            
        except Exception as e:
            logger.error(f"视频制作失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "audio_path": audio_path
            }
    
    def _step6_prepare_publish(
        self,
        video_path: str,
        title: str,
        description: str,
        platforms: List[str],
        auto_publish: bool = False
    ) -> Dict[str, Any]:
        """步骤6: 发布准备"""
        try:
            # 生成标签
            tags = self._generate_tags(title, description)
            
            # 初始化发布器
            publisher = SocialMediaPublisher(headless=True)
            
            # 准备发布包
            result = publisher.prepare_publish_package(
                video_path=video_path,
                title=title,
                description=description,
                tags=tags,
                platforms=platforms,
                output_dir=self.output_dir / "publish_package"
            )
            
            if result["success"]:
                logger.success(f"发布包准备完成: {result['package_dir']}")
                logger.info(f"支持平台: {', '.join(result['platforms'])}")
                
                # 如果需要自动发布
                if auto_publish:
                    logger.warning("⚠️ 自动发布功能受限，建议手动操作")
                    
                    # 这里可以添加自动发布逻辑
                    # 注意：各大平台API限制严格，自动发布风险高
                
                return result
            else:
                logger.error(f"发布包准备失败: {result.get('error')}")
                return result
            
        except Exception as e:
            logger.error(f"发布准备失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "video_path": video_path
            }
    
    def _enhance_short_text(self, text: str, style: str) -> str:
        """增强过短的文案"""
        if len(text) > 50:
            return text
        
        prompts = {
            "viral": f"将以下简短内容扩展为吸引人的短视频文案（适合抖音风格）：{text}",
            "professional": f"将以下内容扩展为专业的知识分享文案：{text}",
            "casual": f"将以下内容扩展为轻松的口播文案：{text}",
            "humorous": f"将以下内容扩展为幽默有趣的短视频文案：{text}"
        }
        
        prompt = prompts.get(style, prompts["viral"])
        
        try:
            enhanced_text = self.llm.chat_simple(prompt)
            return enhanced_text[:500]  # 限制长度
        except:
            # LLM失败时返回原始文本
            return text
    
    def _optimize_script_style(self, text: str, style: str) -> str:
        """根据风格优化文案"""
        if len(text) < 100:
            return text
        
        style_prompts = {
            "viral": f"优化以下文案，使其更符合短视频爆款风格，更有吸引力：\n\n{text}",
            "professional": f"优化以下文案，使其更专业、更有知识性：\n\n{text}",
            "casual": f"优化以下文案，使其更口语化、更自然：\n\n{text}",
            "humorous": f"优化以下文案，添加幽默元素，使其更有趣：\n\n{text}"
        }
        
        prompt = style_prompts.get(style, style_prompts["viral"])
        
        try:
            optimized_text = self.llm.chat_simple(prompt)
            return optimized_text or text
        except:
            return text
    
    def _generate_video_title(self, text: str) -> str:
        """生成视频标题"""
        # 提取文本前50个字符作为标题基础
        base_title = text[:50].strip()
        
        # 如果文本太短，直接返回
        if len(base_title) < 10:
            return "AI生成的口播视频"
        
        # 尝试使用LLM生成更好的标题
        try:
            prompt = f"为以下文案生成一个吸引人的短视频标题（20字以内）：\n\n{text[:200]}"
            title = self.llm.chat_simple(prompt)
            
            # 清理标题
            title = title.strip().strip('"').strip("'")
            if title and len(title) > 5:
                return title[:50]
        except:
            pass
        
        return base_title
    
    def _generate_video_description(self, text: str) -> str:
        """生成视频描述"""
        # 使用完整文案作为描述
        description = text.strip()
        
        if len(description) > 500:
            # 截断过长的描述
            description = description[:497] + "..."
        
        return description
    
    def _generate_tags(self, title: str, description: str) -> List[str]:
        """生成话题标签"""
        tags = []
        
        # 基础标签
        base_tags = ["AI口播", "短视频", "人工智能", "内容创作"]
        tags.extend(base_tags)
        
        # 从标题和描述中提取关键词
        import re
        
        # 提取中文关键词
        chinese_words = re.findall(r'[\u4e00-\u9fff]{2,4}', title + description)
        for word in chinese_words[:3]:  # 取前3个关键词
            if word not in tags and len(tags) < 8:  # 限制标签数量
                tags.append(word)
        
        # 确保标签数量适中
        return tags[:8]
    
    def _sanitize_filename(self, filename: str) -> str:
        """清理文件名，移除非法字符"""
        import re
        # 移除非法字符
        cleaned = re.sub(r'[<>:"/\\|?*]', '_', filename)
        # 限制长度
        cleaned = cleaned[:100]
        # 移除首尾空白
        cleaned = cleaned.strip()
        # 确保不为空
        if not cleaned:
            cleaned = "untitled"
        return cleaned
    
    def _format_time(self, seconds: float) -> str:
        """格式化时间"""
        if seconds < 60:
            return f"{seconds:.1f}秒"
        elif seconds < 3600:
            minutes = seconds / 60
            return f"{minutes:.1f}分钟"
        else:
            hours = seconds / 3600
            return f"{hours:.1f}小时"
    
    def _generate_execution_report(self, result: Dict[str, Any]) -> None:
        """生成执行报告"""
        try:
            report_path = self.output_dir / "execution_report.md"
            
            with open(report_path, "w", encoding="utf-8") as f:
                f.write(f"# 全自动化流程执行报告\n")
                f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                f.write("## 基本信息\n")
                f.write(f"- 状态: **{result['status']}**\n")
                f.write(f"- 总耗时: {result.get('total_time_formatted', 'N/A')}\n")
                f.write(f"- 输入链接: {result.get('input_url', 'N/A')}\n")
                f.write(f"- 工作目录: {result.get('work_dir', 'N/A')}\n\n")
                
                f.write("## 执行步骤\n")
                
                steps = result.get("steps", {})
                for step_name, step_result in steps.items():
                    f.write(f"\n### {step_name}\n")
                    f.write(f"- 状态: {step_result.get('success', False)}\n")
                    
                    if not step_result.get("success"):
                        f.write(f"- 错误: {step_result.get('error', '未知错误')}\n")
                    
                    # 显示关键信息
                    for key, value in step_result.items():
                        if key not in ["success", "error"] and isinstance(value, (str, int, float)):
                            f.write(f"- {key}: {value}\n")
                
                f.write("\n## 最终输出\n")
                
                outputs = result.get("final_outputs", {})
                for output_name, output_path in outputs.items():
                    if output_path:
                        f.write(f"- {output_name}: `{output_path}`\n")
                
                f.write("\n## 下一步操作\n")
                f.write("1. 检查输出的视频文件\n")
                f.write("2. 查看发布包中的指南\n")
                f.write("3. 按照指南手动发布到各平台\n")
                f.write("4. 记录发布效果以便优化\n")
            
            logger.success(f"执行报告已生成: {report_path}")
            
        except Exception as e:
            logger.warning(f"生成执行报告失败: {e}")
    
    def cleanup(self):
        """清理工作目录"""
        try:
            import shutil
            if self.work_dir.exists():
                # 保留输出目录，只清理临时文件
                temp_files = list(self.work_dir.glob("temp_*"))
                for temp_file in temp_files:
                    if temp_file.is_file():
                        temp_file.unlink()
                    elif temp_file.is_dir():
                        shutil.rmtree(temp_file)
                
                logger.info("临时文件已清理")
        except Exception as e:
            logger.warning(f"清理工作目录失败: {e}")


# 快捷函数
def run_full_auto_pipeline(
    douyin_url: str,
    target_platforms: List[str] = None,
    style: str = "viral",
    video_style: str = "modern"
) -> Dict[str, Any]:
    """
    快捷函数：运行全自动化流水线
    
    Args:
        douyin_url: 抖音链接
        target_platforms: 目标发布平台
        style: 文案风格
        video_style: 视频风格
        
    Returns:
        执行结果
    """
    pipeline = FullAutoPipeline()
    
    try:
        result = pipeline.run_from_douyin_url(
            douyin_url=douyin_url,
            target_platforms=target_platforms,
            style=style,
            video_style=video_style
        )
        
        return result
        
    finally:
        # 不立即清理，让用户查看结果
        pass


def run_quick_test():
    """运行快速测试"""
    print("正在测试全自动化流水线...")
    
    # 使用示例抖音链接（需要替换为实际链接）
    test_url = "https://v.douyin.com/iLxY123456/"  # 示例链接
    
    pipeline = FullAutoPipeline()
    
    # 测试链接解析
    print("\n1. 测试抖音链接解析...")
    parser = DouyinParser()
    parse_result = parser.parse_url(test_url)
    
    if parse_result["success"]:
        print(f"✓ 解析成功: {parse_result['video_id']}")
        print(f"  标题: {parse_result['metadata']['title'][:50]}...")
    else:
        print(f"✗ 解析失败: {parse_result.get('error')}")
        print("  注意：示例链接可能无效，请使用真实抖音链接")
    
    # 测试视频编辑器
    print("\n2. 测试视频编辑器...")
    try:
        editor = MoviePyEditor()
        print("✓ MoviePy编辑器可用")
    except Exception as e:
        print(f"✗ MoviePy编辑器错误: {e}")
    
    # 测试发布器
    print("\n3. 测试发布器...")
    try:
        publisher = SocialMediaPublisher()
        print("✓ 社交媒体发布器可用")
    except Exception as e:
        print(f"✗ 发布器错误: {e}")
    
    print("\n测试完成！")
    print("要运行完整流程，请使用真实抖音链接调用 run_full_auto_pipeline()")


if __name__ == "__main__":
    # 如果是直接运行，显示帮助信息
    print("全自动化视频创作流水线")
    print("=" * 50)
    print("\n使用方法:")
    print("1. 导入模块: from src.full_auto_pipeline import run_full_auto_pipeline")
    print("2. 运行: result = run_full_auto_pipeline('抖音链接', ['douyin', 'bilibili'])")
    print("\n运行测试: python -m src.full_auto_pipeline --test")