#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全自动化AI口播系统 - 主入口文件

功能：从抖音链接到多平台发布的完整自动化流程
支持：抖音、B站、小红书、快手、视频号等平台

使用步骤：
1. 准备抖音链接
2. 运行本脚本
3. 获取视频和发布指南
4. 手动发布到各平台
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

from loguru import logger
from src.full_auto_pipeline import run_full_auto_pipeline, run_quick_test


def setup_logging():
    """配置日志"""
    log_dir = project_root / "logs"
    log_dir.mkdir(exist_ok=True)
    
    log_file = log_dir / f"full_auto_{datetime.now().strftime('%Y%m%d')}.log"
    
    # 移除默认logger
    logger.remove()
    
    # 添加控制台输出
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO"
    )
    
    # 添加文件输出
    logger.add(
        str(log_file),
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="DEBUG",
        rotation="1 day",
        retention="7 days"
    )
    
    return log_file


def check_dependencies():
    """检查依赖"""
    missing_deps = []
    
    # 检查必要库
    try:
        import moviepy
    except ImportError:
        missing_deps.append("moviepy (pip install moviepy)")
    
    try:
        import requests
    except ImportError:
        missing_deps.append("requests (pip install requests)")
    
    try:
        import selenium
    except ImportError:
        missing_deps.append("selenium (pip install selenium)")
    
    try:
        import loguru
    except ImportError:
        missing_deps.append("loguru (pip install loguru)")
    
    # 检查可选库
    optional_missing = []
    try:
        import whisper
    except ImportError:
        optional_missing.append("whisper (语音识别, pip install openai-whisper)")
    
    try:
        import yt_dlp
    except ImportError:
        optional_missing.append("yt-dlp (视频下载, pip install yt-dlp)")
    
    return missing_deps, optional_missing


def print_banner():
    """打印横幅"""
    banner = """
╔══════════════════════════════════════════════════════════╗
║      全自动化AI口播系统 - 从抖音链接到多平台发布         ║
║      Full Auto AI Koubo System v1.0                     ║
╚══════════════════════════════════════════════════════════╝
"""
    print(banner)


def print_summary(result: dict):
    """打印执行摘要"""
    print("\n" + "=" * 60)
    print("执行摘要")
    print("=" * 60)
    
    status = result.get("status", "unknown")
    status_icon = "✅" if status == "completed" else "❌" if status == "failed" else "⚠️"
    
    print(f"状态: {status_icon} {status}")
    print(f"总耗时: {result.get('total_time_formatted', 'N/A')}")
    print(f"输入链接: {result.get('input_url', 'N/A')}")
    print(f"工作目录: {result.get('work_dir', 'N/A')}")
    
    # 检查步骤
    steps = result.get("steps", {})
    print(f"\n执行步骤 ({len(steps)}个):")
    
    for step_name, step_result in steps.items():
        step_success = step_result.get("success", False)
        step_icon = "✅" if step_success else "❌"
        print(f"  {step_icon} {step_name}")
        
        if not step_success:
            print(f"    错误: {step_result.get('error', '未知错误')}")
    
    # 最终输出
    outputs = result.get("final_outputs", {})
    if outputs:
        print(f"\n最终输出文件:")
        for output_name, output_path in outputs.items():
            if output_path and Path(output_path).exists():
                size_mb = Path(output_path).stat().st_size / 1024 / 1024
                print(f"  📁 {output_name}: {output_path} ({size_mb:.1f}MB)")
            elif output_path:
                print(f"  📁 {output_name}: {output_path}")
    
    # 下一步建议
    print(f"\n下一步操作:")
    if status == "completed":
        print("  1. 检查生成的文件")
        print("  2. 打开发布包目录")
        print("  3. 按照指南手动发布到各平台")
        print("  4. 记录发布效果")
    elif status == "failed":
        print("  1. 查看错误信息")
        print("  2. 检查网络连接")
        print("  3. 确保依赖已安装")
        print("  4. 重新运行或联系开发者")
    
    print("\n详细日志请查看日志文件")


def interactive_mode():
    """交互模式"""
    print_banner()
    
    print("\n🎯 请选择操作:")
    print("  1. 运行完整流程（需要抖音链接）")
    print("  2. 运行测试（检查系统功能）")
    print("  3. 检查依赖")
    print("  4. 查看使用指南")
    print("  5. 退出")
    
    while True:
        try:
            choice = input("\n请输入选项 (1-5): ").strip()
            
            if choice == "1":
                run_full_flow_interactive()
                break
            elif choice == "2":
                run_quick_test()
                break
            elif choice == "3":
                check_dependencies_interactive()
                break
            elif choice == "4":
                print_usage_guide()
                break
            elif choice == "5":
                print("再见！")
                sys.exit(0)
            else:
                print("无效选项，请重新输入")
                
        except KeyboardInterrupt:
            print("\n\n用户中断操作")
            sys.exit(0)


