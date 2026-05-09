#!/data/data/com.termux/files/usr/bin/bash
# =============================================================================
# AI口播智能体 - 平板/手机极简版一键安装脚本
# 版本: 2.1.0
# 支持: Android 8+, MagicOS 10 (Honor平板)
# 要求: Termux (必须从F-Droid安装)
# 
# 说明：本脚本安装的是极简单文件版，只需要一个Python文件就能运行
# 
# 更新日志：
# v2.1.0 (2025-05-09)
#   - 新增：输入长度保护，防止API 400错误
#   - 新增：自动截断超长文本功能（8000字符限制）
#   - 优化：详细错误提示，指导用户调整输入
#   - 修复：解决"input length too long"问题
# 
# v2.0.0 (2025-05-08)
#   - 初始极简平板版本发布
#   - 单文件部署，无需复杂安装
# =============================================================================

set -e

# ======== 颜色定义 ========
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m'

# ======== 日志函数 ========
log_info()    { echo -e "${BLUE}[信息]${NC} $1"; }
log_success() { echo -e "${GREEN}[成功]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[警告]${NC} $1"; }
log_error()   { echo -e "${RED}[错误]${NC} $1"; }
log_step()    { echo -e "${MAGENTA}[步骤]${NC} $1"; }
log_tip()     { echo -e "${CYAN}[提示]${NC} $1"; }

# ======== 显示标题 ========
show_title() {
    echo -e "${CYAN}"
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║        AI口播智能体 - 平板极简版一键安装程序                ║"
    echo "║           只需要一个文件，真正的零配置！                   ║"
    echo "║             开箱即用 · 手机平板通用                       ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo ""
}

# ======== 检查Termux ========
check_termux() {
    log_step "1. 检查Termux环境..."
    
    # 检查是否在Termux中运行
    if [ ! -d "/data/data/com.termux" ]; then
        log_error "未检测到Termux环境！"
        log_info "请先安装Termux："
        log_info "  1. 从F-Droid下载：https://f-droid.org/packages/com.termux/"
        log_info "  2. 不要从Google Play下载！"
        log_info "  3. 安装后打开Termux再运行此脚本"
        exit 1
    fi
    
    log_success "检测到Termux环境"
}

# ======== 检查Python ========
check_python() {
    log_step "2. 检查Python环境..."
    
    if command -v python3 >/dev/null 2>&1; then
        python_version=$(python3 --version 2>&1 | awk '{print $2}')
        log_success "Python已安装：$python_version"
    else
        log_warning "Python未安装，开始安装Python..."
        
        # 更新包管理器
        log_info "更新软件包列表..."
        pkg update -y 2>&1 | tail -20
        
        # 安装Python
        log_info "安装Python..."
        pkg install python -y 2>&1 | tail -20
        
        if command -v python3 >/dev/null 2>&1; then
            python_version=$(python3 --version 2>&1 | awk '{print $2}')
            log_success "Python安装成功：$python_version"
        else
            log_error "Python安装失败！"
            exit 1
        fi
    fi
    
    # 检查pip
    if ! command -v pip3 >/dev/null 2>&1; then
        log_info "安装pip..."
        pkg install python-pip -y 2>&1 | tail -10
    fi
    
    log_success "Python环境检查完成"
}

# ======== 获取存储权限 ========
get_storage_permission() {
    log_step "3. 获取存储权限..."
    
    log_info "正在请求存储权限..."
    if termux-setup-storage 2>&1 | grep -q "permission"; then
        log_warning "请在手机设置中允许Termux访问存储"
        log_info "设置路径：设置 → 应用 → Termux → 权限 → 文件和媒体"
        echo ""
        read -p "已授权？按回车继续..."
    fi
    
    log_success "存储权限已获取"
}

# ======== 安装依赖 ========
install_dependencies() {
    log_step "4. 安装必要依赖..."
    
    log_info "更新软件包列表..."
    pkg update -y 2>&1 | tail -5
    
    log_info "安装必要的包..."
    pkg install -y \
        python \
        python-pip \
        git \
        wget \
        curl \
        nano \
        vim 2>&1 | tail -20
    
    log_success "基本依赖安装完成"
}

