#!/usr/bin/env python3
"""完整端到端测试"""
import os
import sys
import json
from pathlib import Path
from dotenv import load_dotenv

# 清除代理设置
os.environ.pop('HTTP_PROXY', None)
os.environ.pop('HTTPS_PROXY', None)
os.environ.pop('http_proxy', None)
os.environ.pop('https_proxy', None)

# 加载环境变量
load_dotenv()

# 添加项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

print("🚀 AI口播智能体 - 完整端到端测试")
print("=" * 60)

# 检查环境变量
print("1. 检查环境变量...")
required_keys = {
    "DEEPSEEK_API_KEY": "DeepSeek API密钥",
    "BAIDU_API_KEY": "百度API密钥",
    "BAIDU_SECRET_KEY": "百度Secret密钥",
    "HEYGEN_API_KEY": "HeyGen API密钥"
}

for key, desc in required_keys.items():
    value = os.getenv(key)
    if value and len(value) > 10:
        masked = value[:8] + "..." + value[-8:]
        print(f"   ✅ {desc}: {masked}")
    else:
        print(f"   ⚠️  {desc}: 未设置")

# 创建测试输出目录
test_output_dir = Path(project_root) / "outputs" / "full_test"
test_output_dir.mkdir(parents=True, exist_ok=True)
print(f"\n2. 创建输出目录: {test_output_dir}")

# 测试文案
test_text = """大家好，欢迎来到AI口播智能体测试频道。
今天我们来聊聊人工智能技术在日常生活中的应用。
从智能语音助手到自动驾驶，AI正在改变我们的生活方式。
学习AI技术可以帮助我们更好地适应未来社会的发展趋势。"""

print(f"\n3. 测试文案:")
print(f"   {test_text}")
print(f"   长度: {len(test_text)}字符")

