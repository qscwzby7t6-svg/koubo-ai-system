#!/usr/bin/env python3
"""
AI口播智能体 - 商业进化版 v2.1.0

集成了三大进化功能：
1. 素材捕手（自动从视频提取文案）
2. 视频合成中心（自动视频剪辑）
3. Web API（商业产品接口）

更新说明 (v2.1.0):
- 新增输入长度保护机制，防止API 400错误
- 自动截断超长文本，确保API调用成功
- 详细错误提示，指导用户调整输入长度

用法:
1. API服务器模式:
   python main_commercial.py --api --host 0.0.0.0 --port 8000

2. 命令行提取模式:
   python main_commercial.py extract --url https://example.com/video --style casual

3. 命令行视频生成模式:
   python main_commercial.py video --script "你的文案" --style professional

4. 批处理模式:
   python main_commercial.py batch --input-file videos.txt --output-dir outputs/

5. 监控模式:
   python main_commercial.py monitor --interval 60
"""

import os
import sys
import json
import argparse
import asyncio
from pathlib import Path
from typing import List, Optional
from datetime import datetime

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.web_api.api_server import start_api_server
from src.material_hunter.script_extractor import extract_script_from_url
from src.script_processor.semantic_rewriter import SemanticRewriter
from src.video_center.video_post_processor import create_video_from_script
from src.web_api.tasks_manager import get_task_manager, TaskStatus


def setup_logging(level: str = "INFO"):
    """配置日志"""
    import loguru
    loguru.logger.remove()
    loguru.logger.add(
        sys.stderr,
        level=level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>"
    )


def load_environment():
    """加载环境变量"""
    from dotenv import load_dotenv
    
    # 尝试加载多个位置的.env文件
    env_files = [
        project_root / ".env",
        project_root / ".env.local",
        project_root / ".env.production",
    ]
    
    for env_file in env_files:
        if env_file.exists():
            load_dotenv(env_file)
            print(f"📄 加载环境变量: {env_file}")
            break
    else:
        print("⚠️  未找到.env文件，使用默认环境变量")
    
    # 检查必需API密钥
    required_keys = [
        "DEEPSEEK_API_KEY",
        "BAIDU_API_KEY",
        "BAIDU_SECRET_KEY"
    ]
    
    missing_keys = []
    for key in required_keys:
        if not os.getenv(key):
            missing_keys.append(key)
    
    if missing_keys:
        print(f"⚠️  API密钥缺失: {', '.join(missing_keys)}")
        print("   某些功能可能无法正常工作")
    else:
        print("✅ 所有必需API密钥已配置")


async def extract_video_script(url: str, style: str = "casual", auto_rewrite: bool = True):
    """从视频提取文案"""
    print(f"🎬 开始提取视频文案...")
    print(f"   视频链接: {url}")
    print(f"   目标风格: {style}")
    print(f"   自动仿写: {'是' if auto_rewrite else '否'}")
    
    try:
        result = extract_script_from_url(url)
        
        if not result["success"]:
            print(f"❌ 提取失败: {result.get('error', '未知错误')}")
            return None
        
        print(f"✅ 文案提取成功!")
        print(f"   平台: {result.get('platform', 'unknown')}")
        print(f"   时长: {result.get('duration', 0):.1f}秒")
        print(f"   原始文本长度: {len(result.get('original_text', ''))}字符")
        print(f"   优化文本长度: {len(result.get('optimized_text', ''))}字符")
        
        # 如果需要自动仿写
        final_text = result["optimized_text"]
        
        if auto_rewrite:
            print(f"🔄 进行语义仿写...")
            rewriter = SemanticRewriter()
            rewrite_result = rewriter.rewrite(final_text, style=style)
            
            if rewrite_result and "rewritten" in rewrite_result:
                final_text = rewrite_result["rewritten"]
                print(f"✅ 语义仿写完成!")
                print(f"   改写后长度: {rewrite_result.get('rewritten_length', 0)}字符")
        
        # 保存结果
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_dir = project_root / "outputs" / f"extract_{timestamp}"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # 保存最终文案
        script_file = output_dir / "final_script.txt"
        script_file.write_text(final_text, encoding="utf-8")
        
        # 保存完整结果
        result_file = output_dir / "extraction_result.json"
        result["final_text"] = final_text
        result["style"] = style
        result_file.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        
        print(f"📁 结果已保存到: {output_dir}")
        print(f"   文案文件: {script_file}")
        print(f"   完整结果: {result_file}")
        
        # 显示文案预览
        print(f"\n📝 最终文案预览:")
        print("-" * 50)
        print(final_text[:500] + "..." if len(final_text) > 500 else final_text)
        print("-" * 50)
        
        return {
            "output_dir": str(output_dir),
            "script": final_text,
            "metadata": result
        }
        
    except Exception as e:
        print(f"❌ 处理失败: {e}")
        import traceback
        traceback.print_exc()
        return None


