"""AI口播智能体 - 主流水线"""
import os
import sys
from pathlib import Path
from loguru import logger
from .common.config import get_config
from .script_processor.semantic_rewriter import SemanticRewriter
from .audio_processor.tts_client import TTSClient
from .video_generator.heygen_client import HeyGenClient
from .post_processor.video_composer import VideoComposer
from .publisher.semi_auto_publisher import SemiAutoPublisher

class KouboAIPipeline:
    def __init__(self):
        self.config = get_config()
        self.rewriter = SemanticRewriter()
        self.tts = TTSClient()
        self.composer = VideoComposer()
        self.publisher = SemiAutoPublisher()
        
        # HeyGen客户端（可选）
        if os.getenv("HEYGEN_API_KEY"):
            self.avatar = HeyGenClient()
        else:
            self.avatar = None
            logger.warning("HEYGEN_API_KEY未设置，数字人生成模块不可用")
        
        logger.info("AI口播智能体流水线初始化完成")
    
    def run(self, original_text: str, style: str = "casual",
            voice: str = None, avatar_id: str = None,
            output_dir: str = None, platforms: list = None) -> dict:
        """
        运行完整流水线
        
        Args:
            original_text: 原始文案
            style: 仿写风格
            voice: TTS声音ID
            avatar_id: 数字人形象ID
            output_dir: 输出目录
            platforms: 发布平台列表
            
        Returns:
            流水线执行结果
        """
        # 生成输出目录
        import time
        timestamp = time.strftime('%Y%m%d_%H%M%S')
        output_dir = output_dir or f"/workspace/koubo-ai/outputs/run_{timestamp}"
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        result = {
            "status": "running",
            "output_dir": output_dir,
            "steps": {}
        }
        
        try:
            # Step 1: 语义仿写
            logger.info("=" * 40)
            logger.info("Step 1/5: 语义仿写")
            logger.info("=" * 40)
            
            rewrite_result = self.rewriter.rewrite(original_text, style=style)
            rewritten_text = rewrite_result["rewritten"]
            
            # 保存改写文案
            text_path = Path(output_dir) / "rewritten_script.txt"
            text_path.write_text(rewritten_text, encoding="utf-8")
            
            result["steps"]["rewrite"] = {
                "status": "done",
                "original_length": rewrite_result["original_length"],
                "rewritten_length": rewrite_result["rewritten_length"],
                "output": str(text_path)
            }
            
            logger.success(f"文案仿写完成: {rewrite_result['original_length']}→{rewrite_result['rewritten_length']}字")
            
            # Step 2: 语音合成
            logger.info("=" * 40)
            logger.info("Step 2/5: 语音合成")
            logger.info("=" * 40)
            
            audio_path = Path(output_dir) / "audio.mp3"
            tts_success = self.tts.synthesize(rewritten_text, str(audio_path), voice=voice)
            
            result["steps"]["tts"] = {
                "status": "done" if tts_success else "failed",
                "output": str(audio_path) if tts_success else None
            }
            
            if tts_success:
                logger.success(f"语音合成完成: {audio_path}")
            else:
                logger.error("语音合成失败，流水线终止")
                result["status"] = "failed"
                return result
            
            # Step 3: 数字人视频生成（如果可用）
            logger.info("=" * 40)
            logger.info("Step 3/5: 数字人视频生成")
            logger.info("=" * 40)
            
            if self.avatar:
                avatar_result = self.avatar.generate_video(
                    text=rewritten_text,
                    avatar_id=avatar_id,
                    output_path=str(Path(output_dir) / "avatar_video.mp4")
                )
                
                result["steps"]["avatar"] = {
                    "status": "done" if avatar_result.get("success") else "failed",
                    "output": avatar_result.get("video_path"),
                    "video_id": avatar_result.get("video_id")
                }
            else:
                result["steps"]["avatar"] = {
                    "status": "skipped",
                    "reason": "HEYGEN_API_KEY未设置"
                }
                logger.warning("数字人模块跳过（API Key未配置）")
            
            # Step 4: 视频后期处理（如果有数字人视频）
            logger.info("=" * 40)
            logger.info("Step 4/5: 视频后期处理")
            logger.info("=" * 40)
            
            avatar_video = result["steps"]["avatar"].get("output")
            if avatar_video and os.path.exists(avatar_video):
                final_path = Path(output_dir) / "final_video.mp4"
                
                # 合并音频和数字人视频
                compose_success = self.composer.combine_avatar_audio(
                    avatar_video, str(audio_path), str(final_path)
                )
                
                if compose_success:
                    # 添加字幕
                    subtitled_path = Path(output_dir) / "final_with_subtitles.mp4"
                    self.composer.add_subtitles(
                        str(final_path), rewritten_text, str(subtitled_path)
                    )
                    
                    result["steps"]["post_process"] = {
                        "status": "done",
                        "output": str(subtitled_path) if subtitled_path.exists() else str(final_path)
                    }
                else:
                    result["steps"]["post_process"] = {"status": "failed"}
            else:
                result["steps"]["post_process"] = {
                    "status": "skipped",
                    "reason": "无数字人视频可处理"
                }
            
            # Step 5: 准备发布包
            logger.info("=" * 40)
            logger.info("Step 5/5: 准备发布包")
            logger.info("=" * 40)
            
            final_video = result["steps"]["post_process"].get("output") or \
                         result["steps"]["avatar"].get("output") or str(audio_path)
            
            publish_result = self.publisher.prepare_publish_package(
                video_path=final_video,
                title=rewritten_text[:20] + "...",
                description=rewritten_text,
                tags=self.config.get("default_tags", ["AI口播"]),
                platforms=platforms
            )
            
            result["steps"]["publish"] = {
                "status": "done",
                "output": str(Path(final_video).parent / "publish_package.json")
            }
            
            result["status"] = "completed"
            logger.success("🎉 流水线执行完成！")
            
        except Exception as e:
            logger.error(f"流水线执行失败: {e}")
            result["status"] = "failed"
            result["error"] = str(e)
        
        return result


def run_from_text(text: str, style: str = "casual", **kwargs) -> dict:
    """快捷函数：从文本开始运行流水线"""
    pipeline = KouboAIPipeline()
    return pipeline.run(text, style=style, **kwargs)