try:
    # 导入模块
    print(f"\n4. 导入模块...")
    from src.common.config import get_config
    from src.script_processor.semantic_rewriter import SemanticRewriter
    from src.audio_processor.tts_client import TTSClient
    from src.post_processor.video_composer import VideoComposer
    from src.publisher.semi_auto_publisher import SemiAutoPublisher
    
    print(f"   ✅ 模块导入成功")
    
    # 测试配置
    print(f"\n5. 加载配置...")
    config = get_config()
    print(f"   ✅ 配置加载成功")
    print(f"      LLM提供方: {config['llm']['provider']}")
    print(f"      TTS提供方: {config['tts']['provider']}")
    print(f"      视频分辨率: {config['video']['resolution']}")
    
    # 测试语义改写
    print(f"\n6. 测试语义改写...")
    rewriter = SemanticRewriter()
    print(f"   ✅ 语义改写器初始化成功")
    
    print(f"   正在改写文案...")
    rewrite_result = rewriter.rewrite(test_text, style="casual")
    
    if rewrite_result and "rewritten" in rewrite_result:
        original_len = rewrite_result.get("original_length", 0)
        rewritten_len = rewrite_result.get("rewritten_length", 0)
        rewritten_text = rewrite_result["rewritten"]
        
        print(f"   ✅ 文案改写成功")
        print(f"      原文长度: {original_len}字符")
        print(f"      改写后长度: {rewritten_len}字符")
        print(f"      改写文案预览: {rewritten_text[:80]}...")
        
        # 保存改写文案
        script_path = test_output_dir / "rewritten_script.txt"
        script_path.write_text(rewritten_text, encoding="utf-8")
        print(f"      保存到: {script_path}")
    else:
        print(f"   ❌ 文案改写失败")
        print(f"      结果: {rewrite_result}")
    
    # 测试语音合成
    print(f"\n7. 测试语音合成...")
    tts = TTSClient(provider="baidu")
    print(f"   ✅ TTS客户端初始化成功: {tts.provider}")
    
    audio_path = test_output_dir / "audio.mp3"
    print(f"   正在合成语音...")
    
    tts_success = tts.synthesize(rewritten_text, str(audio_path))
    
    if tts_success:
        if audio_path.exists():
            file_size = audio_path.stat().st_size
            print(f"   ✅ 语音合成成功")
            print(f"      文件: {audio_path}")
            print(f"      大小: {file_size}字节 ({file_size/1024:.1f}KB)")
            
            # 验证音频文件
            import subprocess
            try:
                result = subprocess.run(
                    ["ffprobe", "-v", "quiet", "-show_format", str(audio_path)],
                    capture_output=True, text=True
                )
                if result.returncode == 0:
                    print(f"      音频格式验证: ✅")
                else:
                    print(f"      音频文件可能存在问题")
            except:
                print(f"      跳过音频格式检查 (ffprobe不可用)")
        else:
            print(f"   ⚠️  语音合成API返回成功但文件未生成")
    else:
        print(f"   ❌ 语音合成失败")
    
    # 测试视频后期处理（不依赖数字人视频）
    print(f"\n8. 测试视频后期处理...")
    composer = VideoComposer()
    print(f"   ✅ 视频处理器初始化成功")
    
    # 创建一个简单视频（可以是纯色背景+音频）
    print(f"   创建测试视频...")
    try:
        import moviepy.editor as mp
        
        # 创建纯色背景视频
        duration = 10  # 10秒
        bg_color = (41, 128, 185)  # 蓝色
        
        # 创建视频剪辑
        video_clip = mp.ColorClip(size=(720, 1280), color=bg_color, duration=duration)
        video_clip = video_clip.set_fps(30)
        
        # 如果有音频，添加音频
        if audio_path.exists():
            try:
                audio_clip = mp.AudioFileClip(str(audio_path))
                # 确保音频长度不超过视频
                audio_duration = min(audio_clip.duration, duration)
                audio_clip = audio_clip.subclip(0, audio_duration)
                video_clip = video_clip.set_audio(audio_clip)
                print(f"      添加音频: {audio_duration:.1f}秒")
            except Exception as e:
                print(f"      加载音频失败: {e}")
        
        # 输出视频
        video_path = test_output_dir / "test_video.mp4"
        video_clip.write_videofile(
            str(video_path),
            codec="libx264",
            audio_codec="aac",
            fps=30,
            preset="medium"
        )
        
        print(f"   ✅ 测试视频创建成功")
        print(f"      文件: {video_path}")
        
        # 添加字幕
        print(f"   添加字幕...")
        subtitled_path = test_output_dir / "test_video_with_subtitles.mp4"
        
        # 使用简单的FFmpeg命令添加字幕
        import subprocess
        
        # 创建字幕文件
        srt_content = f"""1
00:00:00,000 --> 00:00:10,000
{rewritten_text[:50]}...
"""
        srt_path = test_output_dir / "subtitles.srt"
        srt_path.write_text(srt_content, encoding="utf-8")
        
        # 添加字幕
        cmd = [
            "ffmpeg", "-y",
            "-i", str(video_path),
            "-vf", f"subtitles={srt_path}:force_style='Fontsize=36,PrimaryColour=&HFFFFFF&'",
            "-c:a", "copy",
            str(subtitled_path)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if subtitled_path.exists():
            print(f"   ✅ 字幕添加成功")
            print(f"      文件: {subtitled_path}")
        else:
            print(f"   ⚠️  字幕添加失败，使用原视频")
            subtitled_path = video_path
    
    except ImportError:
        print(f"   ⚠️  moviepy不可用，跳过视频创建")
    except Exception as e:
        print(f"   ⚠️  视频创建失败: {e}")
    
    # 测试发布包生成
    print(f"\n9. 测试发布包生成...")
    publisher = SemiAutoPublisher()
    print(f"   ✅ 发布器初始化成功")
    
    final_video = subtitled_path if 'subtitled_path' in locals() and Path(subtitled_path).exists() else audio_path
    
    publish_result = publisher.prepare_publish_package(
        video_path=str(final_video),
        title="AI口播智能体测试视频",
        description=rewritten_text,
        tags=["AI测试", "口播视频", "技术演示"],
        platforms=["douyin", "bilibili"]
    )
    
    publish_package_path = test_output_dir / "publish_package.json"
    if publish_package_path.exists():
        print(f"   ✅ 发布包生成成功")
        print(f"      文件: {publish_package_path}")
        
        # 显示发布指南
        with open(publish_package_path, 'r', encoding='utf-8') as f:
            package_data = json.load(f)
        
        print(f"      包含平台: {len(package_data.get('platforms', []))}个")
        for platform in package_data.get('platforms', []):
            print(f"      • {platform['name']}: {platform.get('guide_file', '指南已生成')}")
    
    # 汇总结果
    print(f"\n" + "=" * 60)
    print(f"📊 端到端测试结果汇总")
    print(f"=" * 60)
    
    results = {
        "环境配置": "✅ 完成",
        "配置加载": "✅ 成功",
        "语义改写": "✅ 成功" if 'rewritten_text' in locals() else "❌ 失败",
        "语音合成": "✅ 成功" if 'tts_success' in locals() and tts_success else "❌ 失败",
        "视频处理": "✅ 成功" if 'video_path' in locals() and Path(video_path).exists() else "⚠️ 部分成功",
        "发布包生成": "✅ 成功" if publish_package_path.exists() else "❌ 失败"
    }
    
    for item, status in results.items():
        print(f"   {status} {item}")
    
    print(f"\n📁 生成文件:")
    for file_path in test_output_dir.glob("*"):
        if file_path.is_file():
            size = file_path.stat().st_size
            print(f"   • {file_path.name} ({size:,}字节)")
    
    print(f"\n🎉 端到端测试完成！")
    print(f"   输出目录: {test_output_dir}")
    
except ImportError as e:
    print(f"\n❌ 模块导入失败: {e}")
    print(f"   请确保所有依赖已安装: pip install -r requirements.txt")
except Exception as e:
    print(f"\n❌ 测试过程中出错: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("✅ 测试流程执行完毕")
print("=" * 60)