async def generate_video(script: str, style: str = "casual", **kwargs):
    """生成完整视频"""
    print(f"🎥 开始生成视频...")
    print(f"   文案长度: {len(script)}字符")
    print(f"   视频风格: {style}")
    
    try:
        # 创建输出目录
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_dir = project_root / "outputs" / f"video_{timestamp}"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_path = output_dir / "final_video.mp4"
        
        # 生成视频
        result = create_video_from_script(
            script=script,
            style=style,
            output_path=str(output_path),
            **kwargs
        )
        
        if not result["success"]:
            print(f"❌ 视频生成失败: {result.get('error', '未知错误')}")
            return None
        
        print(f"✅ 视频生成成功!")
        print(f"   输出文件: {result.get('video_path')}")
        print(f"   音频文件: {result.get('audio_path')}")
        print(f"   字幕文件: {result.get('subtitle_path', '无')}")
        print(f"   背景音乐: {result.get('bgm_path', '无')}")
        print(f"   视频标题: {result.get('title', 'AI口播视频')}")
        print(f"   视频描述: {result.get('description', '')[:100]}...")
        
        # 保存元数据
        metadata_file = output_dir / "video_metadata.json"
        metadata_file.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        
        print(f"\n📁 视频文件: {result['video_path']}")
        print(f"   元数据: {metadata_file}")
        
        return result
        
    except Exception as e:
        print(f"❌ 视频生成失败: {e}")
        import traceback
        traceback.print_exc()
        return None


async def batch_process(input_file: str, output_dir: Optional[str] = None, style: str = "casual"):
    """批量处理"""
    if not Path(input_file).exists():
        print(f"❌ 输入文件不存在: {input_file}")
        return
    
    # 读取文件
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    urls = [line.strip() for line in lines if line.strip() and not line.startswith('#')]
    
    print(f"📚 批量处理开始")
    print(f"   输入文件: {input_file}")
    print(f"   视频数量: {len(urls)}")
    print(f"   目标风格: {style}")
    
    # 创建输出目录
    if output_dir:
        output_base = Path(output_dir)
    else:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_base = project_root / "outputs" / f"batch_{timestamp}"
    
    output_base.mkdir(parents=True, exist_ok=True)
    
    results = []
    
    for i, url in enumerate(urls):
        print(f"\n[{i+1}/{len(urls)}] 处理: {url[:50]}...")
        
        try:
            # 提取文案
            result = await extract_video_script(url, style=style, auto_rewrite=True)
            
            if result:
                # 生成视频
                video_result = await generate_video(
                    script=result["script"],
                    style=style,
                    output_path=str(output_base / f"video_{i+1}.mp4")
                )
                
                if video_result:
                    results.append({
                        "url": url,
                        "extraction": result,
                        "video": video_result,
                        "success": True
                    })
                else:
                    results.append({
                        "url": url,
                        "extraction": result,
                        "video": None,
                        "success": False,
                        "error": "视频生成失败"
                    })
            else:
                results.append({
                    "url": url,
                    "extraction": None,
                    "video": None,
                    "success": False,
                    "error": "文案提取失败"
                })
                
        except Exception as e:
            print(f"❌ 处理失败: {e}")
            results.append({
                "url": url,
                "extraction": None,
                "video": None,
                "success": False,
                "error": str(e)
            })
    
    # 保存批量处理结果
    summary_file = output_base / "batch_summary.json"
    summary_file.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    
    # 统计结果
    success_count = sum(1 for r in results if r["success"])
    
    print(f"\n📊 批量处理完成!")
    print(f"   成功: {success_count}/{len(urls)}")
    print(f"   失败: {len(urls) - success_count}/{len(urls)}")
    print(f"   输出目录: {output_base}")
    print(f"   结果汇总: {summary_file}")


