#!/bin/bash
# =============================================================================
# 全自动化AI口播系统 - 一键安装脚本
# 版本: 1.0.0
# 功能: 从抖音链接到多平台发布的完整自动化流程
# 
# 支持平台: 抖音、B站、小红书、快手、视频号
# 系统要求: Python 3.8+, 4GB RAM, 10GB存储
# =============================================================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 日志函数
log_info() { echo -e "${BLUE}[信息]${NC} $1"; }
log_success() { echo -e "${GREEN}[成功]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[警告]${NC} $1"; }
log_error() { echo -e "${RED}[错误]${NC} $1"; }
log_step() { echo -e "${MAGENTA}[步骤]${NC} $1"; }
log_tip() { echo -e "${CYAN}[提示]${NC} $1"; }

# 显示标题
show_title() {
    echo -e "${BLUE}"
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║           全自动化AI口播系统 - 一键安装                   ║"
    echo "║        从抖音链接到多平台发布的完整自动化流程             ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo ""
}

# 显示完成信息
show_complete() {
    echo ""
    echo -e "${GREEN}"
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║                    安装完成！🎉                            ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

# 检查系统
check_system() {
    log_step "1. 检查系统环境..."
    
    # 检查Python版本
    if command -v python3 &> /dev/null; then
        python_version=$(python3 --version | cut -d' ' -f2)
        python_major=$(echo $python_version | cut -d. -f1)
        python_minor=$(echo $python_version | cut -d. -f2)
        
        if [ $python_major -eq 3 ] && [ $python_minor -ge 8 ]; then
            log_success "Python版本: $python_version"
        else
            log_error "Python版本过低: $python_version (需要3.8+)"
            exit 1
        fi
    else
        log_error "Python3未安装"
        log_tip "请安装Python 3.8+: sudo apt install python3 python3-pip"
        exit 1
    fi
    
    # 检查pip
    if command -v pip3 &> /dev/null; then
        pip_version=$(pip3 --version | cut -d' ' -f2)
        log_info "pip版本: $pip_version"
    else
        log_warning "pip3未安装，正在安装..."
        if [ -f /etc/debian_version ]; then
            sudo apt-get install -y python3-pip
        elif [ -f /etc/redhat-release ]; then
            sudo yum install -y python3-pip
        else
            log_error "无法自动安装pip3，请手动安装"
            exit 1
        fi
    fi
    
    # 检查内存
    total_mem=$(free -m 2>/dev/null | awk '/^Mem:/{print $2}' || echo "0")
    if [ "$total_mem" -lt 2048 ]; then
        log_warning "系统内存: ${total_mem}MB (建议至少4GB)"
    else
        log_info "系统内存: ${total_mem}MB"
    fi
    
    # 检查磁盘空间
    disk_space=$(df -h . 2>/dev/null | awk 'NR==2{print $4}' || echo "未知")
    log_info "可用磁盘空间: $disk_space"
    
    # 检查FFmpeg（视频处理必需）
    if command -v ffmpeg &> /dev/null; then
        ffmpeg_version=$(ffmpeg -version | head -n1 | cut -d' ' -f3)
        log_info "FFmpeg已安装: $ffmpeg_version"
    else
        log_warning "FFmpeg未安装，某些视频功能可能受限"
        log_tip "建议安装: sudo apt install ffmpeg"
    fi
    
    log_success "系统检查完成"
}

# 安装Python依赖
install_python_deps() {
    log_step "2. 安装Python依赖包..."
    
    # 检查requirements文件
    if [ ! -f "requirements-full-auto.txt" ]; then
        log_error "依赖文件不存在: requirements-full-auto.txt"
        exit 1
    fi
    
    # 升级pip
    log_info "升级pip..."
    pip3 install --upgrade pip 2>/dev/null || true
    
    # 安装核心依赖
    log_info "安装核心依赖..."
    pip3 install -r requirements-full-auto.txt
    
    # 检查关键依赖
    log_info "验证关键依赖..."
    
    check_package() {
        package=$1
        if python3 -c "import $package" 2>/dev/null; then
            log_info "  ✅ $package"
            return 0
        else
            log_warning "  ❌ $package"
            return 1
        fi
    }
    
    check_package moviepy
    check_package requests
    check_package selenium
    check_package loguru
    check_package yt_dlp
    
    log_success "Python依赖安装完成"
}

# 安装Chrome驱动（用于Selenium）
install_chrome_driver() {
    log_step "3. 安装Chrome驱动..."
    
    # 检查Chrome是否已安装
    if command -v google-chrome &> /dev/null || command -v chromium-browser &> /dev/null; then
        log_info "Chrome/Chromium已安装"
    else
        log_warning "Chrome未安装，Selenium功能受限"
        log_tip "建议安装Chrome: wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | sudo apt-key add -"
        return
    fi
    
    # 检查ChromeDriver
    if command -v chromedriver &> /dev/null; then
        chromedriver_version=$(chromedriver --version | cut -d' ' -f2)
        log_info "ChromeDriver已安装: $chromedriver_version"
    else
        log_info "正在安装ChromeDriver..."
        
        # 安装chromedriver-autoinstaller
        pip3 install chromedriver-autoinstaller
        
        # 测试ChromeDriver
        if python3 -c "import chromedriver_autoinstaller; chromedriver_autoinstaller.install()" 2>/dev/null; then
            log_success "ChromeDriver安装成功"
        else
            log_warning "ChromeDriver安装失败，Selenium功能受限"
        fi
    fi
}

# 配置环境
setup_environment() {
    log_step "4. 配置系统环境..."
    
    # 创建环境变量文件
    ENV_FILE=".env.full-auto"
    if [ ! -f "$ENV_FILE" ] && [ -f ".env.example" ]; then
        cp .env.example "$ENV_FILE"
        log_info "已创建环境配置文件: $ENV_FILE"
    fi
    
    # 创建默认环境文件
    if [ ! -f "$ENV_FILE" ]; then
        cat > "$ENV_FILE" << EOF
# 全自动化AI口播系统 - 环境变量配置

# ========== LLM API 密钥 ==========
DEEPSEEK_API_KEY=your_deepseek_api_key_here

# ========== 语音识别 API 密钥 ==========
OPENAI_API_KEY=your_openai_api_key_here

# ========== 语音合成 API 密钥 ==========
BAIDU_API_KEY=your_baidu_api_key_here
BAIDU_SECRET_KEY=your_baidu_secret_key_here

# ========== 系统配置 ==========
LOG_LEVEL=INFO
REQUEST_TIMEOUT=30
MAX_INPUT_LENGTH=16000
CACHE_ENABLED=true
CACHE_DIR=./cache

# ========== 视频配置 ==========
VIDEO_RESOLUTION=1080x1920
VIDEO_FPS=24
BACKGROUND_TYPE=color
FONT_PATH=./assets/fonts/simhei.ttf

# ========== 发布配置 ==========
DEFAULT_PLATFORMS=douyin,bilibili,xiaohongshu
AUTO_PUBLISH=false
GENERATE_GUIDES=true
EOF
        log_info "已创建默认环境配置文件: $ENV_FILE"
    fi
    
    # 创建配置文件
    CONFIG_DIR="config"
    mkdir -p "$CONFIG_DIR"
    
    # 创建全自动配置
    cat > "$CONFIG_DIR/full_auto_config.yaml" << EOF
# 全自动化系统配置

# 抖音解析配置
douyin_parser:
  timeout: 30
  max_retries: 3
  use_proxy: false
  download_method: yt-dlp

# 文案优化配置
script_optimizer:
  default_style: viral
  max_length: 1000
  enhance_short_text: true
  remove_fillers: true

# 视频生成配置
video_generation:
  resolution: [1080, 1920]
  fps: 24
  background_types: [color, image, video]
  default_style: modern
  subtitle_font_size: 60
  subtitle_position: bottom
  bgm_volume: 0.2

# 发布配置
publish:
  platforms:
    - douyin
    - bilibili
    - xiaohongshu
    - kuaishou
  auto_publish: false
  generate_guides: true
  timing_suggestions: true
  risk_warnings: true

# 素材库配置
assets:
  music_dir: ./assets/music
  video_clips_dir: ./assets/video_clips
  images_dir: ./assets/images
  fonts_dir: ./assets/fonts
  default_font: simhei.ttf
EOF
    
    log_info "配置文件已创建: $CONFIG_DIR/full_auto_config.yaml"
    
    # 创建素材库目录
    log_info "创建素材库目录..."
    mkdir -p assets/{music,video_clips,images,fonts}
    
    # 创建示例素材说明
    cat > assets/README.md << EOF
# 素材库使用说明

## 目录结构
- music/         背景音乐文件 (.mp3, .wav)
- video_clips/   视频素材 (.mp4)
- images/        图片素材 (.jpg, .png)
- fonts/         字体文件 (.ttf, .otf)

## 素材建议
1. 背景音乐: 无版权或CC0授权的音乐
2. 视频素材: 通用背景视频，无显著品牌
3. 图片素材: 高质量、简洁的背景图片
4. 字体文件: 支持中文的商用字体

## 获取素材
- Pexels: 免费图片和视频
- Pixabay: 免费图片、视频、音乐
- Unsplash: 高质量免费图片
- Mixkit: 免费视频素材和音乐
EOF
    
    log_success "环境配置完成"
}

# 创建启动脚本
create_startup_scripts() {
    log_step "5. 创建启动和管理脚本..."
    
    # 创建主启动脚本
    cat > start_full_auto.sh << 'EOF'
#!/bin/bash
# 全自动化AI口播系统 - 启动脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 加载环境变量
if [ -f .env.full-auto ]; then
    export $(cat .env.full-auto | grep -v '^#' | xargs)
fi

# 设置Python路径
export PYTHONPATH="$SCRIPT_DIR/src:$PYTHONPATH"

# 检查依赖
check_dependencies() {
    echo "检查系统依赖..."
    
    # 检查Python模块
    required_modules=("moviepy" "requests" "selenium" "loguru")
    for module in "${required_modules[@]}"; do
        if python3 -c "import $module" 2>/dev/null; then
            echo "  ✅ $module"
        else
            echo "  ❌ $module 未安装"
            return 1
        fi
    done
    
    # 检查FFmpeg
    if command -v ffmpeg &> /dev/null; then
        echo "  ✅ ffmpeg"
    else
        echo "  ⚠️  ffmpeg 未安装（视频功能受限）"
    fi
    
    return 0
}

# 启动模式选择
show_menu() {
    echo ""
    echo "╔══════════════════════════════════════════════════╗"
    echo "║        全自动化AI口播系统 - 启动菜单            ║"
    echo "╚══════════════════════════════════════════════════╝"
    echo ""
    echo "请选择启动模式:"
    echo "  1. 交互模式 (推荐)"
    echo "  2. 命令行模式 (指定抖音链接)"
    echo "  3. 测试系统功能"
    echo "  4. 查看使用指南"
    echo "  5. 退出"
    echo ""
}

# 交互模式
interactive_mode() {
    python3 main_full_auto.py
}

# 命令行模式
command_line_mode() {
    echo ""
    echo "命令行模式"
    echo "-----------"
    read -p "请输入抖音链接: " douyin_url
    
    if [ -z "$douyin_url" ]; then
        echo "链接不能为空"
        return
    fi
    
    read -p "发布平台 (逗号分隔, 默认: douyin,bilibili): " platforms
    platforms=${platforms:-douyin,bilibili}
    
    read -p "文案风格 (viral/professional/casual/humorous, 默认: viral): " style
    style=${style:-viral}
    
    read -p "视频风格 (modern/minimal/energetic/cinematic, 默认: modern): " video_style
    video_style=${video_style:-modern}
    
    echo ""
    echo "开始执行..."
    python3 main_full_auto.py --url "$douyin_url" --platforms "$platforms" --style "$style" --video-style "$video_style"
}

# 测试模式
test_mode() {
    python3 test_full_auto.py
}

# 主函数
main() {
    echo "全自动化AI口播系统 v1.0"
    echo "========================"
    
    # 检查依赖
    if ! check_dependencies; then
        echo "依赖检查失败，请先安装依赖"
        echo "运行: pip3 install -r requirements-full-auto.txt"
        exit 1
    fi
    
    while true; do
        show_menu
        read -p "请输入选项 (1-5): " choice
        
        case $choice in
            1)
                interactive_mode
                break
                ;;
            2)
                command_line_mode
                break
                ;;
            3)
                test_mode
                break
                ;;
            4)
                cat README_FULL_AUTO.md | head -50
                echo ""
                echo "... (完整文档请查看 README_FULL_AUTO.md)"
                echo ""
                read -p "按回车键继续..."
                ;;
            5)
                echo "退出系统"
                exit 0
                ;;
            *)
                echo "无效选项，请重新输入"
                ;;
        esac
    done
}

