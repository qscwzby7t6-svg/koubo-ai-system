#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI口播智能体 - 单文件版本
适用于平板和手机，无需复杂安装
只需复制此文件，在Termux中运行即可
"""

import os
import sys
import json
import time
import logging
import requests
import subprocess
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime
import base64

# =============================================================================
# 配置部分 - 用户可以在这里修改
# =============================================================================

class Config:
    """AI口播智能体配置"""
    
    # API密钥 - 用户必须填写自己的密钥
    DEEPSEEK_API_KEY = "yourapikey"  # 替换为你的DeepSeek API密钥
    BAIDU_API_KEY = "yourapikey"     # 替换为你的百度API密钥
    BAIDU_SECRET_KEY = "yourapikey"  # 替换为你的百度密钥
    
    # 系统配置
    LOG_LEVEL = "INFO"
    OUTPUT_DIR = "./outputs"
    TEMP_DIR = "./temp"
    
    # API端点
    DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
    BAIDU_TOKEN_URL = "https://aip.baidubce.com/oauth/2.0/token"
    BAIDU_TTS_URL = "https://aip.baidubce.com/rpc/2.0/tts/v1/create"
    
    # 模型配置
    DEEPSEEK_MODEL = "deepseek-chat"
    
    @classmethod
    def check_api_keys(cls):
        """检查API密钥是否已配置"""
        issues = []
        if cls.DEEPSEEK_API_KEY == "yourapikey":
            issues.append("DeepSeek API密钥未配置")
        if cls.BAIDU_API_KEY == "yourapikey":
            issues.append("百度API密钥未配置")
        if cls.BAIDU_SECRET_KEY == "yourapikey":
            issues.append("百度密钥未配置")
        
        if issues:
            print("⚠️ 警告：以下API密钥未配置：")
            for issue in issues:
                print(f"  - {issue}")
            print("\n请在代码开头修改Config类中的API密钥")
            return False
        return True

# =============================================================================
# 日志系统
# =============================================================================

class ColorLogger:
    """彩色日志输出"""
    
    COLORS = {
        'INFO': '\033[92m',  # 绿色
        'WARNING': '\033[93m',  # 黄色
        'ERROR': '\033[91m',  # 红色
        'DEBUG': '\033[94m',  # 蓝色
        'RESET': '\033[0m',   # 重置
    }
    
    @classmethod
    def log(cls, level: str, message: str):
        """输出带颜色的日志"""
        color = cls.COLORS.get(level, cls.COLORS['RESET'])
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"{color}[{timestamp}] [{level}] {message}{cls.COLORS['RESET']}")
    
    @classmethod
    def info(cls, message: str):
        cls.log("INFO", message)
    
    @classmethod
    def warning(cls, message: str):
        cls.log("WARNING", message)
    
    @classmethod
    def error(cls, message: str):
        cls.log("ERROR", message)
    
    @classmethod
    def debug(cls, message: str):
        cls.log("DEBUG", message)

# =============================================================================
# 核心功能类
# =============================================================================

class DeepSeekClient:
    """DeepSeek API客户端"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = Config.DEEPSEEK_API_URL
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
    
    def chat_completion(self, messages: List[Dict], temperature: float = 0.7) -> Optional[str]:
        """调用DeepSeek聊天接口"""
        try:
            payload = {
                "model": Config.DEEPSEEK_MODEL,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": 2000
            }
            
            ColorLogger.info(f"调用DeepSeek API...")
            response = requests.post(self.base_url, headers=self.headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                content = result["choices"][0]["message"]["content"]
                ColorLogger.info(f"DeepSeek响应成功")
                return content
            else:
                ColorLogger.error(f"DeepSeek API错误: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            ColorLogger.error(f"DeepSeek调用异常: {str(e)}")
            return None

class BaiduTTSClient:
    """百度语音合成客户端"""
    
    def __init__(self, api_key: str, secret_key: str):
        self.api_key = api_key
        self.secret_key = secret_key
        self.access_token = None
    
    def get_access_token(self) -> Optional[str]:
        """获取百度API访问令牌"""
        try:
            params = {
                "grant_type": "client_credentials",
                "client_id": self.api_key,
                "client_secret": self.secret_key
            }
            
            ColorLogger.info("获取百度API令牌...")
            response = requests.post(Config.BAIDU_TOKEN_URL, params=params, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                self.access_token = result.get("access_token")
                ColorLogger.info("百度API令牌获取成功")
                return self.access_token
            else:
                ColorLogger.error(f"百度令牌获取失败: {response.status_code}")
                return None
                
        except Exception as e:
            ColorLogger.error(f"百度令牌获取异常: {str(e)}")
            return None
    
    def text_to_speech(self, text: str, output_file: str, voice_type: str = "0") -> bool:
        """文本转语音"""
        try:
            if not self.access_token:
                if not self.get_access_token():
                    return False
            
            # 准备请求参数
            url = f"{Config.BAIDU_TTS_URL}?access_token={self.access_token}"
            payload = {
                "tex": text,
                "tok": self.access_token,
                "cuid": "koubo-ai",
                "ctp": "1",
                "lan": "zh",
                "spd": "5",  # 语速 0-15
                "pit": "5",  # 音调 0-15
                "vol": "5",  # 音量 0-15
                "per": voice_type,  # 0-女声，1-男声，3-情感男声，4-情感女声
                "aue": "3"   # 3为mp3格式
            }
            
            ColorLogger.info(f"合成语音: {text[:50]}...")
            response = requests.post(url, json=payload, timeout=30)
            
            if response.status_code == 200:
                # 百度返回的是JSON，包含音频数据
                result = response.json()
                
                if "data" in result and "audio" in result["data"]:
                    # base64解码音频数据
                    audio_data = base64.b64decode(result["data"]["audio"])
                    
                    # 保存为mp3文件
                    with open(output_file, "wb") as f:
                        f.write(audio_data)
                    
                    ColorLogger.info(f"语音合成成功: {output_file}")
                    return True
                else:
                    ColorLogger.error(f"百度TTS响应格式错误: {result}")
                    return False
            else:
                ColorLogger.error(f"百度TTS请求失败: {response.status_code}")
                return False
                
        except Exception as e:
            ColorLogger.error(f"语音合成异常: {str(e)}")
            return False

class ScriptRewriter:
    """文案重写器"""
    
    def __init__(self, deepseek_client: DeepSeekClient):
        self.llm_client = deepseek_client
    
    def rewrite_script(self, original_text: str, style: str = "口播") -> Optional[str]:
        """重写文案为口播风格"""
        
        prompt = f"""
请将以下文本重写为适合短视频口播的文案：

原始文本：
{original_text}

要求：
1. 转换为口语化表达，适合主播朗读
2. 加入开场白和结束语
3. 分段清晰，每段适合10-15秒朗读
4. 加入互动元素（如"你知道吗？"、"大家注意啦"等）
5. 风格：{style}

输出格式：
[开场白]
[分段内容1]
[分段内容2]
...
[结束语]

请直接输出重写后的文案：
"""
        
        messages = [
            {"role": "system", "content": "你是一个专业的短视频文案编辑，擅长将普通文本转换为生动有趣的口播文案。"},
            {"role": "user", "content": prompt}
        ]
        
        ColorLogger.info("开始重写文案...")
        rewritten = self.llm_client.chat_completion(messages)
        
        if rewritten:
            ColorLogger.info("文案重写完成")
            return rewritten
        else:
            ColorLogger.error("文案重写失败")
            return None

class AISpeakerSystem:
    """AI口播智能体主系统"""
    
    def __init__(self):
        self.deepseek_client = DeepSeekClient(Config.DEEPSEEK_API_KEY)
        self.baidu_tts = BaiduTTSClient(Config.BAIDU_API_KEY, Config.BAIDU_SECRET_KEY)
        self.rewriter = ScriptRewriter(self.deepseek_client)
        
        # 创建输出目录
        os.makedirs(Config.OUTPUT_DIR, exist_ok=True)
        os.makedirs(Config.TEMP_DIR, exist_ok=True)
    
    def extract_from_text(self, text: str, output_name: str = None) -> Dict[str, Any]:
        """从文本生成口播内容"""
        
        if not output_name:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_name = f"speech_{timestamp}"
        
        output_base = os.path.join(Config.OUTPUT_DIR, output_name)
        os.makedirs(output_base, exist_ok=True)
        
        ColorLogger.info(f"开始处理文本内容...")
        
        # 1. 重写文案
        script_file = os.path.join(output_base, "script.txt")
        rewritten_script = self.rewriter.rewrite_script(text)
        
        if not rewritten_script:
            return {"success": False, "error": "文案重写失败"}
        
        # 保存文案
        with open(script_file, "w", encoding="utf-8") as f:
            f.write(rewritten_script)
        ColorLogger.info(f"文案已保存: {script_file}")
        
        # 2. 分割文案为段落
        paragraphs = self._split_into_paragraphs(rewritten_script)
        ColorLogger.info(f"分割为 {len(paragraphs)} 个段落")
        
        # 3. 生成语音
        audio_files = []
        for i, paragraph in enumerate(paragraphs):
            if paragraph.strip():
                audio_file = os.path.join(output_base, f"audio_{i+1:02d}.mp3")
                if self.baidu_tts.text_to_speech(paragraph, audio_file):
                    audio_files.append(audio_file)
        
        if not audio_files:
            return {"success": False, "error": "语音合成失败"}
        
        ColorLogger.info(f"生成 {len(audio_files)} 个语音文件")
        
        # 4. 生成结果报告
        result_file = os.path.join(output_base, "result.json")
        result = {
            "success": True,
            "output_name": output_name,
            "script_file": script_file,
            "audio_files": audio_files,
            "paragraphs": paragraphs,
            "timestamp": datetime.now().isoformat()
        }
        
        with open(result_file, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        ColorLogger.info(f"处理完成！结果保存在: {output_base}")
        
        return result
    
    def _split_into_paragraphs(self, script: str) -> List[str]:
        """将文案分割为段落"""
        paragraphs = []
        current_para = ""
        
        for line in script.split('\n'):
            line = line.strip()
            if not line:
                if current_para:
                    paragraphs.append(current_para)
                    current_para = ""
            elif line.startswith('[') and line.endswith(']'):
                # 跳过标签行
                continue
            else:
                current_para += line + " "
        
        if current_para:
            paragraphs.append(current_para)
        
        return paragraphs
    
    def simple_speech(self, text: str) -> str:
        """简单口播功能 - 一键生成语音"""
        ColorLogger.info("启动简单口播模式...")
        
        # 生成文件名
        timestamp = datetime.now().strftime("%H%M%S")
        output_file = os.path.join(Config.OUTPUT_DIR, f"speech_{timestamp}.mp3")
        
        # 直接合成语音（不重写文案）
        success = self.baidu_tts.text_to_speech(text, output_file)
        
        if success:
            ColorLogger.info(f"✅ 语音生成成功: {output_file}")
            return output_file
        else:
            ColorLogger.error("❌ 语音生成失败")
            return ""

# =============================================================================
# 命令行界面
# =============================================================================

def show_banner():
    """显示程序横幅"""
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║               AI口播智能体 - 单文件版                      ║
    ║               平板/手机专用 · 极简部署                     ║
    ╚════════════════════════════════════════════════════════════╝
    
    📱 功能简介：
    1. 文案重写：将普通文本转换为口播文案
    2. 语音合成：将文案转换为自然语音
    3. 一键口播：直接生成语音文件
    
    📝 使用方法：
    python koubo-ai-single-file.py [命令] [参数]
    """)

def show_menu():
    """显示交互式菜单"""
    print("\n" + "="*60)
    print("📱 AI口播智能体 - 主菜单")
    print("="*60)
    print("1. 🎤 一键口播（输入文本直接生成语音）")
    print("2. 📝 智能重写（重写文案后生成语音）")
    print("3. ⚙️  检查配置")
    print("4. 📁 查看输出文件")
    print("5. ℹ️  使用说明")
    print("0. 🚪 退出")
    print("="*60)

def interactive_mode():
    """交互式模式"""
    show_banner()
    
    # 检查API密钥
    if not Config.check_api_keys():
        print("\n⚠️  请先修改代码中的API密钥配置！")
        print("编辑文件，找到 Config 类，将 'yourapikey' 替换为你的真实API密钥")
        return
    
    # 初始化系统
    print("\n🔧 初始化AI口播系统...")
    system = AISpeakerSystem()
    print("✅ 系统初始化完成")
    
    while True:
        show_menu()
        
        try:
            choice = input("\n请选择功能 (0-5): ").strip()
            
            if choice == "1":
                # 一键口播
                print("\n🎤 一键口播模式")
                print("输入你要转换为语音的文本（输入'q'返回菜单）：")
                
                text_lines = []
                while True:
                    line = input("> ")
                    if line.lower() == 'q':
                        break
                    text_lines.append(line)
                
                if text_lines:
                    text = "\n".join(text_lines)
                    print(f"\n📝 文本长度: {len(text)} 字符")
                    confirm = input("确认生成语音？(y/n): ")
                    
                    if confirm.lower() == 'y':
                        output_file = system.simple_speech(text)
                        if output_file:
                            print(f"\n✅ 语音文件已生成: {output_file}")
                            print("📱 你可以在文件管理器中找到这个文件")
                        else:
                            print("\n❌ 语音生成失败，请检查API密钥")
                
            elif choice == "2":
                # 智能重写
                print("\n📝 智能重写模式")
                print("输入原始文本（输入'q'返回菜单）：")
                
                text_lines = []
                while True:
                    line = input("> ")
                    if line.lower() == 'q':
                        break
                    text_lines.append(line)
                
                if text_lines:
                    original_text = "\n".join(text_lines)
                    print(f"\n📝 原始文本长度: {len(original_text)} 字符")
                    
                    print("\n🎭 选择口播风格:")
                    print("1. 普通口播")
                    print("2. 热情激昂")
                    print("3. 温柔舒缓")
                    print("4. 专业讲解")
                    
                    style_choice = input("请选择风格 (1-4): ").strip()
                    styles = {
                        "1": "口播",
                        "2": "热情激昂",
                        "3": "温柔舒缓",
                        "4": "专业讲解"
                    }
                    style = styles.get(style_choice, "口播")
                    
                    confirm = input(f"\n确认生成 {style} 风格的口播内容？(y/n): ")
                    
                    if confirm.lower() == 'y':
                        result = system.extract_from_text(original_text)
                        if result.get("success"):
                            print(f"\n✅ 口播内容生成成功！")
                            print(f"📁 输出目录: {Config.OUTPUT_DIR}/{result['output_name']}")
                            print(f"📝 文案文件: {result['script_file']}")
                            print(f"🎵 语音文件: {len(result['audio_files'])} 个")
                        else:
                            print(f"\n❌ 生成失败: {result.get('error', '未知错误')}")
                
            elif choice == "3":
                # 检查配置
                print("\n⚙️ 系统配置检查")
                print("-" * 40)
                print(f"DeepSeek API密钥: {'✅ 已配置' if Config.DEEPSEEK_API_KEY != 'yourapikey' else '❌ 未配置'}")
                print(f"百度API密钥: {'✅ 已配置' if Config.BAIDU_API_KEY != 'yourapikey' else '❌ 未配置'}")
                print(f"输出目录: {Config.OUTPUT_DIR}")
                print(f"临时目录: {Config.TEMP_DIR}")
                print("-" * 40)
                
                # 测试API连接
                test_choice = input("\n测试API连接？(y/n): ")
                if test_choice.lower() == 'y':
                    print("\n🔗 测试DeepSeek连接...")
                    test_client = DeepSeekClient(Config.DEEPSEEK_API_KEY)
                    test_result = test_client.chat_completion([
                        {"role": "user", "content": "你好，请回复'测试成功'"}
                    ])
                    if test_result:
                        print("✅ DeepSeek API连接正常")
                    else:
                        print("❌ DeepSeek API连接失败")
                
            elif choice == "4":
                # 查看输出文件
                print("\n📁 输出文件列表")
                print("-" * 40)
                
                if os.path.exists(Config.OUTPUT_DIR):
                    items = os.listdir(Config.OUTPUT_DIR)
                    if items:
                        for item in sorted(items):
                            item_path = os.path.join(Config.OUTPUT_DIR, item)
                            if os.path.isdir(item_path):
                                print(f"📁 {item}/")
                                # 显示目录内容
                                sub_items = os.listdir(item_path)[:3]  # 显示前3个文件
                                for sub in sub_items:
                                    print(f"   📄 {sub}")
                            else:
                                size = os.path.getsize(item_path)
                                print(f"📄 {item} ({size} bytes)")
                    else:
                        print("暂无输出文件")
                else:
                    print("输出目录不存在")
                
                print("-" * 40)
                
            elif choice == "5":
                # 使用说明
                print("""
📖 使用说明：
                
1. 🎯 准备工作：
   - 获取DeepSeek API密钥：https://platform.deepseek.com/
   - 获取百度智能云API密钥：https://cloud.baidu.com/product/speech
   - 在代码开头修改Config类中的API密钥

2. 🚀 快速开始：
   - 将本文件复制到手机或平板
   - 在Termux中安装Python：pkg install python
   - 运行：python koubo-ai-single-file.py

3. 📱 平板操作提示：
   - 在Termux中可以使用nano编辑文件
   - 复制API密钥时要小心空格
   - 语音文件保存在 ./outputs/ 目录

4. 🔧 故障排除：
   - API密钥错误：检查密钥是否正确
   - 网络问题：确保设备联网
   - 存储权限：Termux需要存储权限

5. 💡 使用技巧：
   - 短文本（<500字）效果最佳
   - 分段清晰的文本更容易处理
   - 可以先生成文案，确认后再生成语音
                """)
                
                input("\n按回车返回菜单...")
                
            elif choice == "0":
                # 退出
                print("\n👋 感谢使用AI口播智能体！")
                break
                
            else:
                print("\n❌ 无效选择，请重新输入")
                
        except KeyboardInterrupt:
            print("\n\n👋 用户中断，退出程序")
            break
        except Exception as e:
            ColorLogger.error(f"程序异常: {str(e)}")
            print("\n💡 建议：检查API密钥和网络连接")

# =============================================================================
# 命令行接口
# =============================================================================

def main():
    """主函数"""
    
    # 检查命令行参数
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "speak":
            # 命令行模式：直接生成语音
            if len(sys.argv) > 2:
                text = sys.argv[2]
                if Config.check_api_keys():
                    system = AISpeakerSystem()
                    output_file = system.simple_speech(text)
                    if output_file:
                        print(f"语音文件: {output_file}")
                    else:
                        print("语音生成失败")
                else:
                    print("请先配置API密钥")
            else:
                print("使用方法: python koubo-ai-single-file.py speak '要转换的文本'")
                
        elif command == "rewrite":
            # 命令行模式：重写文案
            if len(sys.argv) > 2:
                text = sys.argv[2]
                if Config.check_api_keys():
                    system = AISpeakerSystem()
                    rewritten = system.rewriter.rewrite_script(text)
                    if rewritten:
                        print("重写后的文案:")
                        print("-" * 40)
                        print(rewritten)
                        print("-" * 40)
                        
                        # 保存到文件
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"rewritten_{timestamp}.txt"
                        with open(filename, "w", encoding="utf-8") as f:
                            f.write(rewritten)
                        print(f"文案已保存: {filename}")
                    else:
                        print("文案重写失败")
                else:
                    print("请先配置API密钥")
            else:
                print("使用方法: python koubo-ai-single-file.py rewrite '要重写的文本'")
                
        elif command in ["help", "--help", "-h"]:
            show_banner()
            print("""
命令行参数：
  speak <文本>     直接生成语音
  rewrite <文本>   重写文案
  无参数          交互式菜单
  help            显示此帮助

示例：
  python koubo-ai-single-file.py speak "大家好，欢迎收听今天的节目"
  python koubo-ai-single-file.py rewrite "这是一段需要重写的文本"
  python koubo-ai-single-file.py           # 进入交互式菜单
            """)
            
        else:
            print(f"未知命令: {command}")
            print("使用 'python koubo-ai-single-file.py help' 查看帮助")
            
    else:
        # 无参数，进入交互式模式
        interactive_mode()

# =============================================================================
# 平板特别说明
# =============================================================================

def tablet_instructions():
    """平板设备特别说明"""
    print("""
📱 平板设备使用说明：

1. 安装Termux（必须从F-Droid安装）：
   https://f-droid.org/packages/com.termux/

2. 在Termux中安装Python：
   pkg update && pkg install python

3. 复制本文件到Termux：
   - 方法1：在平板浏览器中打开本文件，复制代码
   - 方法2：通过微信/QQ发送到平板，在Termux中打开
   - 方法3：在Termux中直接创建文件：nano koubo-ai.py

4. 编辑API密钥：
   - 打开文件：nano koubo-ai-single-file.py
   - 找到 Config 类，修改API密钥
   - 保存：Ctrl+O → 回车 → Ctrl+X

5. 运行程序：
   python koubo-ai-single-file.py

6. 授予存储权限：
   termux-setup-storage

💡 提示：语音文件保存在 ./outputs/ 目录
    """)

# =============================================================================
# 程序入口
# =============================================================================

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 程序已退出")
    except Exception as e:
        ColorLogger.error(f"程序启动失败: {str(e)}")
        print("\n💡 平板用户请查看以下说明：")
        tablet_instructions()