# ======== 下载极简版程序 ========
download_program() {
    log_step "5. 下载AI口播极简版程序..."
    
    # 创建项目目录
    PROJECT_DIR="$HOME/ai-speaker"
    mkdir -p "$PROJECT_DIR"
    cd "$PROJECT_DIR"
    
    log_info "下载极简版程序文件..."
    
    # 创建修复版的平板极简程序
    cat > "ai_speaker_simple.py" << 'EOF'
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI口播智能体 - 手机/平板极简版（已修复输入过长问题）
只需要这个文件和API密钥，就能在Termux中运行
无需复杂安装，真正的零配置！

修复内容：
1. 自动截断超长文本（超过8000字符自动截断）
2. 详细的400错误提示
3. 输入长度警告
"""

import os
import sys
import json
import time
import requests
import base64
from datetime import datetime
from pathlib import Path

# ============================================================================
# 🎯 这里是唯一需要修改的地方！填上你的API密钥！
# ============================================================================

# 🌟 填上你的DeepSeek API密钥（必需）
DEEPSEEK_API_KEY = "your_deepseek_key_here"

# 🌟 填上你的百度智能云API信息（可选，没有就用文字版）
BAIDU_API_KEY = "your_baidu_api_key"
BAIDU_SECRET_KEY = "your_baidu_secret_key"

# 🎨 颜色输出，让你的界面更好看
class Color:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_color(color, text):
    """彩色打印"""
    print(f"{color}{text}{Color.RESET}")

def print_banner():
    """显示漂亮的横幅"""
    print_color(Color.CYAN, "╔════════════════════════════════════════════════════════════╗")
    print_color(Color.CYAN, "║              AI口播智能体 - 手机平板版                      ║")
    print_color(Color.CYAN, "║              零安装 · 极简部署 · 开箱即用                   ║")
    print_color(Color.CYAN, "╚════════════════════════════════════════════════════════════╝")
    print()
    print_color(Color.YELLOW, "📱 本文件可以在手机或平板的Termux中直接运行！")
    print_color(Color.YELLOW, "📝 不需要安装任何额外软件，只需Python即可")
    print()

# ============================================================================
# 🔧 核心AI功能
# ============================================================================

class AISpeaker:
    """AI口播核心功能"""
    
    def __init__(self):
        self.check_api_keys()
        self.output_dir = Path("./AI口播输出")
        self.output_dir.mkdir(exist_ok=True)
        
    def check_api_keys(self):
        """检查API密钥是否配置"""
        missing = []
        
        if DEEPSEEK_API_KEY == "your_deepseek_key_here":
            missing.append("DeepSeek API密钥")
        
        if missing:
            print_color(Color.RED, f"❌ 请先配置API密钥：{', '.join(missing)}")
            print_color(Color.YELLOW, "\n📝 请在文件开头修改以下变量：")
            print_color(Color.YELLOW, f"    DEEPSEEK_API_KEY = '你的密钥'")
            print_color(Color.YELLOW, f"    BAIDU_API_KEY = '你的密钥' (可选)")
            print_color(Color.YELLOW, f"    BAIDU_SECRET_KEY = '你的密钥' (可选)")
            print()
            return False
        return True
    
    def rewrite_to_spoken(self, text):
        """重写文本为口播文案"""
        print_color(Color.BLUE, "🤖 AI正在重写文案...")

        # 🔥 关键修复：检查文本长度，防止API报错
        MAX_INPUT_LENGTH = 8000  # DeepSeek 安全限制
        if len(text) > MAX_INPUT_LENGTH:
            print_color(Color.YELLOW, f"⚠️  文本过长({len(text)}字符)，自动截断至{MAX_INPUT_LENGTH}字符")
            text = text[:MAX_INPUT_LENGTH] + "..."

        url = "https://api.deepseek.com/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}"
        }

        prompt = f"""请将以下文本重写为适合短视频口播的文案：

原始文本：
{text}

要求：
1. 转换为口语化表达，适合主播朗读
2. 加入开场白和结束语
3. 分段清晰，每段适合10-15秒朗读
4. 加入互动元素（如"你知道吗？"、"大家注意啦"等）
5. 风格生动有趣，有感染力

请输出重写后的完整文案："""
        
        data = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "system",
                    "content": "你是一个专业的短视频文案编辑，擅长将普通文本转换为生动有趣的口播文案。"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 2000
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=30)
            if response.status_code == 200:
                result = response.json()
                rewritten = result["choices"][0]["message"]["content"]
                print_color(Color.GREEN, "✅ 文案重写完成！")
                return rewritten
            elif response.status_code == 400:
                # 🔥 关键修复：处理400错误
                error_msg = response.text
                if "input length too long" in error_msg or "too long" in error_msg:
                    print_color(Color.RED, "❌ 文本太长，超过API限制！")
                    print_color(Color.YELLOW, "💡 建议：")
                    print_color(Color.WHITE, "   1. 缩短输入文本（建议不超过8000字符）")
                    print_color(Color.WHITE, "   2. 分段处理，每次输入少一点内容")
                    print_color(Color.WHITE, "   3. 精简原文，去掉不必要的描述")
                else:
                    print_color(Color.RED, f"❌ API参数错误：{error_msg[:200]}")
                return None
            else:
                print_color(Color.RED, f"❌ API调用失败：{response.status_code}")
                print_color(Color.RED, f"   错误信息：{response.text[:200]}")
                return None
        except Exception as e:
            print_color(Color.RED, f"❌ 网络错误：{str(e)}")
            return None
    
    def text_to_speech(self, text, filename=None):
        """文本转语音（如果有百度API）"""
        if BAIDU_API_KEY == "your_baidu_api_key":
            print_color(Color.YELLOW, "⚠️  未配置百度API，只能生成文字版")
            return None
        
        print_color(Color.BLUE, "🎵 正在合成语音...")
        
        # 百度TTS
        try:
            # 1. 获取token
            token_url = "https://aip.baidubce.com/oauth/2.0/token"
            token_params = {
                "grant_type": "client_credentials",
                "client_id": BAIDU_API_KEY,
                "client_secret": BAIDU_SECRET_KEY
            }
            
            token_resp = requests.post(token_url, params=token_params, timeout=10)
            if token_resp.status_code != 200:
                print_color(Color.RED, "❌ 百度API认证失败")
                return None
            
            token = token_resp.json().get("access_token")
            if not token:
                print_color(Color.RED, "❌ 无法获取百度API令牌")
                return None
            
            # 2. 调用TTS
            tts_url = f"https://tsn.baidu.com/text2audio"
            
            # 限制文本长度
            if len(text) > 1024:
                text = text[:1020] + "..."
            
            tts_data = {
                "tex": text,
                "tok": token,
                "cuid": "koubo-ai",
                "ctp": 1,
                "lan": "zh",
                "spd": 5,    # 语速 0-15
                "pit": 5,    # 音调 0-15
                "vol": 5,    # 音量 0-15
                "per": 0,    # 0-女声，1-男声
                "aue": 3     # 3为mp3格式
            }
            
            audio_resp = requests.post(tts_url, data=tts_data, timeout=30)
            
            if audio_resp.status_code == 200 and audio_resp.content:
                if not filename:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"口播_{timestamp}.mp3"
                
                filepath = self.output_dir / filename
                with open(filepath, "wb") as f:
                    f.write(audio_resp.content)
                
                print_color(Color.GREEN, f"✅ 语音生成完成：{filepath}")
                return str(filepath)
            else:
                print_color(Color.RED, "❌ 语音合成失败")
                return None
                
        except Exception as e:
            print_color(Color.RED, f"❌ TTS错误：{str(e)}")
            return None
    
    def create_full_speech(self, text, title=None):
        """创建完整口播内容"""
        print_color(Color.MAGENTA, "🚀 开始创建AI口播内容...")
        
        # 1. 重写文案
        rewritten = self.rewrite_to_spoken(text)
        if not rewritten:
            return False
        
        # 2. 保存文案
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if not title:
            title = f"口播内容_{timestamp}"
        
        # 保存文案文件
        script_file = self.output_dir / f"{title}_文案.txt"
        with open(script_file, "w", encoding="utf-8") as f:
            f.write("=" * 60 + "\n")
            f.write(f"AI口播文案 - {title}\n")
            f.write(f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")
            f.write(rewritten)
        
        print_color(Color.GREEN, f"📝 文案已保存：{script_file}")
        
        # 3. 生成语音（如果有百度API）
        audio_file = None
        if BAIDU_API_KEY != "your_baidu_api_key":
            audio_file = self.text_to_speech(rewritten, f"{title}_语音.mp3")
        
        # 4. 创建结果文件
        result_file = self.output_dir / f"{title}_结果.json"
        result = {
            "title": title,
            "timestamp": datetime.now().isoformat(),
            "script_file": str(script_file),
            "audio_file": audio_file,
            "script_preview": rewritten[:500] + "..." if len(rewritten) > 500 else rewritten
        }
        
        with open(result_file, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        print_color(Color.GREEN, f"📊 结果已保存：{result_file}")
        print()
        
        # 显示摘要
        print_color(Color.CYAN, "🎉 AI口播创建完成！")
        print_color(Color.CYAN, "═" * 50)
        print_color(Color.WHITE, f"📝 文案文件：{script_file}")
        if audio_file:
            print_color(Color.WHITE, f"🎵 语音文件：{audio_file}")
        else:
            print_color(Color.YELLOW, f"📢 语音文件：未生成（需要配置百度API）")
        print_color(Color.WHITE, f"📊 结果文件：{result_file}")
        print_color(Color.CYAN, "═" * 50)
        
        return True

# ============================================================================
# 📱 手机平板特别功能
# ============================================================================

def tablet_quick_start():
    """平板快速启动指南"""
    print_color(Color.MAGENTA, "📱 手机/平板用户必读：")
    print()
    print_color(Color.YELLOW, "1️⃣ 安装Termux（必须！）")
    print_color(Color.WHITE, "  从F-Droid下载：https://f-droid.org/packages/com.termux/")
    print_color(Color.WHITE, "  ⚠️ 不要从Google Play下载！")
    print()
    print_color(Color.YELLOW, "2️⃣ 在Termux中安装Python")
    print_color(Color.WHITE, "  运行命令：")
    print_color(Color.GREEN, "  pkg update && pkg install python")
    print()
    print_color(Color.YELLOW, "3️⃣ 获得存储权限")
    print_color(Color.WHITE, "  运行命令：")
    print_color(Color.GREEN, "  termux-setup-storage")
    print_color(Color.WHITE, "  然后在手机设置中允许Termux访问存储")
    print()
    print_color(Color.YELLOW, "4️⃣ 运行本程序")
    print_color(Color.WHITE, "  将本文件放在Termux的目录中，然后运行：")
    print_color(Color.GREEN, "  python ai_speaker_simple.py")
    print()

def simple_speech_mode():
    """极简口播模式 - 输入文本直接生成"""
    print_color(Color.CYAN, "🎤 极简口播模式")
    print_color(Color.YELLOW, "输入你要转换为口播的文本（输入'完成'结束）：")
    print()
    
    lines = []
    while True:
        line = input("> ")
        if line.lower() in ["完成", "done", "end", "q"]:
            break
        if line.strip():
            lines.append(line)
    
    if not lines:
        print_color(Color.YELLOW, "⚠️  未输入文本")
        return
    
    text = "\n".join(lines)
    text_length = len(text)
    print_color(Color.BLUE, f"📝 文本长度：{text_length} 字符")

    # 🔥 提示文本长度
    if text_length > 8000:
        print_color(Color.RED, "⚠️ 警告：文本超过8000字符，可能会被截断！")
        print_color(Color.YELLOW, "💡 建议分段处理，效果更好")
    elif text_length > 4000:
        print_color(Color.YELLOW, "⚠️ 文本较长，处理时间可能增加")
    
    speaker = AISpeaker()
    if not speaker.check_api_keys():
        return
    
    print()
    print_color(Color.YELLOW, "请选择：")
    print_color(Color.WHITE, "1. 只重写文案（推荐先用这个检查）")
    print_color(Color.WHITE, "2. 重写文案并生成语音（需要百度API）")
    print_color(Color.WHITE, "3. 只生成语音（直接合成，不重写）")
    
    choice = input("\n请选择 (1-3): ").strip()
    
    if choice == "1":
        rewritten = speaker.rewrite_to_spoken(text)
        if rewritten:
            print_color(Color.CYAN, "\n" + "="*60)
            print_color(Color.WHITE, "📝 重写后的文案：")
            print_color(Color.CYAN, "="*60)
            print(rewritten)
            print_color(Color.CYAN, "="*60)
            
            # 询问是否保存
            save = input("\n💾 保存文案到文件？(y/n): ").lower()
            if save == 'y':
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"口播文案_{timestamp}.txt"
                filepath = speaker.output_dir / filename
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(rewritten)
                print_color(Color.GREEN, f"✅ 已保存到：{filepath}")
    
    elif choice == "2":
        title = input("📌 给这个口播起个名字（可选，回车跳过）：").strip()
        if not title:
            title = None
        speaker.create_full_speech(text, title)
    
    elif choice == "3":
        if BAIDU_API_KEY == "your_baidu_api_key":
            print_color(Color.RED, "❌ 需要配置百度API才能使用此功能")
            return
        
        # 直接合成语音
        audio_file = speaker.text_to_speech(text)
        if audio_file:
            print_color(Color.GREEN, f"\n🎵 语音文件已生成：")
            print_color(Color.WHITE, f"    {audio_file}")
            print_color(Color.YELLOW, "\n💡 提示：可以在文件管理器中找到这个文件")
    
    else:
        print_color(Color.RED, "❌ 无效选择")

def batch_process_mode():
    """批量处理模式 - 从文件读取"""
    print_color(Color.CYAN, "📁 批量处理模式")
    print()
    
    print_color(Color.YELLOW, "📝 准备一个文本文件，每段文本用空行分隔")
    print_color(Color.WHITE, "   例如：")
    print_color(Color.GREEN, "   段落1内容...")
    print_color(Color.GREEN, "   ")
    print_color(Color.GREEN, "   段落2内容...")
    print_color(Color.GREEN, "   ")
    print_color(Color.GREEN, "   段落3内容...")
    print()
    
    file_path = input("📂 输入文本文件路径（直接拖拽文件到Termux）：").strip()
    
    if not os.path.exists(file_path):
        print_color(Color.RED, f"❌ 文件不存在：{file_path}")
        return
    
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # 分割段落
        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
        
        print_color(Color.GREEN, f"✅ 读取到 {len(paragraphs)} 个段落")
        
        speaker = AISpeaker()
        if not speaker.check_api_keys():
            return
        
        success_count = 0
        for i, para in enumerate(paragraphs, 1):
            print_color(Color.BLUE, f"\n📋 处理第 {i}/{len(paragraphs)} 个段落...")
            print_color(Color.WHITE, f"   {para[:100]}...")
            
            if speaker.create_full_speech(para, f"批量_{i}"):
                success_count += 1
        
        print_color(Color.CYAN, "\n" + "="*60)
        print_color(Color.GREEN, f"✅ 批量处理完成！成功：{success_count}/{len(paragraphs)}")
        print_color(Color.CYAN, "="*60)
        
    except Exception as e:
        print_color(Color.RED, f"❌ 文件处理错误：{str(e)}")

# ============================================================================
# 🎮 主菜单
# ============================================================================

def show_main_menu():
    """显示主菜单"""
    os.system("clear" if os.name != "nt" else "cls")
    print_banner()
    
    print_color(Color.YELLOW, "📋 请选择功能：")
    print()
    print_color(Color.GREEN, "1. 🎤 极简口播模式（推荐新手）")
    print_color(Color.GREEN, "2. 📁 批量处理模式（从文件读取）")
    print_color(Color.GREEN, "3. ⚙️  检查API配置")
    print_color(Color.GREEN, "4. 📱 手机平板使用指南")
    print_color(Color.GREEN, "5. 📂 查看输出文件")
    print_color(Color.GREEN, "0. 🚪 退出")
    print()

def main():
    """主函数"""
    
    # 检查是否是第一次运行
    config_checked = False
    
    while True:
        show_main_menu()
        
        try:
            choice = input("👉 请输入选项 (0-5): ").strip()
            
            if choice == "1":
                simple_speech_mode()
                input("\n按回车返回菜单...")
                
            elif choice == "2":
                batch_process_mode()
                input("\n按回车返回菜单...")
                
            elif choice == "3":
                print_color(Color.CYAN, "\n⚙️ API配置检查")
                print_color(Color.CYAN, "═"*50)
                
                speaker = AISpeaker()
                config_checked = speaker.check_api_keys()
                
                if config_checked:
                    print_color(Color.GREEN, "\n✅ 所有API配置正常！")
                    
                    # 测试连接
                    test = input("\n🔗 测试DeepSeek连接？(y/n): ").lower()
                    if test == 'y':
                        print_color(Color.BLUE, "测试中...")
                        # 简单测试
                        test_text = "你好，这是一条测试消息。"
                        result = speaker.rewrite_to_spoken(test_text)
                        if result:
                            print_color(Color.GREEN, "✅ DeepSeek连接正常！")
                        else:
                            print_color(Color.RED, "❌ DeepSeek连接失败")
                
                print_color(Color.CYAN, "═"*50)
                input("\n按回车返回菜单...")
                
            elif choice == "4":
                tablet_quick_start()
                input("\n按回车返回菜单...")
                
            elif choice == "5":
                print_color(Color.CYAN, "\n📂 输出文件列表")
                print_color(Color.CYAN, "═"*50)
                
                output_dir = Path("./AI口播输出")
                if output_dir.exists():
                    files = list(output_dir.glob("*"))
                    if files:
                        for file in sorted(files, key=lambda x: x.stat().st_mtime, reverse=True):
                            size = file.stat().st_size
                            mtime = datetime.fromtimestamp(file.stat().st_mtime)
                            
                            icon = "📝" if file.suffix == ".txt" else \
                                   "🎵" if file.suffix == ".mp3" else \
                                   "📊" if file.suffix == ".json" else "📄"
                            
                            print_color(Color.WHITE, f"{icon} {file.name}")
                            print_color(Color.YELLOW, f"    大小: {size:,} 字节 | 修改: {mtime.strftime('%Y-%m-%d %H:%M')}")
                    else:
                        print_color(Color.YELLOW, "📭 暂无输出文件")
                else:
                    print_color(Color.YELLOW, "📭 输出目录不存在")
                
                print_color(Color.CYAN, "═"*50)
                input("\n按回车返回菜单...")
                
            elif choice == "0":
                print_color(Color.MAGENTA, "\n👋 感谢使用AI口播智能体！")
                print_color(Color.YELLOW, "💡 记住：所有输出文件都在 ./AI口播输出/ 目录中")
                break
                
            else:
                print_color(Color.RED, "❌ 无效选项，请重新输入")
                time.sleep(1)
                
        except KeyboardInterrupt:
            print_color(Color.YELLOW, "\n\n👋 用户中断，返回菜单...")
            time.sleep(1)
            
        except Exception as e:
            print_color(Color.RED, f"\n❌ 程序错误：{str(e)}")
            input("\n按回车继续...")

# ============================================================================
# 程序入口
# ============================================================================

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print_color(Color.RED, f"\n💥 程序崩溃：{str(e)}")
        print_color(Color.YELLOW, "\n📱 如果是平板用户，请检查：")
        print_color(Color.YELLOW, "1. 是否安装了Termux和Python")
        print_color(Color.YELLOW, "2. 是否授予了存储权限")
        print_color(Color.YELLOW, "3. API密钥是否正确配置")
        print()
        input("按回车退出...")
EOF
    
    chmod +x ai_speaker_simple.py
    
    # 创建API配置文件
    cat > ".env.example" << 'EOF'
# AI口播智能体 - API配置
# 请将以下your_api_key_here替换为您的真实API密钥

# DeepSeek API密钥（必需）
DEEPSEEK_API_KEY=your_deepseek_key_here

# 百度智能云API（可选，用于语音合成）
BAIDU_API_KEY=your_baidu_api_key
BAIDU_SECRET_KEY=your_baidu_secret_key

# 系统配置
PYTHONUNBUFFERED=1
LOG_LEVEL=INFO
EOF
    
    # 创建README
    cat > "README_TABLET.md" << 'EOF'
# AI口播智能体 - 平板极简版使用指南

## 🎯 一句话概括
**只需要这一个文件，就能在手机平板上运行AI口播！**

## 🚀 快速开始

### 第1步：安装Termux（必须！）
**重要**：必须从 **F-Droid** 安装，不要从Google Play！

1. 在平板浏览器中打开：`https://f-droid.org/packages/com.termux/`
2. 下载APK文件
3. 安装（可能需要允许"未知来源"应用）

### 第2步：一键安装
打开Termux，复制粘贴以下命令：

```bash
curl -L https://raw.githubusercontent.com/qscwzby7t6-svg/Peter/main/install-tablet-simple.sh | bash
```

### 第3步：配置API密钥
```bash
cd ~/ai-speaker
nano ai_speaker_simple.py
```
修改文件开头的API密钥（第26-30行）

### 第4步：运行程序
```bash
cd ~/ai-speaker
python ai_speaker_simple.py
```

## 🔧 功能说明

### 🎤 极简口播模式（推荐新手）
1. 输入文本，AI自动重写为口播文案
2. 可生成语音文件（需百度API）
3. 自动保存所有输出文件

### 📁 批量处理模式
从文本文件读取多个段落，批量处理

### ⚙️ API配置检查
验证API密钥是否正确配置

## 💡 使用技巧

1. **输入长度**：建议单次输入不超过8000字符
2. **语音合成**：需要百度API，可选功能
3. **输出文件**：保存在 `./AI口播输出/` 目录
4. **分段处理**：超长文本建议分段处理

## 🔄 更新日志

### v2.1.0 (2025-05-09)
- 新增输入长度保护，防止API 400错误
- 自动截断超长文本功能
- 详细错误提示

### v2.0.0 (2025-05-08)
- 初始极简平板版本发布
- 单文件部署，无需复杂安装

## 📞 技术支持

**问题**：遇到"400 input length too long"错误
**解决**：系统已内置长度保护，自动截断超长文本

**问题**：语音合成失败
**解决**：需要配置百度API密钥，或使用文字版

**问题**：Termux安装失败
**解决**：确保从F-Droid下载，不要用Google Play版本
EOF
    
    log_success "极简版程序下载完成"
    log_info "程序位置: $PROJECT_DIR/ai_speaker_simple.py"
}

# ======== 安装Python依赖 ========
install_python_deps() {
    log_step "6. 安装Python依赖包..."
    
    PROJECT_DIR="$HOME/ai-speaker"
    cd "$PROJECT_DIR"
    
    log_info "安装必要的Python包..."
    pip3 install --upgrade pip 2>&1 | tail -5
    
    pip3 install requests python-dotenv 2>&1 | tail -10
    
    log_success "Python依赖安装完成"
}

# ======== 创建启动脚本 ========
create_start_scripts() {
    log_step "7. 创建启动脚本..."
    
    PROJECT_DIR="$HOME/ai-speaker"
    cd "$PROJECT_DIR"
    
    # 创建启动脚本
    cat > "start.sh" << 'EOF'
#!/data/data/com.termux/files/usr/bin/bash
# AI口播智能体 - 启动脚本

cd "$HOME/ai-speaker"

echo "🚀 启动AI口播智能体..."
echo ""

python3 ai_speaker_simple.py
EOF
    
    chmod +x start.sh
    
    # 创建配置脚本
    cat > "configure.sh" << 'EOF'
#!/data/data/com.termux/files/usr/bin/bash
# API密钥配置脚本

cd "$HOME/ai-speaker"

echo "🔑 配置API密钥"
echo ""
echo "请编辑 ai_speaker_simple.py 文件，修改以下内容："
echo ""
echo "1. DEEPSEEK_API_KEY = '你的密钥' (必需)"
echo "2. BAIDU_API_KEY = '你的密钥' (可选，用于语音)"
echo "3. BAIDU_SECRET_KEY = '你的密钥' (可选，用于语音)"
echo ""
echo "使用以下命令编辑："
echo "  nano ai_speaker_simple.py"
echo ""
echo "按 Ctrl+O 保存，按 Ctrl+X 退出"
EOF
    
    chmod +x configure.sh
    
    log_success "启动脚本创建完成"
}

# ======== 显示完成信息 ========
show_completion() {
    log_step "8. 安装完成！"
    
    PROJECT_DIR="$HOME/ai-speaker"
    
    echo ""
    echo -e "${GREEN}"
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║                   安装完成！🎉                              ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo ""
    
    log_tip "📁 程序位置: $PROJECT_DIR"
    echo ""
    log_tip "🚀 启动方式:"
    echo "  cd ~/ai-speaker"
    echo "  python ai_speaker_simple.py"
    echo ""
    log_tip "⚙️  配置方式:"
    echo "  编辑 ai_speaker_simple.py 文件"
    echo "  修改开头的 API_KEY 配置"
    echo ""
    log_tip "📖 详细指南:"
    echo "  查看 README_TABLET.md 获取完整说明"
    echo ""
    log_tip "💡 重要提示:"
    echo "  - 输入文本建议不超过8000字符"
    echo "  - 系统已内置输入长度保护"
    echo "  - 超长文本会自动截断处理"
    echo ""
    
    echo "🎉 现在可以开始使用AI口播智能体了！"
    echo ""
}

# ======== 主函数 ========
main() {
    show_title
    
    # 检查环境
    check_termux
    check_python
    get_storage_permission
    install_dependencies
    
    # 安装程序
    download_program
    install_python_deps
    create_start_scripts
    
    # 完成
    show_completion
}

# 运行主函数
main