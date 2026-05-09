"""社交媒体发布系统 - 半自动发布到各大平台"""

import os
import json
import time
import base64
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any

import requests
from loguru import logger
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains


class SocialMediaPublisher:
    """社交媒体发布系统"""
    
    def __init__(self):
        self.driver = None
        self.platform_configs = {
            "douyin": {
                "platform": "抖音",
                "url": "https://creator.douyin.com",
                "description_limit": 2000,
                "tags_limit": 20,
                "video_formats": [".mp4", ".mov"],
                "max_video_size": 1024 * 1024 * 200,  # 200MB
                "recommended_aspect_ratio": "9:16",
                "optimal_duration": (15, 300)  # 15秒到5分钟
            },
            "bilibili": {
                "platform": "哔哩哔哩",
                "url": "https://member.bilibili.com/platform/upload",
                "description_limit": 5000,
                "tags_limit": 10,
                "video_formats": [".mp4", ".flv"],
                "max_video_size": 1024 * 1024 * 800,  # 800MB
                "recommended_aspect_ratio": "16:9",
                "optimal_duration": (30, 600)  # 30秒到10分钟
            },
            "xiaohongshu": {
                "platform": "小红书",
                "url": "https://creator.xiaohongshu.com",
                "description_limit": 1000,
                "tags_limit": 5,
                "video_formats": [".mp4"],
                "max_video_size": 1024 * 1024 * 100,  # 100MB
                "recommended_aspect_ratio": "3:4",
                "optimal_duration": (15, 180)  # 15秒到3分钟
            },
            "kuaishou": {
                "platform": "快手",
                "url": "https://cp.kuaishou.com",
                "description_limit": 500,
                "tags_limit": 15,
                "video_formats": [".mp4", ".mov"],
                "max_video_size": 1024 * 1024 * 300,  # 300MB
                "recommended_aspect_ratio": "9:16",
                "optimal_duration": (15, 300)  # 15秒到5分钟
            },
            "wechat_video": {
                "platform": "视频号",
                "url": "https://channels.weixin.qq.com",
                "description_limit": 1000,
                "tags_limit": 10,
                "video_formats": [".mp4", ".mov"],
                "max_video_size": 1024 * 1024 * 200,  # 200MB
                "recommended_aspect_ratio": "16:9",
                "optimal_duration": (30, 300)  # 30秒到5分钟
            }
        }
    
    def init_driver(self):
        """初始化浏览器驱动"""
        try:
            options = webdriver.ChromeOptions()
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option("useAutomationExtension", False)
            
            # 添加用户代理
            options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            
            self.driver = webdriver.Chrome(options=options)
            
            # 执行JavaScript来隐藏WebDriver特征
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            logger.info("浏览器驱动初始化成功")
            return True
            
        except Exception as e:
            logger.error(f"浏览器驱动初始化失败: {e}")
            self.driver = None
            return False
    
    def close_driver(self):
        """关闭浏览器驱动"""
        if self.driver:
            self.driver.quit()
            self.driver = None
            logger.info("浏览器驱动已关闭")
    
    def validate_video_file(self, video_path: str, platform: str) -> Dict[str, Any]:
        """
        验证视频文件是否符合平台要求
        
        Args:
            video_path: 视频文件路径
            platform: 平台代码
            
        Returns:
            验证结果
        """
        if platform not in self.platform_configs:
            return {
                "valid": False,
                "error": f"不支持的平台: {platform}"
            }
        
        config = self.platform_configs[platform]
        video_path_obj = Path(video_path)
        
        # 检查文件是否存在
        if not video_path_obj.exists():
            return {
                "valid": False,
                "error": f"视频文件不存在: {video_path}"
            }
        
        # 检查文件格式
        if video_path_obj.suffix.lower() not in config["video_formats"]:
            return {
                "valid": False,
                "error": f"不支持的视频格式。支持格式: {', '.join(config['video_formats'])}"
            }
        
        # 检查文件大小
        file_size = video_path_obj.stat().st_size
        if file_size > config["max_video_size"]:
            max_size_mb = config["max_video_size"] / (1024 * 1024)
            file_size_mb = file_size / (1024 * 1024)
            return {
                "valid": False,
                "error": f"视频文件过大: {file_size_mb:.1f}MB > {max_size_mb:.1f}MB限制"
            }
        
        return {
            "valid": True,
            "platform": config["platform"],
            "file_size_mb": file_size / (1024 * 1024),
            "file_format": video_path_obj.suffix.lower(),
            "max_size_mb": config["max_video_size"] / (1024 * 1024)
        }
    
    def prepare_publish_package(
        self,
        video_path: str,
        title: str,
        description: str,
        tags: List[str] = None,
        platforms: List[str] = None
    ) -> Dict[str, Any]:
        """
        准备发布包
        
        Args:
            video_path: 视频文件路径
            title: 标题
            description: 描述
            tags: 标签列表
            platforms: 平台列表
            
        Returns:
            发布包信息
        """
        if tags is None:
            tags = []
        if platforms is None:
            platforms = ["douyin", "bilibili", "xiaohongshu", "kuaishou", "wechat_video"]
        
        logger.info(f"开始准备发布包: {title}")
        
        # 基础信息
        video_info = {
            "path": video_path,
            "name": Path(video_path).name,
            "title": title,
            "description": description,
            "tags": tags,
            "created_at": datetime.now().isoformat()
        }
        
        # 为每个平台准备指南
        platform_guides = {}
        for platform in platforms:
            if platform in self.platform_configs:
                guide = self._prepare_platform_guide(platform, video_info)
                if guide:
                    platform_guides[platform] = guide
        
        # 快速开始指南
        quick_start = {
            "recommended_order": ["douyin", "bilibili", "xiaohongshu", "kuaishou", "wechat_video"],
            "total_estimated_time": f"{len(platform_guides) * 15}分钟",
            "tips": [
                "按照推荐顺序发布",
                "先发布主要平台（抖音、B站）",
                "每发布一个平台休息5分钟",
                "记录发布时间和效果",
                "使用相同的标题和描述，保持一致性"
            ]
        }
        
        # 创建输出目录
        output_dir = Path("publish_packages") / f"{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # 保存元数据
        metadata = {
            "video_info": video_info,
            "platform_guides": platform_guides,
            "quick_start": quick_start,
            "output_dir": str(output_dir),
            "created_at": datetime.now().isoformat()
        }
        
        metadata_path = output_dir / "publish_metadata.json"
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        # 创建发布辅助脚本
        script_path = self._create_publish_script(output_dir, metadata)
        
        # 复制视频文件
        video_dest = output_dir / video_info["name"]
        import shutil
        shutil.copy2(video_path, video_dest)
        
        result = {
            "success": True,
            "message": "发布包准备完成",
            "output_dir": str(output_dir),
            "metadata_path": str(metadata_path),
            "script_path": str(script_path),
            "video_path": str(video_dest),
            "platforms": list(platform_guides.keys()),
            "total_platforms": len(platform_guides)
        }
        
        logger.success(f"发布包准备完成: {output_dir}")
        return result
    
    def _prepare_platform_guide(self, platform: str, video_info: Dict[str, Any]) -> Dict[str, Any]:
        """为特定平台准备发布指南"""
        config = self.platform_configs[platform]
        
        guide = {
            "platform": config["platform"],
            "platform_code": platform,
            "url": config["url"],
            "description_limit": config["description_limit"],
            "tags_limit": config["tags_limit"],
            "video_formats": config["video_formats"],
            "max_video_size_mb": config["max_video_size"] / (1024 * 1024),
            "recommended_aspect_ratio": config["recommended_aspect_ratio"],
            "optimal_duration_range": config["optimal_duration"]
        }
        
        # 添加验证结果
        validation = self.validate_video_file(video_info["path"], platform)
        guide["validation"] = validation
        
        # 平台特定指南
        if platform == "douyin":
            guide.update({
                "preparation": [
                    "准备好抖音创作者账号",
                    "确保账号已实名认证",
                    "检查视频是否包含违规内容",
                    "准备封面图（可选）"
                ],
                "upload_steps": [
                    "访问抖音创作者平台",
                    "点击'发布视频'",
                    "上传视频文件",
                    "填写标题（建议30字以内）",
                    "填写描述（可添加话题）",
                    "添加标签（建议5-10个）",
                    "选择封面图或使用默认",
                    "设置权限（公开/好友可见）",
                    "点击发布"
                ],
                "optimization_tips": [
                    "标题添加热点话题#",
                    "描述中添加互动引导语",
                    "使用热门BGM",
                    "黄金发布时间：19:00-22:00",
                    "添加位置信息增加曝光"
                ],
                "timing_suggestions": [
                    "工作日：12:00-13:00，19:00-22:00",
                    "周末：11:00-13:00，19:00-23:00",
                    "避开节假日首尾高峰"
                ],
                "common_issues": [
                    "视频审核时间较长（1-24小时）",
                    "描述过长会被截断",
                    "标签过多可能影响推荐",
                    "非原创内容可能被限流"
                ]
            })
        
        elif platform == "bilibili":
            guide.update({
                "preparation": [
                    "准备好B站UP主账号",
                    "确保账号通过实名认证",
                    "视频添加原创声明",
                    "准备封面图（1146x717像素）"
                ],
                "upload_steps": [
                    "访问B站创作中心",
                    "点击'投稿'",
                    "选择'视频投稿'",
                    "上传视频文件",
                    "填写标题（建议60字以内）",
                    "填写详细描述",
                    "添加标签（最多10个）",
                    "选择分区",
                    "上传封面图",
                    "设置发布选项",
                    "点击提交"
                ],
                "optimization_tips": [
                    "标题吸引眼球但不过度夸张",
                    "描述详细说明视频内容",
                    "使用热门标签增加曝光",
                    "封面图清晰有吸引力",
                    "互动率很重要（点赞、收藏、评论）"
                ],
                "timing_suggestions": [
                    "工作日：18:00-22:00",
                    "周末：11:00-14:00，19:00-23:00",
                    "避开大型活动时间"
                ],
                "common_issues": [
                    "审核时间可能较长（1-12小时）",
                    "封面图尺寸要求严格",
                    "标签需要与内容相关",
                    "二次创作需要注明出处"
                ]
            })
        
        elif platform == "xiaohongshu":
            guide.update({
                "preparation": [
                    "准备好小红书创作者账号",
                    "账号定位与内容垂直",
                    "准备多张封面图（3:4比例）",
                    "内容符合社区规范"
                ],
                "upload_steps": [
                    "访问小红书创作者中心",
                    "点击'发布笔记'",
                    "上传视频或图片",
                    "添加标题（建议20字以内）",
                    "填写详细描述",
                    "添加标签（最多5个）",
                    "选择分类",
                    "设置发布选项",
                    "点击发布"
                ],
                "optimization_tips": [
                    "标题简洁有吸引力",
                    "描述详细有实用价值",
                    "使用热门话题标签",
                    "封面图美观有质感",
                    "互动引导很重要"
                ],
                "timing_suggestions": [
                    "工作日：12:00-14:00，19:00-22:00",
                    "周末：10:00-12:00，20:00-23:00",
                    "避开发布高峰期"
                ],
                "common_issues": [
                    "审核相对严格",
                    "商业推广需要报备",
                    "内容需要高质量",
                    "互动率影响推荐"
                ]
            })
        
        elif platform == "kuaishou":
            guide.update({
                "preparation": [
                    "准备好快手创作者账号",
                    "账号有基础粉丝",
                    "内容符合平台调性",
                    "准备封面图"
                ],
                "upload_steps": [
                    "访问快手创作者平台",
                    "点击'发布作品'",
                    "上传视频文件",
                    "填写标题",
                    "添加描述",
                    "选择封面",
                    "添加话题标签",
                    "设置可见性",
                    "点击发布"
                ],
                "optimization_tips": [
                    "标题口语化接地气",
                    "使用快手热门音乐",
                    "添加地理位置",
                    "参与热门话题",
                    "早期互动很重要"
                ],
                "timing_suggestions": [
                    "任何时间均可",
                    "避开深夜时段",
                    "工作日晚上效果更好"
                ],
                "common_issues": [
                    "审核时间不稳定",
                    "封面图很重要",
                    "标题不宜过长",
                    "内容需要真实接地气"
                ]
            })
        
        elif platform == "wechat_video":
            guide.update({
                "preparation": [
                    "视频号账号已认证",
                    "内容符合微信规范",
                    "准备封面图",
                    "绑定公众号（可选）"
                ],
                "upload_steps": [
                    "访问视频号助手",
                    "点击'发表视频'",
                    "上传视频文件",
                    "填写标题",
                    "添加描述",
                    "选择封面图",
                    "设置发布范围",
                    "点击发表"
                ],
                "optimization_tips": [
                    "标题简洁明了",
                    "描述详细有价值",
                    "利用微信社交传播",
                    "引导朋友圈分享",
                    "绑定公众号增加曝光"
                ],
                "timing_suggestions": [
                    "工作日：12:00-13:00，18:00-22:00",
                    "周末：10:00-12:00，20:00-23:00",
                    "节假日提前发布"
                ],
                "common_issues": [
                    "审核标准较严格",
                    "封面图很重要",
                    "内容需要正能量",
                    "社交传播是关键"
                ]
            })
        
        return guide
    
    def _create_publish_script(self, output_dir: Path, metadata: Dict[str, Any]) -> Path:
        """创建发布辅助脚本"""
        
        # 直接构造脚本内容，不使用模板
        script_content = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