# 执行主函数
main "$@"
EOF
    
    chmod +x start_full_auto.sh
    log_info "创建启动脚本: start_full_auto.sh"
    
    # 创建管理脚本
    cat > manage_full_auto.sh << 'EOF'
#!/bin/bash
# 全自动化AI口播系统 - 管理脚本

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

case "$1" in
    "start")
        ./start_full_auto.sh
        ;;
    "test")
        python3 test_full_auto.py
        ;;
    "install-deps")
        echo "安装依赖..."
        pip3 install -r requirements-full-auto.txt
        ;;
    "update")
        echo "更新系统..."
        git pull origin main 2>/dev/null || echo "非Git仓库，跳过更新"
        pip3 install -r requirements-full-auto.txt --upgrade
        ;;
    "clean")
        echo "清理临时文件..."
        rm -rf __pycache__ */__pycache__ */*/__pycache__
        rm -rf logs/* outputs/* cache/*
        echo "清理完成"
        ;;
    "assets")
        echo "管理素材库..."
        echo "素材库位置: $SCRIPT_DIR/assets"
        echo "子目录:"
        ls -la assets/
        ;;
    "config")
        echo "配置文件..."
        echo "环境变量: .env.full-auto"
        echo "系统配置: config/full_auto_config.yaml"
        ;;
    "help"|"--help"|"-h"|"")
        echo "使用方法: $0 [命令]"
        echo ""
        echo "命令:"
        echo "  start       启动系统"
        echo "  test        测试系统功能"
        echo "  install-deps 安装依赖"
        echo "  update      更新系统"
        echo "  clean       清理临时文件"
        echo "  assets      管理素材库"
        echo "  config      查看配置文件"
        echo "  help        显示帮助"
        ;;
    *)
        echo "未知命令: $1"
        echo "使用: $0 help 查看可用命令"
        ;;
esac
EOF
    
    chmod +x manage_full_auto.sh
    log_info "创建管理脚本: manage_full_auto.sh"
    
    # 创建示例运行脚本
    cat > example_usage.sh << 'EOF'
#!/bin/bash
# 全自动化系统 - 示例用法

echo "全自动化AI口播系统 - 示例用法"
echo "=============================="
echo ""
echo "1. 启动交互模式:"
echo "   ./start_full_auto.sh"
echo ""
echo "2. 直接运行命令行:"
echo "   python3 main_full_auto.py --url '抖音链接'"
echo ""
echo "3. 使用管理脚本:"
echo "   ./manage_full_auto.sh start    # 启动系统"
echo "   ./manage_full_auto.sh test     # 测试系统"
echo "   ./manage_full_auto.sh clean    # 清理文件"
echo ""
echo "4. Python代码调用示例:"
cat << 'PYTHON'
from src.full_auto_pipeline import run_full_auto_pipeline

result = run_full_auto_pipeline(
    douyin_url="https://v.douyin.com/iLxY123456/",
    target_platforms=["douyin", "bilibili", "xiaohongshu"],
    style="viral",
    video_style="modern"
)

if result["status"] == "completed":
    print("流程完成！")
    print(f"输出目录: {result['work_dir']}")
PYTHON
echo ""
echo "5. 查看完整文档:"
echo "   cat README_FULL_AUTO.md | less"
EOF
    
    chmod +x example_usage.sh
    log_info "创建示例脚本: example_usage.sh"
    
    log_success "启动脚本创建完成"
}

# 运行系统测试
run_system_test() {
    log_step "6. 运行系统测试..."
    
    if [ -f "test_full_auto.py" ]; then
        log_info "运行功能测试..."
        if python3 test_full_auto.py; then
            log_success "系统测试通过"
        else
            log_warning "系统测试有警告，但可以继续使用"
        fi
    else
        log_warning "测试脚本不存在，跳过测试"
    fi
}

# 显示安装结果
show_installation_result() {
    log_step "7. 安装完成验证..."
    
    echo ""
    echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║                    🎉 安装成功！                            ║${NC}"
    echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    
    # 显示系统信息
    echo -e "${CYAN}📁 项目目录:${NC}"
    echo "  $(pwd)"
    echo ""
    
    echo -e "${CYAN}🚀 启动方式:${NC}"
    echo "  交互模式:  ./start_full_auto.sh"
    echo "  管理命令:  ./manage_full_auto.sh [命令]"
    echo "  直接运行:  python3 main_full_auto.py --url '抖音链接'"
    echo ""
    
    echo -e "${CYAN}📚 使用指南:${NC}"
    echo "  查看文档:  cat README_FULL_AUTO.md"
    echo "  示例用法:  ./example_usage.sh"
    echo "  测试系统:  ./manage_full_auto.sh test"
    echo ""
    
    echo -e "${CYAN}⚙️  配置文件:${NC}"
    echo "  环境变量:  .env.full-auto"
    echo "  系统配置:  config/full_auto_config.yaml"
    echo "  素材库:    assets/"
    echo ""
    
    echo -e "${CYAN}🔧 依赖管理:${NC}"
    echo "  安装依赖:  pip3 install -r requirements-full-auto.txt"
    echo "  更新依赖:  pip3 install -r requirements-full-auto.txt --upgrade"
    echo "  清理缓存:  ./manage_full_auto.sh clean"
    echo ""
    
    echo -e "${YELLOW}⚠️  重要提醒:${NC}"
    echo "  1. 编辑 .env.full-auto 文件配置API密钥"
    echo "  2. 首次运行可能需要下载模型文件，请耐心等待"
    echo "  3. 抖音链接可能需要特殊处理，请确保链接有效"
    echo "  4. 发布功能需要手动操作，请按照指南进行"
    echo ""
    
    echo -e "${GREEN}📋 快速开始:${NC}"
    echo "  1. 配置API密钥: nano .env.full-auto"
    echo "  2. 启动系统: ./start_full_auto.sh"
    echo "  3. 输入抖音链接，选择发布平台"
    echo "  4. 等待流程完成，按照指南发布"
    echo ""
}

# 创建卸载脚本
create_uninstall_script() {
    log_step "8. 创建卸载脚本..."
    
    cat > uninstall_full_auto.sh << 'EOF'
#!/bin/bash
# 全自动化AI口播系统 - 卸载脚本

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}⚠️  警告: 这将删除全自动化AI口播系统${NC}"
echo -e "${YELLOW}     包括所有配置文件、缓存数据和生成的输出${NC}"
echo ""
read -p "确定要卸载吗？(y/N): " confirm

if [[ "$confirm" != "y" && "$confirm" != "Y" ]]; then
    echo "卸载已取消"
    exit 0
fi

echo "开始卸载..."

# 获取当前目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 1. 删除Python虚拟环境（如果存在）
if [ -d "venv" ]; then
    echo "删除Python虚拟环境..."
    rm -rf venv
fi

# 2. 删除配置文件
echo "删除配置文件..."
rm -f .env.full-auto
rm -rf config/

# 3. 删除缓存和临时文件
echo "删除缓存文件..."
rm -rf __pycache__ */__pycache__ */*/__pycache__
rm -rf logs/ outputs/ cache/

# 4. 删除素材库（可选）
read -p "是否删除素材库？(y/N): " delete_assets
if [[ "$delete_assets" == "y" || "$delete_assets" == "Y" ]]; then
    echo "删除素材库..."
    rm -rf assets/
fi

# 5. 删除安装脚本
echo "删除安装脚本..."
rm -f install-full-auto.sh
rm -f uninstall_full_auto.sh

# 6. 删除管理脚本（可选）
read -p "是否删除管理脚本？(y/N): " delete_scripts
if [[ "$delete_scripts" == "y" || "$delete_scripts" == "Y" ]]; then
    echo "删除管理脚本..."
    rm -f start_full_auto.sh manage_full_auto.sh example_usage.sh
fi

echo ""
echo -e "${GREEN}✅ 卸载完成${NC}"
echo ""
echo "注意: Python依赖包未删除，如需完全清理请运行:"
echo "  pip3 uninstall -r requirements-full-auto.txt -y"
EOF
    
    chmod +x uninstall_full_auto.sh
    log_info "卸载脚本已创建: uninstall_full_auto.sh"
}

# 主安装流程
main_install() {
    show_title
    
    # 执行安装步骤
    check_system
    install_python_deps
    install_chrome_driver
    setup_environment
    create_startup_scripts
    run_system_test
    create_uninstall_script
    show_installation_result
    
    show_complete
}

# 快速安装模式
quick_install() {
    echo "开始快速安装模式..."
    check_system
    install_python_deps
    setup_environment
    create_startup_scripts
    echo "快速安装完成！"
    echo "运行 ./start_full_auto.sh 启动系统"
}

# 仅安装依赖模式
install_deps_only() {
    echo "仅安装依赖..."
    check_system
    install_python_deps
    install_chrome_driver
    echo "依赖安装完成！"
}

# 显示使用说明
show_usage() {
    echo "使用方法: $0 [选项]"
    echo ""
    echo "全自动化AI口播系统 - 一键安装脚本"
    echo ""
    echo "选项:"
    echo "  无参数    完整安装（交互式）"
    echo "  quick    快速安装（最小配置）"
    echo "  deps     仅安装依赖"
    echo "  help     显示帮助信息"
    echo ""
    echo "示例:"
    echo "  $0               # 完整安装"
    echo "  $0 quick         # 快速安装"
    echo "  sudo $0          # 使用root权限安装"
    echo ""
    echo "系统要求:"
    echo "  Python 3.8+, 4GB RAM, 10GB存储空间"
    echo ""
}

# 主函数
main() {
    case "$1" in
        "quick")
            quick_install
            ;;
        "deps"|"dependencies")
            install_deps_only
            ;;
        "help"|"-h"|"--help")
            show_usage
            ;;
        "")
            main_install
            ;;
        *)
            echo "未知选项: $1"
            show_usage
            exit 1
            ;;
    esac
}

# 执行主函数
main "$@"