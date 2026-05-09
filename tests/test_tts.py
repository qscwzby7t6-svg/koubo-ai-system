"""TTS模块测试"""
import sys
import os
sys.path.insert(0, "/workspace/koubo-ai/src")
os.environ.setdefault("CONFIG_PATH", "/workspace/koubo-ai/config/settings.yaml")

from audio_processor.tts_client import TTSClient

def test_edge_tts():
    """测试Edge TTS（免费降级方案）"""
    print("测试Edge TTS语音合成...")
    
    tts = TTSClient(provider="edge_tts")
    
    test_text = "大家好，欢迎来到我的频道，今天我们来聊聊AI口播视频的制作方法。"
    output_path = "/workspace/koubo-ai/outputs/audio/test_tts.mp3"
    
    success = tts.synthesize(test_text, output_path, voice="zh-CN-XiaoxiaoNeural")
    
    if success and os.path.exists(output_path):
        file_size = os.path.getsize(output_path)
        print(f"✅ Edge TTS合成成功")
        print(f"   输出文件: {output_path}")
        print(f"   文件大小: {file_size} 字节")
    else:
        print("❌ Edge TTS合成失败")

if __name__ == "__main__":
    test_edge_tts()