社交媒体发布辅助脚本
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

import os
import json
import sys
from pathlib import Path
from datetime import datetime

def load_metadata():
    """加载发布元数据"""
    metadata_path = Path(__file__).parent / "publish_metadata.json"
    with open(metadata_path, "r", encoding="utf-8") as f:
        return json.load(f)

def show_platform_guide(metadata, platform):
    """显示平台发布指南"""
    if platform in metadata["platform_guides"]:
        guide = metadata["platform_guides"][platform]
        print(f"\\n=== {{guide['platform']}}发布指南 ===")
        
        print("\\n📋 准备工作:")
        for step in guide.get("preparation", []):
            print(f"  {{step}}")
        
        print("\\n🚀 上传步骤:")
        for i, step in enumerate(guide.get("upload_steps", []), 1):
            print(f"  {{step}}")
        
        print("\\n💡 优化建议:")
        for tip in guide.get("optimization_tips", []):
            print(f"  • {{tip}}")
        
        print("\\n⏰ 发布时间建议:")
        for suggestion in guide.get("timing_suggestions", []):
            print(f"  • {{suggestion}}")
        
        print("\\n⚠️ 常见问题:")
        for issue in guide.get("common_issues", []):
            print(f"  • {{issue}}")
    else:
        print(f"未找到平台: {{platform}}")

