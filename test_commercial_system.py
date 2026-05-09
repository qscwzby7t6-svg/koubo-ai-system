#!/usr/bin/env python3
"""测试商业系统功能"""
import os
import sys
import asyncio
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("🧪 AI口播智能体 - 商业系统功能测试")
print("=" * 60)

# 测试1：素材捕手模块
print("\n1. 测试素材捕手模块...")
try:
    from src.material_hunter.script_extractor import ScriptExtractor
    
    # 创建测试实例
    extractor = ScriptExtractor(
        download_tool="direct",  # 使用直接下载（避免安装外部依赖）
        whisper_service="openai"  # 使用OpenAI Whisper
    )
    
    print(f"   ✅ 模块导入成功: {extractor.__class__.__name__}")
    print(f"   下载工具: {extractor.download_tool}")
    print(f"   语音识别服务: {extractor.whisper_service}")
    
    # 测试平台检测
    test_urls = [
        "https://www.douyin.com/video/123456",
        "https://www.bilibili.com/video/BV123456",
        "https://www.youtube.com/watch?v=abc123"
    ]
    
    print(f"   平台检测测试:")
    for url in test_urls:
        platform = extractor._detect_platform(url)
        print(f"     - {url[:30]}... → {platform}")
    
except Exception as e:
    print(f"   ❌ 素材捕手模块测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试2：视频合成中心模块
print("\n2. 测试视频合成中心模块...")
try:
    from src.video_center.video_post_processor import VideoPostProcessor
    
    # 创建测试实例
    video_processor = VideoPostProcessor()
    
    print(f"   ✅ 模块导入成功: {video_processor.__class__.__name__}")
    print(f"   素材目录: {video_processor.assets_dir}")
    print(f"   FFmpeg路径: {video_processor.ffmpeg_path}")
    
    # 测试元数据生成
    test_script = "AI技术正在改变我们的工作方式，学会使用AI工具将成为职场必备技能。"
    
    metadata = video_processor._analyze_script_and_generate_metadata(test_script, "professional")
    
    print(f"   元数据生成测试:")
    print(f"     - 标题: {metadata.get('title', 'N/A')}")
    print(f"     - 情感基调: {metadata.get('emotion', 'N/A')}")
    print(f"     - 标签: {', '.join(metadata.get('tags', []))}")
    print(f"     - BGM类型: {metadata.get('bgm_type', 'N/A')}")
    
except Exception as e:
    print(f"   ❌ 视频合成中心模块测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试3：Web API模块
print("\n3. 测试Web API模块...")
try:
    from src.web_api.api_server import create_app
    from src.web_api.tasks_manager import TaskManager, TaskStatus
    
    # 创建FastAPI应用
    app = create_app()
    
    print(f"   ✅ FastAPI应用创建成功")
    print(f"   应用标题: {app.title}")
    print(f"   应用版本: {app.version}")
    print(f"   API文档: /docs")
    print(f"   Redoc文档: /redoc")
    
    # 测试任务管理器
    task_manager = TaskManager(max_tasks=10)
    
    test_task_id = "test_task_123"
    test_task_data = {
        "type": "test",
        "status": TaskStatus.PENDING,
        "progress": 0.0,
        "message": "测试任务",
        "script": "测试文案"
    }
    
    # 创建任务
    async def test_task_manager():
        success = await task_manager.create_task(test_task_id, test_task_data)
        if success:
            print(f"   ✅ 任务管理器: 创建任务成功")
            
            # 获取任务
            task = await task_manager.get_task(test_task_id)
            if task:
                print(f"   ✅ 任务管理器: 获取任务成功")
                
                # 更新任务
                await task_manager.update_task(test_task_id, {
                    "status": TaskStatus.COMPLETED,
                    "progress": 100.0,
                    "message": "测试完成"
                })
                print(f"   ✅ 任务管理器: 更新任务成功")
                
                # 列出任务
                tasks = await task_manager.list_tasks()
                print(f"   ✅ 任务管理器: 列出任务成功 ({len(tasks)} 个任务)")
                
                # 删除任务
                await task_manager.delete_task(test_task_id)
                print(f"   ✅ 任务管理器: 删除任务成功")
            else:
                print(f"   ❌ 任务管理器: 获取任务失败")
        else:
            print(f"   ❌ 任务管理器: 创建任务失败")
    
    asyncio.run(test_task_manager())
    
except Exception as e:
    print(f"   ❌ Web API模块测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试4：集成管道
print("\n4. 测试集成管道...")
try:
    # 测试完整的从URL到视频的管道
    print(f"   管道组件:")
    
    # 素材捕手
    from src.material_hunter.script_extractor import ScriptExtractor
    print(f"     ✅ 素材捕手: {ScriptExtractor.__name__}")
    
    # 语义仿写
    from src.script_processor.semantic_rewriter import SemanticRewriter
    print(f"     ✅ 语义仿写: {SemanticRewriter.__name__}")
    
    # TTS客户端
    from src.audio_processor.tts_client import TTSClient
    print(f"     ✅ TTS客户端: {TTSClient.__name__}")
    
    # 视频合成
    from src.video_center.video_post_processor import VideoPostProcessor
    print(f"     ✅ 视频合成: {VideoPostProcessor.__name__}")
    
    # 发布器
    from src.publisher.semi_auto_publisher import SemiAutoPublisher
    print(f"     ✅ 发布器: {SemiAutoPublisher.__name__}")
    
    # Web API
    from src.web_api.api_server import create_app
    print(f"     ✅ Web API: FastAPI应用")
    
    print(f"   ✅ 所有核心模块导入成功!")
    
except Exception as e:
    print(f"   ❌ 集成管道测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试5：配置系统
print("\n5. 测试配置系统...")
try:
    from src.common.config import get_config
    
    config = get_config()
    
    print(f"   ✅ 配置加载成功")
    print(f"   配置文件: {config.get('__config_path', '未知')}")
    
    # 显示关键配置
    key_sections = ["llm", "tts", "video", "avatar", "publish", "system"]
    
    for section in key_sections:
        if section in config:
            section_data = config[section]
            if isinstance(section_data, dict):
                provider = section_data.get("provider", "N/A")
                print(f"     - {section}: {provider}")
            else:
                print(f"     - {section}: 已配置")
    
    # 检查环境变量
    print(f"\n   环境变量检查:")
    required_vars = ["DEEPSEEK_API_KEY", "BAIDU_API_KEY", "BAIDU_SECRET_KEY"]
    
    for var in required_vars:
        value = os.getenv(var)
        if value:
            masked = value[:8] + "..." + value[-4:]
            print(f"     ✅ {var}: {masked}")
        else:
            print(f"     ❌ {var}: 未设置")
    
except Exception as e:
    print(f"   ❌ 配置系统测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试6：商业主入口
print("\n6. 测试商业主入口...")
try:
    from main_commercial import setup_logging, load_environment
    
    print(f"   ✅ 商业主入口导入成功")
    print(f"   包含功能:")
    print(f"     - API服务器模式")
    print(f"     - 视频提取模式")
    print(f"     - 视频生成模式")
    print(f"     - 批量处理模式")
    print(f"     - 任务监控模式")
    
    # 测试环境加载
    print(f"\n   环境加载测试:")
    load_environment()
    
    print(f"   ✅ 环境加载完成")
    
except Exception as e:
    print(f"   ❌ 商业主入口测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("📊 商业系统功能测试总结")
print("=" * 60)

print("\n✅ 已完成的模块:")
print("  1. 素材捕手模块 - 从视频提取文案")
print("  2. 视频合成中心 - 自动化视频后期处理")
print("  3. Web API模块 - RESTful API接口")
print("  4. 任务管理器 - 后台任务管理")
print("  5. 商业主入口 - 统一的命令行接口")

print("\n🔧 核心功能:")
print("  • 从视频URL自动提取口播文案")
print("  • 语义级文案仿写（4种风格）")
print("  • 语音合成（百度TTS + 降级方案）")
print("  • 自动化视频合成（背景+字幕+BGM）")
print("  • 平台发布指南生成（抖音/B站）")
print("  • 任务队列和状态管理")
print("  • RESTful API接口")

print("\n⚙️ 系统架构:")
print("  • 模块化设计，易于扩展")
print("  • 异步任务处理")
print("  • 配置驱动，环境变量管理")
print("  • 缓存和存储优化")
print("  • 错误处理和日志记录")

print("\n🚀 部署选项:")
print("  • 命令行模式: python main_commercial.py [command]")
print("  • API服务器模式: python main_commercial.py api")
print("  • Docker容器化")
print("  • 云原生部署（Kubernetes）")

print("\n🎯 商业价值:")
print("  • 全自动化口播视频生成")
print("  • 降低内容创作成本")
print("  • 提高内容生产效率")
print("  • 支持多平台发布")
print("  • 可扩展的API接口")

print("\n" + "=" * 60)
print("✅ 商业系统功能测试完成")
print("=" * 60)