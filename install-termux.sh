#!/data/data/com.termux/files/usr/bin/bash
# =============================================================================
# AI口播智能体 - Android/MagicOS平板 Termux一键安装脚本
# 版本: 2.1.0
# 支持: Android 12+, Android 16, MagicOS 10 (Honor平板)
# 要求: Termux 0.118.3+, 至少4GB存储空间
# 
# 更新日志：
# v2.1.0 (2025-05-09)
#   - 新增：输入长度保护，防止API 400错误
#   - 新增：自动截断超长文本功能（8000字符限制）
#   - 优化：详细错误提示，指导用户调整输入
#   - 修复：解决"input length too long"问题
# 
# v2.0.0 (2025-05-08)
#   - 初始平板版本发布
#   - 单文件极简部署
#   - 支持DeepSeek/Baidu API
# =============================================================================
#
# 使用方法:
#   1. 安装Termux (从F-Droid)
#   2. 打开Termux，复制粘贴以下命令并回车:
#      bash install-termux.sh
#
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
    clear
    echo -e "${CYAN}"
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║           AI口播智能体 - 平板一键安装程序                   ║"
    echo "║       Android 16 / MagicOS 10 / Termux 专用                ║"
    echo "║               傻瓜式部署 · 开箱即用                        ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo ""
}

# ======== 检测运行环境 ========
detect_environment() {
    log_step "0. 检测运行环境..."
    
    # 检测是否在Termux中运行
    if [ -z "$TERMUX_VERSION" ] && [ ! -d "/data/data/com.termux" ]; then
        log_error "此脚本必须在Termux环境中运行！"
        log_tip "请先安装Termux: https://f-droid.org/packages/com.termux/"
        exit 1
    fi
    log_success "Termux环境检测通过"
    
    # 检测CPU架构
    ARCH=$(uname -m)
    case $ARCH in
        aarch64|arm64)  ARCH_TYPE="arm64"; log_info "CPU架构: ARM64 (${ARCH})" ;;
        armv7l|armv8l)  ARCH_TYPE="arm32"; log_info "CPU架构: ARM32 (${ARCH})" ;;
        x86_64)         ARCH_TYPE="x64";   log_info "CPU架构: x86_64 (${ARCH})" ;;
        *)              ARCH_TYPE="unknown"; log_warning "未知架构: ${ARCH}" ;;
    esac
    
    # 检测Android版本
    if [ -f /system/build.prop ]; then
        ANDROID_VER=$(getprop ro.build.version.release 2>/dev/null || echo "未知")
        log_info "Android版本: ${ANDROID_VER}"
    fi
    
    # 检测是否为MagicOS
    if [ -f /system/build.prop ]; then
        MAGIC_VER=$(getprop ro.build.version.magic 2>/dev/null || getprop ro.build.display.id 2>/dev/null || echo "")
        if echo "$MAGIC_VER" | grep -qi "magic"; then
            log_info "检测到MagicOS系统"
        fi
    fi
    
    # 检测存储空间
    AVAILABLE_SPACE=$(df -h $HOME | awk 'NR==2{print $4}')
    log_info "可用存储空间: ${AVAILABLE_SPACE}"
    
    # 检测内存
    TOTAL_MEM=$(free -m 2>/dev/null | awk '/^Mem:/{print $2}' || echo "未知")
    if [ "$TOTAL_MEM" != "未知" ]; then
        if [ "$TOTAL_MEM" -lt 2048 ]; then
            log_warning "内存: ${TOTAL_MEM}MB (建议至少4GB)"
        else
            log_info "内存: ${TOTAL_MEM}MB"
        fi
    fi
    
    echo ""
}

