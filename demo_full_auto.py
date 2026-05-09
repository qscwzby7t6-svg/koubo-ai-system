#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全自动化AI口播系统 - 演示脚本
展示系统的核心功能和完整工作流程
"""

import os
import sys
import tempfile
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

from loguru import logger


def setup_demo_environment():
    """设置演示环境"""
    print("=" * 60)
    print("全自动化AI口播系统 - 功能演示")
    print("=" * 60)
    
    # 设置日志
    logger.remove()
    logger.add(sys.stderr, level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>")
    
    # 创建演示目录
    demo_dir = project_root / "demo_output"
    demo_dir.mkdir(exist_ok=True)
    
    print(f"演示目录: {demo_dir}")
    return demo_dir


def demo_douyin_parser():
    """演示抖音解析器"""
    print("\n" + "=" * 40)
    print("演示1: 抖音链接解析")
    print("=" * 40)
    
    try:
        from src.material_hunter.douyin_parser import DouyinParser
        
        print("初始化抖音解析器...")
        parser = DouyinParser()
        
        # 测试不同的链接格式
        test_urls = [
            ("分享链接", "https://v.douyin.com/iLxY123456/"),
            ("视频链接", "https://www.douyin.com/video/7311234567890123456"),
        ]
        
        for url_type, url in test_urls:
            print(f"\n测试 {url_type}: {url}")
            result = parser.parse_url(url)
            
            if result["success"]:
                print(f"  ✅ 解析成功")
                print(f"     视频ID: {result['video_id']}")
                if result.get("metadata"):
                    metadata = result["metadata"]
                    print(f"     标题: {metadata.get('title', 'N/A')[:50]}...")
                    print(f"     作者: {metadata.get('author', {}).get('nickname', 'N/A')}")
            else:
                print(f"  ❌ 解析失败: {result.get('error')}")
        
        print("\n✅ 抖音解析器演示完成")
        return True
        
    except Exception as e:
        print(f"❌ 抖音解析器演示失败: {e}")
        return False


def demo_moviepy_editor():
    """演示视频编辑器"""
    print("\n" + "=" * 40)
    print("演示2: 视频编辑功能")
    print("=" * 40)
    
    try:
        from src.video_generator.moviepy_editor import MoviePyEditor
        
        print("初始化视频编辑器...")
        editor = MoviePyEditor()
        
        # 创建测试音频
        import numpy as np
        from scipy.io import wavfile
        
        temp_dir = Path(tempfile.mkdtemp())
        test_audio = temp_dir / "test_audio.wav"
        
        # 生成简单音频
        sample_rate = 44100
        duration = 3.0  # 3秒
        t = np.linspace(0, duration, int(sample_rate * duration))
        frequency = 440  # A4音符
        audio_data = 0.3 * np.sin(2 * np.pi * frequency * t)
        audio_data = (audio_data * 32767).astype(np.int16)
        
        wavfile.write(test_audio, sample_rate, audio_data)
        print(f"创建测试音频: {test_audio}")
        
        # 测试视频创建
        test_video = temp_dir / "test_video.mp4"
        test_text = "这是一个演示视频字幕，展示全自动化AI口播系统的视频编辑功能。"
        
        print("创建演示视频...")
        
        try:
            from src.video_generator.moviepy_editor import create_video_with_subtitles
            
            result = create_video_with_subtitles(
                audio_path=str(test_audio),
                text=test_text,
                output_path=str(test_video),
                add_bgm=False,  # 演示时不添加背景音乐
                video_options={
                    "background_type": "color",
                    "bg_color": (30, 30, 40),
                    "resolution": (720, 1280)  # 较小分辨率用于演示
                },
                subtitle_options={
                    "font_color": "white",
                    "bg_color": "black",
                    "bg_opacity": 0.7,
                    "position": "bottom",
                    "font_size": 40
                }
            )
            
            if result["success"]:
                print(f"  ✅ 视频创建成功")
                print(f"     输出路径: {result['output_path']}")
                
                # 检查文件是否存在
                if Path(result['output_path']).exists():
                    file_size = Path(result['output_path']).stat().st_size
                    print(f"     文件大小: {file_size // 1024}KB")
            else:
                print(f"  ❌ 视频创建失败: {result.get('error')}")
        
        except Exception as e:
            print(f"  ⚠️  视频创建警告: {e}")
            print("  (MoviePy可能需要额外的系统依赖)")
        
        # 清理临时文件
        import shutil
        shutil.rmtree(temp_dir)
        
        print("\n✅ 视频编辑器演示完成")
        return True
        
    except ImportError as e:
        print(f"❌ 视频编辑器演示失败 (缺少依赖): {e}")
        print("请安装: pip install moviepy scipy numpy")
        return False
    except Exception as e:
        print(f"❌ 视频编辑器演示失败: {e}")
        return False


def demo_social_media_publisher():
    """演示社交媒体发布器"""
    print("\n" + "=" * 40)
    print("演示3: 社交媒体发布功能")
    print("=" * 40)
    
    try:
        from src.publisher.social_media_publisher import SocialMediaPublisher
        
        print("初始化社交媒体发布器...")
        publisher = SocialMediaPublisher(headless=True)
        
        # 创建测试视频文件
        demo_dir = project_root / "demo_output"
        test_video = demo_dir / "demo_video.mp4"
        
        if not test_video.exists():
            # 创建一个简单的演示视频文件
            with open(test_video, "wb") as f:
                f.write(b"Demo video content")
            print(f"创建测试视频文件: {test_video}")
        
        print("生成发布包...")
        result = publisher.prepare_publish_package(
            video_path=str(test_video),
            title="演示视频标题",
            description="这是一个演示视频的描述内容，用于展示全自动化AI口播系统的发布功能。",
            tags=["演示", "AI口播", "自动化"],
            platforms=["douyin", "bilibili", "xiaohongshu"],
            output_dir=demo_dir / "publish_demo"
        )
        
        if result["success"]:
            print(f"  ✅ 发布包生成成功")
            print(f"     包目录: {result['package_dir']}")
            print(f"     支持平台: {', '.join(result['platforms'])}")
            
            # 检查生成的文件
            package_dir = Path(result["package_dir"])
            if package_dir.exists():
                files = list(package_dir.glob("*"))
                print(f"     生成文件: {len(files)}个")
                
                for file in files[:3]:  # 显示前3个文件
                    print(f"       - {file.name}")
            
            print("\n📋 发布包内容:")
            print("   1. 视频文件 (用于发布)")
            print("   2. 发布元数据 (JSON格式)")
            print("   3. 平台发布指南 (详细步骤)")
            print("   4. 发布辅助脚本 (交互式)")
        else:
            print(f"  ❌ 发布包生成失败: {result.get('error')}")
        
        print("\n✅ 社交媒体发布器演示完成")
        return True
        
    except Exception as e:
        print(f"❌ 社交媒体发布器演示失败: {e}")
        return False


def demo_full_pipeline():
    """演示完整流水线"""
    print("\n" + "=" * 40)
    print("演示4: 完整自动化流水线")
    print("=" * 40)
    
    try:
        from src.full_auto_pipeline import FullAutoPipeline
        
        print("初始化全自动化流水线...")
        pipeline = FullAutoPipeline()
        
        print("测试流水线组件:")
        
        # 测试工具函数
        test_functions = [
            ("文件名清理", lambda: pipeline._sanitize_filename("测试#@!文件名.mp4")),
            ("标签生成", lambda: pipeline._generate_tags("测试标题", "测试描述内容")),
            ("时间格式化", lambda: pipeline._format_time(3661)),
        ]
        
        for func_name, func in test_functions:
            try:
                result = func()
                print(f"  ✅ {func_name}: {result}")
            except Exception as e:
                print(f"  ❌ {func_name}失败: {e}")
        
        print("\n📋 流水线功能:")
        print("   1. 抖音链接解析 → 获取视频和元数据")
        print("   2. 视频下载 → 保存原始视频")
        print("   3. 文案提取 → 语音识别转文字")
        print("   4. 文案优化 → AI智能优化风格")
        print("   5. 音频生成 → 文字转语音")
        print("   6. 视频制作 → 剪辑+字幕+背景音乐")
        print("   7. 发布准备 → 多平台指南生成")
        
        print("\n⚠️  注意: 完整流水线演示需要:")
        print("   - 有效的抖音链接")
        print("   - 网络连接（用于API调用）")
        print("   - 足够的系统资源")
        
        print("\n✅ 完整流水线演示完成（组件测试）")
        return True
        
    except Exception as e:
        print(f"❌ 完整流水线演示失败: {e}")
        return False


def demo_installation_check():
    """演示安装检查"""
    print("\n" + "=" * 40)
    print("演示5: 系统安装检查")
    print("=" * 40)
    
    print("检查Python环境...")
    
    # 检查Python版本
    import sys
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    print(f"  Python版本: {python_version}")
    
    # 检查关键依赖
    print("\n检查关键依赖:")
    
    dependencies = [
        ("moviepy", "视频编辑"),
        ("requests", "网络请求"),
        ("selenium", "浏览器自动化"),
        ("loguru", "日志记录"),
        ("yt_dlp", "视频下载"),
        ("pydub", "音频处理"),
    ]
    
    all_installed = True
    for package, description in dependencies:
        try:
            __import__(package)
            print(f"  ✅ {package} - {description}")
        except ImportError:
            print(f"  ❌ {package} - {description} (未安装)")
            all_installed = False
    
    # 检查系统工具
    print("\n检查系统工具:")
    
    import shutil
    system_tools = [
        ("ffmpeg", "视频处理工具"),
        ("git", "版本控制"),
    ]
    
    for tool, description in system_tools:
        if shutil.which(tool):
            print(f"  ✅ {tool} - {description}")
        else:
            print(f"  ⚠️  {tool} - {description} (未找到)")
    
    print(f"\n✅ 系统检查完成: {'所有依赖已安装' if all_installed else '部分依赖缺失'}")
    return all_installed


def show_usage_examples():
    """显示使用示例"""
    print("\n" + "=" * 40)
    print("使用示例")
    print("=" * 40)
    
    examples = """