async def monitor_tasks(interval: int = 60):
    """监控任务状态"""
    print(f"📊 开始监控任务状态...")
    print(f"   检查间隔: {interval}秒")
    print(f"   按 Ctrl+C 停止监控")
    
    task_manager = get_task_manager()
    
    try:
        while True:
            # 清理过期任务
            cleaned = await task_manager.cleanup()
            if cleaned > 0:
                print(f"🗑️  清理了 {cleaned} 个过期任务")
            
            # 获取统计信息
            stats = await task_manager.get_statistics()
            
            print(f"\n📈 任务统计 ({datetime.now().strftime('%H:%M:%S')}):")
            print(f"   总任务数: {stats['total']}")
            print(f"   24小时内: {stats['recent_24h']}")
            
            # 按状态显示
            print(f"   状态分布:")
            for status, count in stats.get('by_status', {}).items():
                print(f"     - {status}: {count}")
            
            # 按类型显示
            print(f"   类型分布:")
            for task_type, count in stats.get('by_type', {}).items():
                print(f"     - {task_type}: {count}")
            
            if stats['avg_duration'] > 0:
                print(f"   平均处理时长: {stats['avg_duration']:.1f}秒")
            
            # 等待下一次检查
            await asyncio.sleep(interval)
            
    except KeyboardInterrupt:
        print("\n👋 监控已停止")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="AI口播智能体 - 商业进化版")
    subparsers = parser.add_subparsers(dest="command", help="命令")
    
    # API服务器模式
    api_parser = subparsers.add_parser("api", help="启动API服务器")
    api_parser.add_argument("--host", default="0.0.0.0", help="服务器地址")
    api_parser.add_argument("--port", type=int, default=8000, help="服务器端口")
    api_parser.add_argument("--reload", action="store_true", help="开发模式自动重载")
    
    # 提取模式
    extract_parser = subparsers.add_parser("extract", help="从视频提取文案")
    extract_parser.add_argument("--url", required=True, help="视频链接")
    extract_parser.add_argument("--style", default="casual", 
                               choices=["viral", "professional", "casual", "educational"],
                               help="仿写风格")
    extract_parser.add_argument("--no-rewrite", action="store_true", 
                               help="不进行自动仿写")
    
    # 视频生成模式
    video_parser = subparsers.add_parser("video", help="生成完整视频")
    video_parser.add_argument("--script", required=True, help="口播文案")
    video_parser.add_argument("--style", default="casual", help="视频风格")
    video_parser.add_argument("--voice", help="TTS声音ID")
    video_parser.add_argument("--avatar", help="数字人视频路径")
    video_parser.add_argument("--no-bgm", action="store_true", help="不添加背景音乐")
    video_parser.add_argument("--no-subtitle", action="store_true", help="不添加字幕")
    
    # 批处理模式
    batch_parser = subparsers.add_parser("batch", help="批量处理视频")
    batch_parser.add_argument("--input-file", required=True, help="输入文件（每行一个视频链接）")
    batch_parser.add_argument("--output-dir", help="输出目录")
    batch_parser.add_argument("--style", default="casual", help="视频风格")
    
    # 监控模式
    monitor_parser = subparsers.add_parser("monitor", help="监控任务状态")
    monitor_parser.add_argument("--interval", type=int, default=60, help="检查间隔（秒）")
    
    # 如果没有提供命令，显示帮助
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(1)
    
    args = parser.parse_args()
    
    # 设置日志
    setup_logging()
    
    # 加载环境变量
    load_environment()
    
    # 执行命令
    try:
        if args.command == "api":
            print(f"🚀 启动API服务器...")
            print(f"   地址: http://{args.host}:{args.port}")
            print(f"   文档: http://{args.host}:{args.port}/docs")
            print(f"   Redoc: http://{args.host}:{args.port}/redoc")
            print(f"   🚀 按 Ctrl+C 停止服务器")
            
            # 启动API服务器
            start_api_server(host=args.host, port=args.port)
            
        elif args.command == "extract":
            asyncio.run(extract_video_script(
                url=args.url,
                style=args.style,
                auto_rewrite=not args.no_rewrite
            ))
            
        elif args.command == "video":
            asyncio.run(generate_video(
                script=args.script,
                style=args.style,
                voice=args.voice,
                avatar_video_path=args.avatar,
                bgm_enabled=not args.no_bgm,
                subtitle_enabled=not args.no_subtitle
            ))
            
        elif args.command == "batch":
            asyncio.run(batch_process(
                input_file=args.input_file,
                output_dir=args.output_dir,
                style=args.style
            ))
            
        elif args.command == "monitor":
            asyncio.run(monitor_tasks(interval=args.interval))
            
        else:
            parser.print_help()
            
    except KeyboardInterrupt:
        print("\n👋 程序已停止")
    except Exception as e:
        print(f"\n❌ 程序执行出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()