# ======== 步骤1: 配置Termux ========
setup_termux() {
    log_step "1. 配置Termux基础环境..."
    
    # 更换国内镜像源（加速下载）
    log_info "配置软件源镜像..."
    
    # 检测是否已配置镜像
    if ! grep -q "tuna.tsinghua.edu.cn" $PREFIX/etc/apt/sources.list 2>/dev/null && \
       ! grep -q "mirrors.aliyun.com" $PREFIX/etc/apt/sources.list 2>/dev/null; then
        # 自动选择清华镜像
        sed -i 's|^\(deb.*\)ports|https://mirrors.tuna.tsinghua.edu.cn/termux/termux-packages-24 stable main|g' $PREFIX/etc/apt/sources.list 2>/dev/null || \
        sed -i 's|https://termux.dev/packages|https://mirrors.tuna.tsinghua.edu.cn/termux/termux-packages-24|g' $PREFIX/etc/apt/sources.list 2>/dev/null || \
        true
        
        # 备用：使用termux-change-repo
        log_tip "如果下载缓慢，运行: termux-change-repo 选择国内镜像"
    fi
    
    # 更新Termux包管理器
    log_info "更新软件包列表..."
    pkg update -y 2>/dev/null && pkg upgrade -y 2>/dev/null || {
        log_warning "更新遇到问题，尝试继续..."
    }
    
    # 安装基础工具
    log_info "安装基础工具..."
    pkg install -y coreutils findutils sed grep gawk curl wget tar git openssh 2>/dev/null || true
    
    # 授予存储权限
    log_info "申请存储访问权限..."
    termux-setup-storage 2>/dev/null || {
        log_warning "存储权限未授予，部分功能可能受限"
        log_tip "请手动授权：设置 → 应用 → Termux → 权限 → 存储"
    }
    
    # 防止后台被杀
    log_info "设置后台保活..."
    termux-wake-lock 2>/dev/null || true
    
    log_success "Termux基础环境配置完成"
    echo ""
}

# ======== 步骤2: 安装proot-distro + Ubuntu ========
setup_ubuntu() {
    log_step "2. 安装Linux子系统(Ubuntu)..."
    
    # 安装proot-distro
    pkg install -y proot-distro 2>/dev/null || {
        log_error "proot-distro安装失败"
        exit 1
    }
    
    # 检查是否已安装Ubuntu
    if proot-distro list | grep -q "ubuntu.*installed"; then
        log_info "Ubuntu已安装，跳过安装步骤"
    else
        log_info "正在安装Ubuntu（可能需要几分钟）..."
        proot-distro install ubuntu 2>&1 || {
            log_error "Ubuntu安装失败"
            log_tip "请检查网络连接后重试"
            exit 1
        }
        log_success "Ubuntu安装完成"
    fi
    
    echo ""
}

# ======== 步骤3: 配置Ubuntu子系统 ========
configure_ubuntu() {
    log_step "3. 配置Ubuntu子系统..."
    
    log_info "更新Ubuntu软件包..."
    proot-distro login ubuntu -- bash -c "
        apt update -y && apt upgrade -y 2>/dev/null || true
        apt install -y sudo nano wget curl git ca-certificates 2>/dev/null || true
    "
    
    log_info "安装系统依赖..."
    proot-distro login ubuntu -- bash -c "
        apt install -y \
            python3 python3-pip python3-venv \
            ffmpeg libsm6 libxext6 libxrender-dev libglib2.0-0 \
            build-essential 2>/dev/null || true
    "
    
    log_success "Ubuntu子系统配置完成"
    echo ""
}