def run_full_flow_interactive():
    """交互式运行完整流程"""
    print("\n" + "=" * 60)
    print("运行完整流程")
    print("=" * 60)
    
    # 获取抖音链接
    print("\n📱 请输入抖音链接（支持多种格式）:")
    print("  - 分享链接: https://v.douyin.com/iLxY123456/")
    print("  - 视频链接: https://www.douyin.com/video/7311234567890123456")
    print("  - 抖音口令: 复制整段文字")
    print("\n输入 'exit' 退出")
    
    while True:
        douyin_url = input("\n抖音链接: ").strip()
        
        if douyin_url.lower() == 'exit':
            print("退出流程")
            return
        
        if not douyin_url:
            print("链接不能为空")
            continue
        
        # 简单验证链接格式
        if not any(domain in douyin_url for domain in ['douyin.com', 'v.douyin.com', 'iesdouyin.com']):
            print("⚠️  链接格式可能不正确，是否继续？(y/n): ", end="")
            confirm = input().strip().lower()
            if confirm != 'y':
                continue
        
        break
    
    # 选择发布平台
    print("\n🎯 选择发布平台（可多选，用逗号分隔）:")
    print("  1. 抖音 (douyin)")
    print("  2. 哔哩哔哩 (bilibili)")
    print("  3. 小红书 (xiaohongshu)")
    print("  4. 快手 (kuaishou)")
    print("  5. 微信视频号 (wechat_video)")
    print("  6. 全部平台")
    
    platform_map = {
        "1": "douyin",
        "2": "bilibili", 
        "3": "xiaohongshu",
        "4": "kuaishou",
        "5": "wechat_video"
    }
    
    while True:
        platform_choice = input("\n平台选择 (如: 1,2,3 或 6): ").strip()
        
        if platform_choice == "6":
            target_platforms = list(platform_map.values())
            break
        
        choices = [c.strip() for c in platform_choice.split(",") if c.strip()]
        
        if not choices:
            print("请至少选择一个平台")
            continue
        
        valid_choices = []
        for choice in choices:
            if choice in platform_map:
                valid_choices.append(platform_map[choice])
            else:
                print(f"无效选项: {choice}")
        
        if valid_choices:
            target_platforms = valid_choices
            break
    
    # 选择文案风格
    print("\n📝 选择文案风格:")
    print("  1. 爆款风格 (viral) - 适合抖音快手")
    print("  2. 专业风格 (professional) - 适合B站知识区")
    print("  3. 轻松风格 (casual) - 日常分享")
    print("  4. 幽默风格 (humorous) - 搞笑内容")
    
    style_map = {
        "1": "viral",
        "2": "professional",
        "3": "casual", 
        "4": "humorous"
    }
    
    style_choice = input("\n风格选择 (默认1): ").strip()
    style = style_map.get(style_choice, "viral")
    
    # 选择视频风格
    print("\n🎬 选择视频风格:")
    print("  1. 现代风格 (modern) - 黑底白字，简约")
    print("  2. 极简风格 (minimal) - 白底黑字，干净")
    print("  3. 活力风格 (energetic) - 动态背景，活泼")
    print("  4. 电影风格 (cinematic) - 图片背景，高级")
    
    video_style_map = {
        "1": "modern",
        "2": "minimal",
        "3": "energetic",
        "4": "cinematic"
    }
    
    video_style_choice = input("\n视频风格选择 (默认1): ").strip()
    video_style = video_style_map.get(video_style_choice, "modern")
    
    # 确认信息
    print("\n" + "=" * 60)
    print("确认配置")
    print("=" * 60)
    print(f"抖音链接: {douyin_url[:50]}...")
    print(f"发布平台: {', '.join(target_platforms)}")
    print(f"文案风格: {style}")
    print(f"视频风格: {video_style}")
    
    confirm = input("\n是否开始执行？(y/n): ").strip().lower()
    if confirm != 'y':
        print("取消执行")
        return
    
    # 执行流程
    print("\n" + "=" * 60)
    print("开始执行全自动化流程")
    print("=" * 60)
    
    try:
        result = run_full_auto_pipeline(
            douyin_url=douyin_url,
            target_platforms=target_platforms,
            style=style,
            video_style=video_style
        )
        
        print_summary(result)
        
        # 询问是否打开目录
        if result.get("status") == "completed":
            outputs = result.get("final_outputs", {})
            if outputs:
                print("\n是否打开输出目录？(y/n): ", end="")
                open_choice = input().strip().lower()
                if open_choice == 'y':
                    output_dir = Path(result.get("work_dir", "")) / "output"
                    if output_dir.exists():
                        try:
                            import subprocess
                            import platform
                            
                            system = platform.system()
                            if system == "Windows":
                                os.startfile(str(output_dir))
                            elif system == "Darwin":  # macOS
                                subprocess.run(["open", str(output_dir)])
                            else:  # Linux
                                subprocess.run(["xdg-open", str(output_dir)])
                            
                            print(f"已打开目录: {output_dir}")
                        except:
                            print(f"目录位置: {output_dir}")
        
    except Exception as e:
        logger.error(f"执行失败: {e}")
        print(f"\n❌ 执行失败: {e}")
        print("请检查错误信息并重试")