def main():
    metadata = load_metadata()
    
    print("=" * 60)
    print("社交媒体发布辅助系统")
    print("=" * 60)
    
    print(f"\\n📁 发布包目录: {{Path(__file__).parent}}")
    print(f"🎬 视频文件: {{metadata['video_info']['name']}}")
    print(f"📝 标题: {{metadata['video_info']['title']}}")
    print(f"📋 描述: {{metadata['video_info']['description'][:100]}}...")
    print(f"🏷️ 标签: {{', '.join(metadata['video_info']['tags'])}}")
    
    print(f"\\n🎯 支持平台 ({{len(metadata['platform_guides'])}}个):")
    for platform_code, guide in metadata['platform_guides'].items():
        print(f"  • {{guide['platform']}} ({{platform_code}})")
    
    print("\\n📋 快速开始:")
    quick_start = metadata['quick_start']
    print(f"  预计总时间: {{quick_start['total_estimated_time']}}")
    print(f"  推荐顺序: {{', '.join(quick_start['recommended_order'])}}")
    
    while True:
        print("\\n" + "=" * 60)
        print("选择操作:")
        print("  1. 查看所有平台发布指南")
        print("  2. 查看特定平台指南")
        print("  3. 标记已完成平台")
        print("  4. 生成发布报告")
        print("  5. 退出")
        
        choice = input("\\n请输入选项 (1-5): ").strip()
        
        if choice == "1":
            for platform in metadata['platform_guides'].keys():
                show_platform_guide(metadata, platform)
                input("\\n按回车继续...")
        
        elif choice == "2":
            platforms = list(metadata['platform_guides'].keys())
            print("\\n可用平台:", ", ".join(platforms))
            selected = input("请输入平台代码: ").strip()
            if selected in platforms:
                show_platform_guide(metadata, selected)
            else:
                print("无效的平台代码")
        
        elif choice == "3":
            # 记录完成状态
            completed_path = Path(__file__).parent / "completed.json"
            if not completed_path.exists():
                completed = {{}}
            else:
                with open(completed_path, "r", encoding="utf-8") as f:
                    completed = json.load(f)
            
            platform = input("请输入已完成的平台代码: ").strip()
            if platform in metadata['platform_guides']:
                completed[platform] = {{
                    "completed_at": f"{{datetime.now().isoformat()}}",
                    "status": "done"
                }}
                with open(completed_path, "w", encoding="utf-8") as f:
                    json.dump(completed, f, indent=2, ensure_ascii=False)
                print(f"已标记 {{platform}} 为完成")
            else:
                print("无效的平台代码")
        
        elif choice == "4":
            # 生成发布报告
            report_path = Path(__file__).parent / "publish_report.md"
            with open(report_path, "w", encoding="utf-8") as f:
                f.write(f"# 发布报告\\n")
                f.write(f"生成时间: {{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}}\\n\\n")
                
                f.write("## 视频信息\\n")
                f.write(f"- 标题: {{metadata['video_info']['title']}}\\n")
                f.write(f"- 描述: {{metadata['video_info']['description']}}\\n")
                f.write(f"- 标签: {{', '.join(metadata['video_info']['tags'])}}")
                
                f.write("\\n\\n## 发布状态\\n")
                f.write("| 平台 | 状态 | 完成时间 |\\n")
                f.write("|------|------|----------|\\n")
                
                completed_path = Path(__file__).parent / "completed.json"
                if completed_path.exists():
                    with open(completed_path, "r", encoding="utf-8") as cf:
                        completed = json.load(cf)
                    
                    for platform in metadata['platform_guides'].keys():
                        status = completed.get(platform, {{}}).get("status", "pending")
                        time = completed.get(platform, {{}}).get("completed_at", "")
                        f.write(f"| {{metadata['platform_guides'][platform]['platform']}} | {{status}} | {{time}} |\\n")
                
                else:
                    for platform, guide in metadata['platform_guides'].items():
                        f.write(f"| {{guide['platform']}} | pending | |\\n")
            
            print(f"发布报告已生成: {{report_path}}")
        
        elif choice == "5":
            print("退出系统")
            break
        
        else:
            print("无效选项")

