#!/usr/bin/env python3
"""
AI口播智能体 - 主入口脚本

支持命令行和API两种模式运行

用法:
1. 命令行模式:
   python main.py --text "你的文案" --style casual --voice default

2. API模式:
   python main.py --api --host 0.0.0.0 --port 8000

3. 批量处理模式:
   python main.py --input-file scripts.txt --output-dir outputs/

4. 测试模式:
   python main.py --test
"""

import os
import sys
import json
import argparse
import logging
from pathlib import Path
from typing import Optional, List

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.pipeline import run_from_text, KouboAIPipeline
from src.common.config import get_config

def setup_logging(level: str = "INFO") -> None:
    """配置日志"""
    import loguru
    loguru.logger.remove()
    loguru.logger.add(
        sys.stderr,
        level=level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>"
    )

def load_api_keys() -> bool:
    """加载环境变量中的API密钥"""
    # 从可能的配置文件加载API密钥
    env_file = project_root / ".env"
    if env_file.exists():
        try:
            from dotenv import load_dotenv
            load_dotenv(env_file)
        except ImportError:
            pass
    
    # 检查必需API密钥
    required_keys = {
        "DEEPSEEK_API_KEY": "DeepSeek API密钥（用于文案改写）",
        "FISH_AUDIO_API_KEY": "Fish Audio API密钥（用于语音合成）",
        "HEYGEN_API_KEY": "HeyGen API密钥（用于数字人生成）"
    }
    
    missing_keys = []
    for key, desc in required_keys.items():
        if not os.getenv(key):
            missing_keys.append((key, desc))
    
    if missing_keys:
        print("\n⚠️  API密钥缺失警告：")
        for key, desc in missing_keys:
            print(f"  • {key}: {desc}")
        print("\n您可以：")
        print("  1. 在 .env 文件中设置（参见 .env.example）")
        print("  2. 设置环境变量")
        print("  3. 某些功能将使用降级方案（如edge-tts）")
        print()
        return False
    else:
        print("✅ 所有API密钥已配置")
        return True

def run_cli_mode(args) -> None:
    """命令行模式"""
    print(f"🎙️ AI口播智能体 - 命令行模式")
    print("=" * 50)
    
    # 检查API密钥
    load_api_keys()
    
    # 创建流水线
    pipeline = KouboAIPipeline()
    
    # 运行流水线
    result = pipeline.run(
        original_text=args.text,
        style=args.style,
        voice=args.voice,
        avatar_id=args.avatar_id,
        output_dir=args.output_dir,
        platforms=args.platforms.split(",") if args.platforms else None
    )
    
    # 输出结果
    print("\n" + "=" * 50)
    print("🎉 处理完成！")
    print("=" * 50)
    
    if result["status"] == "completed":
        print(f"输出目录: {result['output_dir']}")
        print("\n处理步骤:")
        for step_name, step_info in result["steps"].items():
            status_icon = "✅" if step_info["status"] == "done" else "⚠️" if step_info["status"] == "skipped" else "❌"
            print(f"  {status_icon} {step_name}: {step_info['status']}")
            if "output" in step_info and step_info["output"]:
                print(f"    输出: {step_info['output']}")
        print(f"\n最终视频: {result['steps']['post_process'].get('output') or result['steps']['avatar'].get('output')}")
        
        # 显示发布包路径
        publish_path = result["steps"]["publish"]["output"]
        if Path(publish_path).exists():
            print(f"发布包: {publish_path}")
            print("\n使用说明:")
            print("1. 查看发布包中的指南文件")
            print("2. 按照指南手动发布到对应平台")
    else:
        print(f"❌ 处理失败: {result.get('error', '未知错误')}")

