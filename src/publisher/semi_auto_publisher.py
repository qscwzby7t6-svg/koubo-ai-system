"""半自动发布系统 - 生成操作指南 + 人工审核"""
import json
from datetime import datetime
from pathlib import Path
from loguru import logger
from ..common.config import get_config

class SemiAutoPublisher:
    def __init__(self):
        self.config = get_config().get("publish", {})
        logger.info("半自动发布系统初始化完成")
    
    def prepare_publish_package(self, video_path: str, title: str, 
                                description: str, tags: list = None,
                                platforms: list = None) -> dict:
        """
        准备发布包：包含各平台的操作指南和所需素材
        
        Args:
            video_path: 视频文件路径
            title: 视频标题
            description: 视频描述
            tags: 话题标签
            platforms: 目标平台列表
            
        Returns:
            发布包字典
        """
        platforms = platforms or self.config.get("platforms", ["douyin"])
        tags = tags or []
        
        package = {
            "created_at": datetime.now().isoformat(),
            "video_path": video_path,
            "title": title,
            "description": description,
            "tags": tags,
            "platforms": {}
        }
        
        for platform in platforms:
            if platform == "douyin":
                package["platforms"]["douyin"] = self._douyin_guide(video_path, title, description, tags)
            elif platform == "bilibili":
                package["platforms"]["bilibili"] = self._bilibili_guide(video_path, title, description, tags)
            elif platform == "wechat":
                package["platforms"]["wechat"] = self._wechat_guide(video_path, title, description, tags)
            elif platform == "kuaishou":
                package["platforms"]["kuaishou"] = self._kuaishou_guide(video_path, title, description, tags)
        
        # 保存发布包
        output_path = Path(video_path).parent / "publish_package.json"
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(package, f, ensure_ascii=False, indent=2)
        
        logger.success(f"发布包已生成: {output_path}")
        return package
    
    def _douyin_guide(self, video_path, title, description, tags):
        return {
            "platform": "抖音",
            "method": "手动发布（API权限极难获取）",
            "steps": [
                "1. 打开抖音APP或创作者服务平台 (creator.douyin.com)",
                f"2. 上传视频: {video_path}",
                f"3. 标题: {title}",
                f"4. 描述: {description}",
                f"5. 话题标签: {' '.join('#' + t for t in tags)}",
                "6. 选择封面（建议使用系统生成的封面或视频第3秒截图）",
                "7. 设置发布时间（推荐: 工作日18-22点）",
                "8. 点击发布"
            ],
            "best_practices": [
                "视频时长建议15-60秒",
                "标题控制在20字以内",
                "前3秒必须有吸引力（黄金3秒法则）",
                "文案中包含2-3个热门话题",
            ],
            "risk_warning": "⚠️ 自动化发布工具极易触发风控，建议手动操作"
        }
    
    def _bilibili_guide(self, video_path, title, description, tags):
        return {
            "platform": "B站",
            "method": "手动发布（开放API仅限合作伙伴）",
            "steps": [
                "1. 打开B站创作中心 (member.bilibili.com)",
                f"2. 上传视频: {video_path}",
                f"3. 标题: {title}",
                f"4. 简介: {description}",
                f"5. 标签: {', '.join(tags)}",
                "6. 选择分区（建议: 知识>科学技术 或 生活>日常）",
                "7. 设置定时发布",
                "8. 点击投稿"
            ]
        }
    
    def _wechat_guide(self, video_path, title, description, tags):
        return {
            "platform": "微信视频号",
            "method": "纯手动（无公开上传API）",
            "steps": [
                "1. 打开微信 → 发现 → 视频号",
                "2. 点击右上角相机图标",
                f"3. 选择视频: {video_path}",
                f"4. 输入标题: {title}",
                "5. 添加描述",
                "6. 点击发布"
            ],
            "risk_warning": "⚠️ 视频号完全没有公开API，纯手动操作"
        }
    
    def _kuaishou_guide(self, video_path, title, description, tags):
        return {
            "platform": "快手",
            "method": "手动发布",
            "steps": [
                "1. 打开快手APP或创作者服务平台",
                f"2. 上传视频: {video_path}",
                f"3. 标题: {title}",
                f"4. 描述: {description}",
                "5. 添加话题标签",
                "6. 点击发布"
            ]
        }