def check_dependencies_interactive():
    """交互式检查依赖"""
    print("\n" + "=" * 60)
    print("检查系统依赖")
    print("=" * 60)
    
    missing_deps, optional_missing = check_dependencies()
    
    if not missing_deps:
        print("✅ 必要依赖已全部安装")
    else:
        print("❌ 缺少必要依赖:")
        for dep in missing_deps:
            print(f"  - {dep}")
        
        print("\n请运行以下命令安装:")
        for dep in missing_deps:
            package = dep.split("(")[1].split(")")[0] if "(" in dep else dep
            print(f"  pip install {package}")
    
    if optional_missing:
        print("\n⚠️  缺少可选依赖（某些功能可能受限）:")
        for dep in optional_missing:
            print(f"  - {dep}")
        
        print("\n可选安装:")
        for dep in optional_missing:
            package = dep.split("(")[1].split(")")[0] if "(" in dep else dep
            print(f"  pip install {package}")
    
    print("\n按回车键返回...")
    input()


def print_usage_guide():
    """打印使用指南"""
    guide = """
使用指南
========

一、准备工作
----------
1. 安装Python 3.8+
2. 安装依赖: pip install -r requirements-full-auto.txt
3. 准备抖音链接

二、快速开始
----------
1. 运行脚本: python main_full_auto.py
2. 选择"运行完整流程"
3. 输入抖音链接
4. 选择发布平台
5. 等待流程完成
6. 按照指南手动发布

三、支持的链接格式
----------------
• 抖音分享链接: https://v.douyin.com/iLxY123456/
• 抖音视频链接: https://www.douyin.com/video/7311234567890123456
• 抖音口令: 复制整段文字（包含链接）

四、功能说明
----------
1. 抖音链接解析 - 自动提取视频信息
2. 视频下载 - 下载原始视频
3. 文案提取 - 语音识别转文字
4. 文案优化 - AI优化文案风格
5. 音频生成 - 文字转语音
6. 视频制作 - 添加字幕和背景音乐
7. 发布准备 - 生成各平台发布指南

五、注意事项
----------
1. 抖音API限制严格，下载可能失败
2. 语音识别需要网络或本地模型
3. 视频生成需要MoviePy库
4. 发布需要手动操作（平台限制）
5. 建议在电脑上运行，手机辅助发布

六、命令行用法
------------
# 直接运行
python main_full_auto.py --url "抖音链接"

# 指定平台
python main_full_auto.py --url "抖音链接" --platforms douyin,bilibili

# 测试系统
python main_full_auto.py --test

# 查看帮助
python main_full_auto.py --help
"""
    
    print(guide)
    print("\n按回车键返回...")
    input()


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="全自动化AI口播系统")
    parser.add_argument("--url", help="抖音链接")
    parser.add_argument("--platforms", help="发布平台，逗号分隔，如: douyin,bilibili,xiaohongshu")
    parser.add_argument("--style", choices=["viral", "professional", "casual", "humorous"], 
                       default="viral", help="文案风格")
    parser.add_argument("--video-style", choices=["modern", "minimal", "energetic", "cinematic"],
                       default="modern", help="视频风格")
    parser.add_argument("--test", action="store_true", help="运行测试")
    parser.add_argument("--check-deps", action="store_true", help="检查依赖")
    parser.add_argument("--log-file", help="日志文件路径")
    
    args = parser.parse_args()
    
    # 设置日志
    log_file = setup_logging()
    
    if args.log_file:
        log_file = Path(args.log_file)
    
    logger.info(f"全自动化AI口播系统启动")
    logger.info(f"日志文件: {log_file}")
    
    # 检查依赖
    missing_deps, optional_missing = check_dependencies()
    if missing_deps:
        logger.error(f"缺少必要依赖: {missing_deps}")
        print("❌ 缺少必要依赖，请先安装:")
        for dep in missing_deps:
            print(f"  {dep}")
        
        if not args.test and not args.check_deps:
            print("\n运行 'python main_full_auto.py --check-deps' 查看详情")
            sys.exit(1)
    
    # 处理不同模式
    if args.test:
        run_quick_test()
    elif args.check_deps:
        check_dependencies_interactive()
    elif args.url:
        # 命令行模式
        target_platforms = args.platforms.split(",") if args.platforms else ["douyin", "bilibili"]
        
        print_banner()
        print(f"开始处理: {args.url}")
        print(f"目标平台: {', '.join(target_platforms)}")
        print(f"文案风格: {args.style}")
        print(f"视频风格: {args.video_style}")
        print("-" * 60)
        
        try:
            result = run_full_auto_pipeline(
                douyin_url=args.url,
                target_platforms=target_platforms,
                style=args.style,
                video_style=args.video_style
            )
            
            print_summary(result)
            
        except Exception as e:
            logger.error(f"命令行执行失败: {e}")
            print(f"\n❌ 执行失败: {e}")
            sys.exit(1)
    else:
        # 交互模式
        interactive_mode()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
        sys.exit(0)
    except Exception as e:
        logger.error(f"程序异常: {e}")
        print(f"\n❌ 程序异常: {e}")
        sys.exit(1)