🎯 示例1: 交互模式
    python main_full_auto.py
    
    按照提示:
    1. 选择"运行完整流程"
    2. 输入抖音链接
    3. 选择发布平台
    4. 选择文案和视频风格
    5. 等待流程完成
    6. 按照指南手动发布

🎯 示例2: 命令行模式
    python main_full_auto.py --url "抖音链接" \\
      --platforms douyin,bilibili,xiaohongshu \\
      --style viral \\
      --video-style modern

🎯 示例3: Python代码调用
    from src.full_auto_pipeline import run_full_auto_pipeline
    
    result = run_full_auto_pipeline(
        douyin_url="抖音链接",
        target_platforms=["douyin", "bilibili", "xiaohongshu"],
        style="viral",
        video_style="modern"
    )
    
    if result["status"] == "completed":
        print(f"流程完成！输出目录: {result['work_dir']}")

🎯 示例4: 测试系统
    python test_full_auto.py
    
🎯 示例5: 管理命令
    ./manage_full_auto.sh start     # 启动系统
    ./manage_full_auto.sh test      # 测试系统
    ./manage_full_auto.sh clean     # 清理文件
    """
    
    print(examples)


def main():
    """主演示函数"""
    try:
        # 设置环境
        demo_dir = setup_demo_environment()
        
        # 运行各个演示
        results = []
        
        print("\n🚀 开始系统演示...")
        
        results.append(("抖音解析器", demo_douyin_parser()))
        results.append(("视频编辑器", demo_moviepy_editor()))
        results.append(("社交媒体发布器", demo_social_media_publisher()))
        results.append(("完整流水线", demo_full_pipeline()))
        results.append(("安装检查", demo_installation_check()))
        
        # 汇总结果
        print("\n" + "=" * 60)
        print("演示结果汇总")
        print("=" * 60)
        
        passed = 0
        total = len(results)
        
        for demo_name, result in results:
            status = "✅ 通过" if result else "❌ 失败"
            print(f"{demo_name:20} {status}")
            if result:
                passed += 1
        
        print(f"\n总演示: {total}个，通过: {passed}个，失败: {total-passed}个")
        
        # 显示使用示例
        show_usage_examples()
        
        # 显示下一步建议
        print("\n" + "=" * 60)
        print("下一步建议")
        print("=" * 60)
        
        if passed >= 3:  # 至少通过3个演示
            print("🎉 系统演示基本成功！可以开始使用全自动化AI口播系统。")
            print("\n建议步骤:")
            print("  1. 配置API密钥: 编辑 .env.full-auto 文件")
            print("  2. 启动系统: ./start_full_auto.sh")
            print("  3. 使用真实抖音链接进行测试")
            print("  4. 查看生成的发布指南并手动发布")
        else:
            print("⚠️  系统演示存在问题，请检查:")
            print("  1. 依赖安装: pip install -r requirements-full-auto.txt")
            print("  2. 系统工具: 安装 ffmpeg, git 等")
            print("  3. 权限问题: 确保有足够的权限")
            print("  4. 网络连接: 确保可以访问外部资源")
        
        print(f"\n演示输出目录: {demo_dir}")
        print("详细文档: README_FULL_AUTO.md")
        
        return passed >= 3
        
    except KeyboardInterrupt:
        print("\n\n演示被用户中断")
        return False
    except Exception as e:
        print(f"\n❌ 演示过程异常: {e}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)