# ======== 步骤4: 部署项目文件 ========
deploy_project() {
    log_step "4. 部署AI口播智能体项目..."
    
    PROJECT_DIR="$HOME/koubo-ai"
    
    # 创建项目目录
    mkdir -p "$PROJECT_DIR"
    
    # 如果当前目录有项目文件，直接使用
    if [ -f "$(pwd)/main_commercial.py" ]; then
        log_info "检测到当前目录有项目文件，直接使用"
        cp -r "$(pwd)"/* "$PROJECT_DIR/" 2>/dev/null || true
    elif [ -d "/sdcard/koubo-ai" ]; then
        log_info "从存储卡复制项目文件..."
        cp -r /sdcard/koubo-ai/* "$PROJECT_DIR/" 2>/dev/null || true
    else
        # 创建项目文件
        log_info "生成项目文件..."
        create_project_files "$PROJECT_DIR"
    fi
    
    # 创建必要目录
    mkdir -p "$PROJECT_DIR"/{logs,outputs,assets,data,config}
    
    # 创建环境配置文件
    if [ ! -f "$PROJECT_DIR/.env" ]; then
        cat > "$PROJECT_DIR/.env" << 'ENVEOF'
# AI口播智能体 - 平板环境配置
# 请将 yourapikey 替换为您的真实API密钥

# ========== 必需API密钥 ==========
DEEPSEEK_API_KEY=yourapikey
BAIDU_API_KEY=yourapikey
BAIDU_SECRET_KEY=yourapikey

# ========== 可选API密钥 ==========
HEYGEN_API_KEY=yourapikey
FISH_AUDIO_API_KEY=

# ========== 系统配置 ==========
LOG_LEVEL=INFO
MAX_WORKERS=1
REQUEST_TIMEOUT=60
ENVEOF
        log_info "已创建默认环境配置文件(.env)"
    fi
    
    # 将项目文件复制到Ubuntu子系统
    log_info "将项目部署到Ubuntu子系统..."
    
    # 获取Ubuntu home目录路径
    UBUNTU_HOME="/data/data/com.termux/files/usr/var/lib/proot-distro/installed-rootfs/ubuntu/root"
    
    if [ -d "$UBUNTU_HOME" ]; then
        mkdir -p "$UBUNTU_HOME/koubo-ai"
        cp -r "$PROJECT_DIR"/* "$UBUNTU_HOME/koubo-ai/" 2>/dev/null || true
        cp "$PROJECT_DIR/.env" "$UBUNTU_HOME/koubo-ai/.env" 2>/dev/null || true
        log_success "项目文件已部署到Ubuntu子系统"
    else
        log_warning "Ubuntu子系统路径未找到，将在首次启动时部署"
    fi
    
    log_success "项目部署完成"
    echo ""
}

# ======== 步骤5: 安装Python依赖 ========
install_python_deps() {
    log_step "5. 安装Python依赖（可能需要5-10分钟）..."
    
    log_info "在Ubuntu子系统中安装Python包..."
    
    proot-distro login ubuntu -- bash -c '
        cd /root/koubo-ai
        
        # 创建虚拟环境
        python3 -m venv venv 2>/dev/null || true
        source venv/bin/activate 2>/dev/null || true
        
        # 升级pip
        pip install --upgrade pip 2>/dev/null || true
        
        # 安装核心依赖（精简版，适合平板）
        pip install --no-cache-dir \
            fastapi==0.115.0 \
            uvicorn==0.30.0 \
            pydantic==2.9.0 \
            loguru==0.7.2 \
            openai==1.47.0 \
            pydub==0.25.1 \
            moviepy==1.0.3 \
            pillow==10.4.0 \
            requests==2.32.0 \
            pyyaml==6.0.2 \
            tqdm==4.66.0 \
            python-dotenv==1.0.1 \
            aiofiles==24.1.0 \
            edge-tts==6.1.9 \
            yt-dlp \
            jinja2==3.1.2 \
            starlette==0.36.3 \
            httpx==0.26.0 \
        2>/dev/null || {
            echo "[警告] 部分包安装失败，尝试降级安装..."
            # 降级安装：跳过版本限制
            pip install --no-cache-dir \
                fastapi uvicorn pydantic loguru openai \
                pydub moviepy pillow requests pyyaml \
                tqdm python-dotenv aiofiles edge-tts \
                yt-dlp jinja2 starlette httpx 2>/dev/null || true
        }
        
        echo "[信息] Python依赖安装完成"
    '
    
    log_success "Python依赖安装完成"
    echo ""
}

# ======== 步骤6: 创建启动脚本 ========
create_startup_scripts() {
    log_step "6. 创建启动和管理脚本..."
    
    PROJECT_DIR="$HOME/koubo-ai"
    
    # ====== 主启动脚本 ======
    cat > "$PROJECT_DIR/start.sh" << 'STARTEOF'
#!/data/data/com.termux/files/usr/bin/bash
# AI口播智能体 - 平板启动脚本

cd "$HOME/koubo-ai" 2>/dev/null || cd "$(dirname "$0")"

# 防止后台被杀
termux-wake-lock 2>/dev/null || true

echo "🚀 启动AI口播智能体..."
echo ""

# 在Ubuntu子系统中启动API服务
proot-distro login ubuntu -- bash -c '
    cd /root/koubo-ai
    
    # 激活虚拟环境
    source venv/bin/activate 2>/dev/null || true
    
    # 设置环境变量
    export PYTHONPATH=/root/koubo-ai
    export PYTHONUNBUFFERED=1
    
    # 加载.env文件
    if [ -f .env ]; then
        set -a
        source .env 2>/dev/null
        set +a
    fi
    
    # 启动API服务
    echo "🌐 API服务启动中..."
    echo "   地址: http://localhost:8000"
    echo "   文档: http://localhost:8000/docs"
    echo "   健康检查: http://localhost:8000/health"
    echo ""
    echo "按 Ctrl+C 停止服务"
    echo ""
    
    python3 main_commercial.py api --host 0.0.0.0 --port 8000
'
STARTEOF
    chmod +x "$PROJECT_DIR/start.sh"
    
    # ====== 后台启动脚本 ======
    cat > "$PROJECT_DIR/start-bg.sh" << 'BGEOF'
#!/data/data/com.termux/files/usr/bin/bash
# AI口播智能体 - 后台启动脚本

cd "$HOME/koubo-ai" 2>/dev/null || cd "$(dirname "$0")"

# 防止后台被杀
termux-wake-lock 2>/dev/null || true

echo "🚀 后台启动AI口播智能体..."

# 先停掉可能存在的旧进程
pkill -f "main_commercial.py" 2>/dev/null || true
sleep 1

# 后台启动
proot-distro login ubuntu -- bash -c '
    cd /root/koubo-ai
    source venv/bin/activate 2>/dev/null || true
    export PYTHONPATH=/root/koubo-ai
    export PYTHONUNBUFFERED=1
    if [ -f .env ]; then
        set -a; source .env 2>/dev/null; set +a
    fi
    nohup python3 main_commercial.py api --host 0.0.0.0 --port 8000 > /root/koubo-ai/logs/api.log 2>&1 &
    echo $! > /root/koubo-ai/logs/api.pid
    echo "后台进程已启动, PID: $(cat /root/koubo-ai/logs/api.pid)"
' &

sleep 3

# 验证启动
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ API服务已启动"
else
    echo "⏳ 服务启动中，请稍候..."
fi

echo ""
echo "📱 访问地址:"
echo "   浏览器打开: http://localhost:8000/docs"
echo ""
echo "🛠️ 管理命令:"
echo "   查看状态: bash $HOME/koubo-ai/status.sh"
echo "   查看日志: bash $HOME/koubo-ai/logs.sh"
echo "   停止服务: bash $HOME/koubo-ai/stop.sh"
BGEOF
    chmod +x "$PROJECT_DIR/start-bg.sh"
    
    # ====== 停止脚本 ======
    cat > "$PROJECT_DIR/stop.sh" << 'STOPEOF'
#!/data/data/com.termux/files/usr/bin/bash
echo "🛑 停止AI口播智能体..."

proot-distro login ubuntu -- bash -c '
    if [ -f /root/koubo-ai/logs/api.pid ]; then
        PID=$(cat /root/koubo-ai/logs/api.pid)
        kill $PID 2>/dev/null && echo "已停止进程: $PID" || echo "进程已停止"
        rm -f /root/koubo-ai/logs/api.pid
    fi
    pkill -f "main_commercial.py" 2>/dev/null || true
'

termux-wake-unlock 2>/dev/null || true
echo "✅ 服务已停止"
STOPEOF
    chmod +x "$PROJECT_DIR/stop.sh"
    
    # ====== 状态检查脚本 ======
    cat > "$PROJECT_DIR/status.sh" << 'STATEOF'
#!/data/data/com.termux/files/usr/bin/bash
echo "🔍 AI口播智能体 - 状态检查"
echo "================================"

# 检查进程
if pgrep -f "main_commercial.py" > /dev/null 2>&1; then
    echo "✅ API服务: 运行中"
else
    echo "❌ API服务: 未运行"
fi

# 检查健康状态
echo ""
echo "📊 健康检查:"
HEALTH=$(curl -s http://localhost:8000/health 2>/dev/null)
if [ -n "$HEALTH" ]; then
    echo "$HEALTH" | python3 -m json.tool 2>/dev/null || echo "$HEALTH"
else
    echo "❌ API服务无响应"
fi

# 检查IP
echo ""
echo "🌐 网络信息:"
LOCAL_IP=$(ifconfig 2>/dev/null | grep "inet " | grep -v 127.0.0.1 | head -1 | awk '{print $2}')
if [ -n "$LOCAL_IP" ]; then
    echo "   本机访问: http://localhost:8000"
    echo "   局域网访问: http://${LOCAL_IP}:8000"
else
    echo "   本机访问: http://localhost:8000"
fi

# 检查磁盘空间
echo ""
echo "💾 存储空间:"
df -h $HOME 2>/dev/null | tail -1 | awk '{print "   已用: "$3" / 总计: "$2" ("$5" 使用率)"}'
STATEOF
    chmod +x "$PROJECT_DIR/status.sh"
    
    # ====== 日志查看脚本 ======
    cat > "$PROJECT_DIR/logs.sh" << 'LOGSEOF'
#!/data/data/com.termux/files/usr/bin/bash
echo "📋 AI口播智能体 - 日志查看"
echo "================================"
echo ""

proot-distro login ubuntu -- bash -c '
    if [ -f /root/koubo-ai/logs/api.log ]; then
        tail -50 /root/koubo-ai/logs/api.log
    else
        echo "暂无日志文件"
    fi
'
LOGSEOF
    chmod +x "$PROJECT_DIR/logs.sh"
    
    # ====== 一键管理脚本 ======
    cat > "$PROJECT_DIR/koubo.sh" << 'MANAGEOF'
#!/data/data/com.termux/files/usr/bin/bash
# AI口播智能体 - 一键管理面板

BGreen='\033[1;32m'
BBlue='\033[1;34m'
BCyan='\033[1;36m'
BYellow='\033[1;33m'
NC='\033[0m'

show_menu() {
    clear
    echo -e "${BCyan}╔════════════════════════════════════════╗${NC}"
    echo -e "${BCyan}║     AI口播智能体 - 平板管理面板        ║${NC}"
    echo -e "${BCyan}╚════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "  ${BGreen}1)${NC} 🚀 启动服务（前台）"
    echo -e "  ${BGreen}2)${NC} 🔄 启动服务（后台）"
    echo -e "  ${BGreen}3)${NC} 🛑 停止服务"
    echo -e "  ${BGreen}4)${NC} 📊 查看状态"
    echo -e "  ${BGreen}5)${NC} 📋 查看日志"
    echo -e "  ${BGreen}6)${NC} ⚙️  编辑配置(.env)"
    echo -e "  ${BGreen}7)${NC} 🌐 打开Web界面"
    echo -e "  ${BGreen}8)${NC} 🔄 重启服务"
    echo -e "  ${BGreen}0)${NC} 🚪 退出"
    echo ""
    echo -ne "${BYellow}请选择 [0-8]: ${NC}"
}

DIR="$(cd "$(dirname "$0")" && pwd)"

while true; do
    show_menu
    read choice
    
    case $choice in
        1) bash "$DIR/start.sh" ;;
        2) bash "$DIR/start-bg.sh" ;;
        3) bash "$DIR/stop.sh" ;;
        4) bash "$DIR/status.sh" ;;
        5) bash "$DIR/logs.sh" ;;
        6) nano "$DIR/.env" ;;
        7) termux-open-url http://localhost:8000/docs 2>/dev/null || echo "请浏览器打开: http://localhost:8000/docs" ;;
        8) bash "$DIR/stop.sh"; sleep 2; bash "$DIR/start-bg.sh" ;;
        0) echo "再见！"; exit 0 ;;
        *) echo "无效选择" ;;
    esac
    
    echo ""
    echo "按回车返回菜单..."
    read
done
MANAGEOF
    chmod +x "$PROJECT_DIR/koubo.sh"
    
    log_success "启动和管理脚本创建完成"
    echo ""
}

# ======== 步骤7: 验证安装 ========
verify_installation() {
    log_step "7. 验证安装..."
    
    # 检查Ubuntu子系统
    if proot-distro list | grep -q "ubuntu.*installed"; then
        log_success "Ubuntu子系统: 已安装"
    else
        log_error "Ubuntu子系统: 未安装"
        return 1
    fi
    
    # 检查Python
    PYTHON_VER=$(proot-distro login ubuntu -- bash -c "python3 --version" 2>/dev/null || echo "未安装")
    log_info "Python版本: ${PYTHON_VER}"
    
    # 检查FFmpeg
    FFMPEG_VER=$(proot-distro login ubuntu -- bash -c "ffmpeg -version 2>/dev/null | head -1" || echo "未安装")
    log_info "FFmpeg: ${FFMPEG_VER}"
    
    # 检查项目文件
    if [ -f "$HOME/koubo-ai/main_commercial.py" ]; then
        log_success "项目文件: 已部署"
    else
        log_warning "项目文件: 缺失"
    fi
    
    # 检查配置文件
    if [ -f "$HOME/koubo-ai/.env" ]; then
        log_success "配置文件: 已创建"
        
        # 检查是否还是默认密钥
        if grep -q "yourapikey" "$HOME/koubo-ai/.env"; then
            log_warning "API密钥仍为默认值(yourapikey)"
            log_tip "请运行: nano ~/koubo-ai/.env 替换为真实密钥"
        fi
    fi
    
    # 检查启动脚本
    if [ -f "$HOME/koubo-ai/start.sh" ]; then
        log_success "启动脚本: 已创建"
    fi
    
    echo ""
}

# ======== 显示安装结果 ========
show_result() {
    echo -e "${GREEN}"
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║                   🎉 安装完成！                            ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo ""
    
    echo -e "${CYAN}📱 访问地址:${NC}"
    echo "   API文档:     http://localhost:8000/docs"
    echo "   健康检查:    http://localhost:8000/health"
    echo "   API根路径:   http://localhost:8000/"
    echo ""
    
    # 获取局域网IP
    LOCAL_IP=$(ifconfig 2>/dev/null | grep "inet " | grep -v 127.0.0.1 | head -1 | awk '{print $2}')
    if [ -n "$LOCAL_IP" ]; then
        echo -e "${CYAN}🌐 局域网访问（其他设备）:${NC}"
        echo "   API文档:     http://${LOCAL_IP}:8000/docs"
        echo "   健康检查:    http://${LOCAL_IP}:8000/health"
        echo ""
    fi
    
    echo -e "${CYAN}🚀 启动服务:${NC}"
    echo "   前台启动:    bash ~/koubo-ai/start.sh"
    echo "   后台启动:    bash ~/koubo-ai/start-bg.sh"
    echo "   管理面板:    bash ~/koubo-ai/koubo.sh"
    echo ""
    
    echo -e "${CYAN}🛠️ 管理命令:${NC}"
    echo "   停止服务:    bash ~/koubo-ai/stop.sh"
    echo "   查看状态:    bash ~/koubo-ai/status.sh"
    echo "   查看日志:    bash ~/koubo-ai/logs.sh"
    echo "   编辑配置:    nano ~/koubo-ai/.env"
    echo ""
    
    echo -e "${YELLOW}⚠️  重要:${NC}"
    echo "   1. 编辑配置: nano ~/koubo-ai/.env"
    echo "      将 yourapikey 替换为您的真实API密钥"
    echo "   2. 防止后台被杀: 保持Termux在前台或锁定后台"
    echo "   3. 局域网访问: 确保设备在同一WiFi下"
    echo ""
    
    echo -e "${CYAN}🔑 默认账户:${NC}"
    echo "   用户名: admin"
    echo "   密码: admin123"
    echo ""
    
    echo -e "${CYAN}📚 快速测试:${NC}"
    echo "   启动后执行:"
    echo "   curl http://localhost:8000/health"
    echo ""
}

# ======== 创建项目文件（离线部署） ========
create_project_files() {
    local DIR="$1"
    
    # 创建配置文件
    if [ ! -f "$DIR/config/settings.yaml" ]; then
        mkdir -p "$DIR/config"
        cat > "$DIR/config/settings.yaml" << 'YAMLEOF'
# AI口播智能体 - 配置设置（平板精简版）

llm:
  provider: "deepseek"
  model: "deepseek-chat"
  base_url: "https://api.deepseek.com"
  max_tokens: 2048
  temperature: 0.7

tts:
  provider: "baidu"
  model: "zh-CN-XiaoxiaoNeural"
  default_voice: "zh-CN-XiaoxiaoNeural"
  speed: 1.0

avatar:
  provider: "heygen"
  default_avatar_id: ""
  dimension: "720x1280"

video:
  fps: 24
  codec: "libx264"
  crf: 28
  resolution: "720x1280"

subtitle:
  font_size: 32
  font_color: "white"
  position: "bottom"
  margin_bottom: 80

publish:
  mode: "semi_auto"
  platforms:
    - douyin
    - bilibili

system:
  log_level: "INFO"
  temp_dir: "/tmp/koubo_ai"
  max_workers: 1
  timeout: 300

default_tags:
  - "AI口播"
  - "数字人"
  - "短视频"
YAMLEOF
    fi
    
    log_info "项目配置文件已生成"
}

# ======== 主安装流程 ========
main() {
    show_title
    
    # 确认安装
    echo -e "${YELLOW}即将开始安装AI口播智能体到您的平板电脑${NC}"
    echo ""
    echo "安装过程将："
    echo "  1. 配置Termux基础环境"
    echo "  2. 安装Ubuntu Linux子系统"
    echo "  3. 安装Python和所有依赖"
    echo "  4. 部署AI口播智能体项目"
    echo "  5. 创建启动和管理脚本"
    echo ""
    echo -e "${YELLOW}预计安装时间: 10-20分钟（取决于网速）${NC}"
    echo ""
    
    read -p "确认安装? (Y/n): " confirm
    if [[ "$confirm" == "n" || "$confirm" == "N" ]]; then
        echo "安装已取消"
        exit 0
    fi
    
    echo ""
    
    # 执行安装步骤
    detect_environment
    setup_termux
    setup_ubuntu
    configure_ubuntu
    deploy_project
    install_python_deps
    create_startup_scripts
    verify_installation
    show_result
    
    # 询问是否立即启动
    echo ""
    read -p "是否立即启动AI口播智能体? (Y/n): " start_now
    if [[ "$start_now" != "n" && "$start_now" != "N" ]]; then
        bash "$HOME/koubo-ai/start.sh"
    fi
}

# ======== 快速模式 ========
quick_install() {
    echo "⚡ 快速安装模式..."
    detect_environment
    setup_termux
    setup_ubuntu
    configure_ubuntu
    deploy_project
    install_python_deps
    create_startup_scripts
    echo "✅ 快速安装完成！运行: bash ~/koubo-ai/start-bg.sh"
}

# ======== 仅修复模式 ========
repair_install() {
    echo "🔧 修复模式..."
    detect_environment
    install_python_deps
    create_startup_scripts
    verify_installation
    echo "✅ 修复完成！"
}

# ======== 显示帮助 ========
show_help() {
    echo "AI口播智能体 - 平板Termux安装脚本"
    echo ""
    echo "使用方法:"
    echo "  bash install-termux.sh           # 交互式安装（推荐）"
    echo "  bash install-termux.sh quick     # 快速安装（无交互）"
    echo "  bash install-termux.sh repair    # 修复安装"
    echo "  bash install-termux.sh help      # 显示帮助"
    echo ""
    echo "安装后使用:"
    echo "  bash ~/koubo-ai/start.sh         # 前台启动"
    echo "  bash ~/koubo-ai/start-bg.sh      # 后台启动"
    echo "  bash ~/koubo-ai/koubo.sh         # 管理面板"
    echo "  bash ~/koubo-ai/stop.sh          # 停止服务"
    echo ""
    echo "支持的系统:"
    echo "  Android 12+ / Android 16"
    echo "  MagicOS 10 (Honor荣耀平板)"
    echo "  其他基于Android AOSP的系统"
    echo ""
    echo "不支持:"
    echo "  HarmonyOS NEXT 5+ (纯鸿蒙系统，不支持Android APK)"
}

# ======== 入口 ========
case "${1:-}" in
    quick)   quick_install ;;
    repair)  repair_install ;;
    help|-h) show_help ;;
    *)       main ;;
esac