if __name__ == "__main__":
    main()
'''
        
        script_path = output_dir / "publish_assistant.py"
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(script_content)
        
        # 设置执行权限
        os.chmod(script_path, 0o755)
        
        return script_path
    
    def auto_publish_to_douyin(
        self,
        video_path: str,
        title: str,
        description: str,
        tags: List[str] = None,
        cookies: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        尝试自动发布到抖音（实验性功能）
        
        注意：抖音的API限制非常严格，这只是一个概念验证
        
        Args:
            video_path: 视频文件路径
            title: 标题
            description: 描述
            tags: 标签
            cookies: 登录cookies
            
        Returns:
            发布结果
        """
        if not self.driver:
            self.init_driver()
        
        if not self.driver:
            return {
                "success": False,
                "error": "浏览器驱动初始化失败"
            }
        
        try:
            # 访问抖音创作者平台
            self.driver.get("https://creator.douyin.com")
            time.sleep(3)
            
            # 等待页面加载
            wait = WebDriverWait(self.driver, 10)
            
            # 这是一个概念验证，实际发布需要处理复杂的验证
            logger.warning("抖音自动发布功能受限，建议使用手动模式")
            
            return {
                "success": False,
                "error": "自动发布功能受限",
                "status": "requires_manual",
                "current_url": self.driver.current_url,
                "recommendation": "请手动完成剩余步骤"
            }
            
        except Exception as e:
            logger.error(f"抖音自动发布失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "fallback": "请使用手动发布模式"
            }


# 快捷函数
def create_publish_package(
    video_path: str,
    title: str,
    description: str,
    tags: List[str] = None,
    platforms: List[str] = None
) -> Dict[str, Any]:
    """
    快捷函数：创建发布包
    
    Args:
        video_path: 视频路径
        title: 标题
        description: 描述
        tags: 标签
        platforms: 平台列表
        
    Returns:
        发布包信息
    """
    publisher = SocialMediaPublisher()
    return publisher.prepare_publish_package(
        video_path=video_path,
        title=title,
        description=description,
        tags=tags,
        platforms=platforms
    )