def run_batch_mode(args) -> None:
    """批量处理模式"""
    print(f"📚 AI口播智能体 - 批量处理模式")
    print("=" * 50)
    
    if not args.input_file or not Path(args.input_file).exists():
        print(f"❌ 输入文件不存在: {args.input_file}")
        return
    
    # 读取文本文件
    with open(args.input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    texts = [line.strip() for line in lines if line.strip()]
    print(f"📄 共找到 {len(texts)} 个文案")
    
    # 创建输出目录
    output_dir = Path(args.output_dir or f"{project_root}/outputs/batch_{Path(args.input_file).stem}")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    results = []
    for i, text in enumerate(texts):
        print(f"\n处理第 {i+1}/{len(texts)} 个文案...")
        print(f"文案: {text[:50]}...")
        
        result = run_from_text(
            text=text,
            style=args.style,
            output_dir=str(output_dir / f"item_{i+1}"),
            platforms=args.platforms.split(",") if args.platforms else None
        )
        
        results.append({
            "text": text,
            "result": result
        })
        
        print(f"状态: {result['status']}")
    
    # 保存批量处理结果
    summary_path = output_dir / "batch_summary.json"
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n📊 批量处理完成！")
    print(f"结果汇总: {summary_path}")

def run_test_mode() -> None:
    """测试模式"""
    print(f"🧪 AI口播智能体 - 测试模式")
    print("=" * 50)
    
    print("1. 测试配置文件加载...")
    try:
        config = get_config()
        print(f"   ✅ 配置加载成功: {list(config.keys())}")
    except Exception as e:
        print(f"   ❌ 配置加载失败: {e}")
    
    print("\n2. 测试API密钥...")
    keys_loaded = load_api_keys()
    
    print("\n3. 测试流水线初始化...")
    try:
        pipeline = KouboAIPipeline()
        print("   ✅ 流水线初始化成功")
    except Exception as e:
        print(f"   ❌ 流水线初始化失败: {e}")
        return
    
    print("\n4. 测试简短文案处理...")
    test_text = "大家好，欢迎来到我的频道。今天我们来聊聊AI技术的发展趋势。"
    print(f"   测试文案: {test_text}")
    
    try:
        result = pipeline.run(
            original_text=test_text,
            style="casual",
            output_dir=f"{project_root}/outputs/test_run"
        )
        print(f"   处理状态: {result['status']}")
        
        if result["status"] == "completed":
            print("   ✅ 测试成功完成！")
            print(f"   输出目录: {result['output_dir']}")
        else:
            print(f"   ❌ 测试失败: {result.get('error', '未知错误')}")
    except Exception as e:
        print(f"   ❌ 测试执行失败: {e}")

def run_api_mode(args) -> None:
    """启动API服务器"""
    print(f"🌐 AI口播智能体 - API服务器模式")
    print("=" * 50)
    
    from fastapi import FastAPI, HTTPException
    from pydantic import BaseModel
    import uvicorn
    
    app = FastAPI(title="AI口播智能体 API", version="1.0.0")
    
    class ProcessRequest(BaseModel):
        text: str
        style: str = "casual"
        voice: Optional[str] = None
        avatar_id: Optional[str] = None
        platforms: Optional[List[str]] = None
    
    class ProcessResponse(BaseModel):
        status: str
        output_dir: str
        steps: dict
        error: Optional[str] = None
    
    @app.get("/")
    async def root():
        return {"message": "AI口播智能体 API 服务器运行中", "version": "1.0.0"}
    
    @app.post("/process", response_model=ProcessResponse)
    async def process(request: ProcessRequest):
        """处理文案生成口播视频"""
        try:
            pipeline = KouboAIPipeline()
            result = pipeline.run(
                original_text=request.text,
                style=request.style,
                voice=request.voice,
                avatar_id=request.avatar_id,
                platforms=request.platforms
            )
            return result
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/health")
    async def health():
        """健康检查"""
        return {"status": "healthy", "timestamp": "timestamp"}
    
    print(f"服务器将在 http://{args.host}:{args.port} 启动")
    print("API端点:")
    print("  GET  /              - 服务器信息")
    print("  POST /process       - 处理文案")
    print("  GET  /health        - 健康检查")
    print("\n按 Ctrl+C 停止服务器")
    
    uvicorn.run(app, host=args.host, port=args.port)

def main():
    """主函数"""
    # 首先加载环境变量
    load_api_keys()
    
    parser = argparse.ArgumentParser(description="AI口播智能体 - 自动生成口播视频")
    subparsers = parser.add_subparsers(dest="mode", help="运行模式")
    
    # CLI模式
    cli_parser = subparsers.add_parser("cli", help="命令行模式（默认）")
    cli_parser.add_argument("--text", required=True, help="原始文案")
    cli_parser.add_argument("--style", default="casual", choices=["viral", "professional", "casual", "educational"], 
                           help="仿写风格")
    cli_parser.add_argument("--voice", help="TTS声音ID")
    cli_parser.add_argument("--avatar-id", help="数字人形象ID")
    cli_parser.add_argument("--output-dir", help="输出目录")
    cli_parser.add_argument("--platforms", help="发布平台，逗号分隔")
    
    # 批量模式
    batch_parser = subparsers.add_parser("batch", help="批量处理模式")
    batch_parser.add_argument("--input-file", required=True, help="输入文本文件")
    batch_parser.add_argument("--output-dir", help="输出目录")
    batch_parser.add_argument("--style", default="casual", help="仿写风格")
    batch_parser.add_argument("--platforms", help="发布平台")
    
    # 测试模式
    test_parser = subparsers.add_parser("test", help="测试模式")
    
    # API模式
    api_parser = subparsers.add_parser("api", help="API服务器模式")
    api_parser.add_argument("--host", default="0.0.0.0", help="服务器地址")
    api_parser.add_argument("--port", type=int, default=8000, help="服务器端口")
    
    # 设置默认模式
    parser.set_defaults(mode="cli")
    
    # 解析参数
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(1)
    
    args = parser.parse_args()
    
    # 设置日志
    setup_logging()
    
    # 根据模式执行
    try:
        if args.mode == "cli":
            run_cli_mode(args)
        elif args.mode == "batch":
            run_batch_mode(args)
        elif args.mode == "test":
            run_test_mode()
        elif args.mode == "api":
            run_api_mode(args)
        else:
            print(f"未知模式: {args.mode}")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n👋 用户中断，退出程序")
    except Exception as e:
        print(f"\n❌ 程序执行出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()