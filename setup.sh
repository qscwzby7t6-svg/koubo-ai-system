#!/bin/bash

# 智能体商业系统一键安装脚本
# 版本: v5.0.0
# 最后更新: 2024-05-10

set -e  # 遇到错误时退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查命令是否存在
check_command() {
    if ! command -v $1 &> /dev/null; then
        log_error "命令 $1 未找到，请先安装"
        return 1
    fi
    return 0
}

# 显示横幅
show_banner() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════╗"
    echo "║               智能体商业系统一键安装脚本                ║"
    echo "║                    版本: v5.0.0                          ║"
    echo "║              (HyperFrames 集成增强版)                   ║"
    echo "╚══════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

# 显示帮助
show_help() {
    echo "用法: $0 [选项]"
    echo ""
    echo "选项:"
    echo "  --help              显示此帮助信息"
    echo "  --minimal           最小安装（仅安装核心功能）"
    echo "  --full              完整安装（包括所有依赖和测试）"
    echo "  --docker            使用Docker安装"
    echo "  --update            更新已安装的系统"
    echo "  --reset             重置系统（删除所有生成的文件）"
    echo "  --test              安装后运行测试"
    echo ""
    echo "示例:"
    echo "  $0 --full           完整安装"
    echo "  $0 --docker         使用Docker安装"
    echo "  $0 --test           安装后运行测试"
}

# 检查环境
check_environment() {
    log_info "检查系统环境..."
    
    # 检查操作系统
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        OS="Linux"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        OS="macOS"
    elif [[ "$OSTYPE" == "cygwin" ]] || [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
        OS="Windows"
        log_error "Windows系统请使用WSL或Docker安装"
        exit 1
    else
        OS="其他"
        log_warning "未知操作系统，可能无法正常安装"
    fi
    
    log_info "操作系统: $OS"
    
    # 检查Python
    if check_command "python3"; then
        PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
        log_info "Python版本: $PYTHON_VERSION"
        
        # 检查Python版本
        PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
        PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
        if [[ $PYTHON_MAJOR -lt 3 ]] || ([[ $PYTHON_MAJOR -eq 3 ]] && [[ $PYTHON_MINOR -lt 9 ]]); then
            log_error "需要Python 3.9或更高版本，当前版本: $PYTHON_VERSION"
            exit 1
        fi
    else
        log_error "Python3未安装"
        exit 1
    fi
    
    # 检查pip
    if ! check_command "pip3"; then
        log_warning "pip3未安装，尝试安装..."
        if [[ "$OS" == "Linux" ]]; then
            sudo apt-get install -y python3-pip
        elif [[ "$OS" == "macOS" ]]; then
            brew install python3
        fi
    fi
    
    log_success "环境检查完成"
}

# 安装系统依赖
install_system_deps() {
    log_info "安装系统依赖..."
    
    if [[ "$OS" == "Linux" ]]; then
        # Ubuntu/Debian
        if command -v apt-get &> /dev/null; then
            sudo apt-get update
            sudo apt-get install -y \
                build-essential \
                curl \
                git \
                wget \
                unzip \
                ffmpeg \
                libsm6 \
                libxext6 \
                libxrender-dev \
                libgl1-mesa-glx
        fi
        
        # CentOS/RHEL
        if command -v yum &> /dev/null; then
            sudo yum install -y \
                gcc \
                gcc-c++ \
                make \
                curl \
                git \
                wget \
                unzip \
                ffmpeg \
                mesa-libGL
        fi
        
    elif [[ "$OS" == "macOS" ]]; then
        # 检查Homebrew
        if ! command -v brew &> /dev/null; then
            log_info "安装Homebrew..."
            /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
        fi
        
        brew install \
            ffmpeg \
            git \
            wget \
            curl
    fi
    
    log_success "系统依赖安装完成"
}

# 安装Node.js
install_nodejs() {
    log_info "安装Node.js..."
    
    # 检查现有版本
    if check_command "node"; then
        NODE_VERSION=$(node --version 2>&1 | cut -d'v' -f2)
        log_info "当前Node.js版本: $NODE_VERSION"
        
        # 检查版本是否>=22
        if [[ "$NODE_VERSION" < "22" ]]; then
            log_warning "Node.js版本过低，需要22+"
            NEED_UPGRADE=true
        else
            log_success "Node.js版本满足要求"
            return 0
        fi
    else
        NEED_UPGRADE=true
    fi
    
    if [[ "$NEED_UPGRADE" == true ]]; then
        log_info "安装/升级Node.js到22.x..."
        
        if [[ "$OS" == "Linux" ]]; then
            # 使用NodeSource安装
            curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
            sudo apt-get install -y nodejs
            
        elif [[ "$OS" == "macOS" ]]; then
            # 使用Homebrew安装
            brew install node@22
            echo 'export PATH="/opt/homebrew/opt/node@22/bin:$PATH"' >> ~/.zshrc
            source ~/.zshrc
        fi
        
        # 验证安装
        NODE_VERSION=$(node --version 2>&1 | cut -d'v' -f2)
        if [[ "$NODE_VERSION" > "21" ]]; then
            log_success "Node.js安装成功，版本: $NODE_VERSION"
        else
            log_error "Node.js安装失败"
            exit 1
        fi
    fi
    
    # 安装npm/yarn
    if check_command "npm"; then
        npm_version=$(npm --version)
        log_info "npm版本: $npm_version"
    else
        log_error "npm未安装"
        exit 1
    fi
}

# 安装Python依赖
install_python_deps() {
    log_info "安装Python依赖..."
    
    # 升级pip
    pip3 install --upgrade pip
    
    # 安装依赖
    if [[ -f "requirements.txt" ]]; then
        pip3 install -r requirements.txt
        
        # 检查是否安装成功
        python3 -c "import requests, numpy, moviepy, loguru" 2>/dev/null
        if [ $? -eq 0 ]; then
            log_success "Python依赖安装完成"
        else
            log_error "Python依赖安装失败"
            exit 1
        fi
    else
        log_error "requirements.txt文件不存在"
        exit 1
    fi
}

# 安装HyperFrames依赖
install_hyperframes_deps() {
    log_info "安装HyperFrames依赖..."
    
    if [[ -d "hyperframes-integration" ]]; then
        cd hyperframes-integration
        
        # 安装Node.js依赖
        npm install
        
        # 检查安装是否成功
        if [[ -d "node_modules" ]]; then
            log_success "HyperFrames依赖安装完成"
        else
            log_error "HyperFrames依赖安装失败"
            exit 1
        fi
        
        cd ..
    else
        log_warning "hyperframes-integration目录不存在，跳过HyperFrames安装"
    fi
}

# 配置环境
configure_environment() {
    log_info "配置环境..."
    
    # 创建配置文件
    if [[ ! -f ".env" ]] && [[ -f ".env.example" ]]; then
        cp .env.example .env
        log_info "已创建.env配置文件，请编辑该文件配置API密钥"
    fi
    
    # 创建目录结构
    mkdir -p \
        outputs \
        outputs/hyperframes \
        outputs/hyperframes/logs \
        outputs/hyperframes/videos \
        outputs/hyperframes/templates \
        outputs/hyperframes/cache \
        outputs/hyperframes/assets \
        temp \
        temp/hyperframes \
        logs \
        test_results \
        config
    
    # 创建默认配置文件
    if [[ ! -f "config/hyperframes_config.json" ]]; then
        cat > config/hyperframes_config.json << 'EOF'
{
  "mode": "development",
  "output_dir": "./outputs/hyperframes",
  "temp_dir": "./temp/hyperframes",
  "log_level": "INFO",
  "hyperframes_path": "./hyperframes-integration",
  "video_use_enabled": true,
  "wav2lip_enabled": true,
  "hyperframes_enabled": true,
  "cache_enabled": true,
  "parallel_processing": true,
  "quality": "high",
  "max_video_duration": 300,
  "supported_formats": ["mp4", "mov", "webm"],
  "default_resolution": "1920x1080"
}
EOF
        log_info "已创建HyperFrames配置文件"
    fi
    
    # 设置权限
    chmod +x main_commercial_hyperframes.py
    chmod +x test_full_system.py
    
    log_success "环境配置完成"
}

# 运行测试
run_tests() {
    log_info "运行系统测试..."
    
    if [[ -f "test_full_system.py" ]]; then
        python3 test_full_system.py
        
        if [ $? -eq 0 ]; then
            log_success "系统测试通过"
        else
            log_warning "系统测试失败，请检查日志"
        fi
    else
        log_error "测试文件不存在"
    fi
}

# 显示安装总结
show_summary() {
    echo ""
    echo -e "${GREEN}╔══════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║                   安装完成！                            ║${NC}"
    echo -e "${GREEN}╚══════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "${BLUE}📦 安装总结${NC}"
    echo -e "   系统版本: v5.0.0 (HyperFrames 集成增强版)"
    echo -e "   安装模式: ${INSTALL_MODE}"
    echo -e "   安装时间: $(date)"
    echo ""
    echo -e "${BLUE}🚀 快速开始${NC}"
    echo -e "   1. 配置API密钥:"
    echo -e "      nano .env  # 编辑配置文件"
    echo -e "   2. 运行测试:"
    echo -e "      python3 test_full_system.py"
    echo -e "   3. 启动系统:"
    echo -e "      python3 main_commercial_hyperframes.py"
    echo ""
    echo -e "${BLUE}📁 重要目录${NC}"
    echo -e "   配置文件: ./config/"
    echo -e "   输出文件: ./outputs/"
    echo -e "   日志文件: ./outputs/hyperframes/logs/"
    echo -e "   临时文件: ./temp/"
    echo ""
    echo -e "${BLUE}📚 文档${NC}"
    echo -e "   操作手册: cat OPERATION_MANUAL.md"
    echo -e "   快速安装: cat QUICK_INSTALL.md"
    echo -e "   HyperFrames: cat README_HYPERFRAMES.md"
    echo ""
    echo -e "${BLUE}🔧 故障排除${NC}"
    echo -e "   查看日志: tail -f outputs/hyperframes/logs/*.log"
    echo -e "   运行诊断: python3 -m src.diagnostics.system_check"
    echo ""
    echo -e "${YELLOW}⚠️  下一步${NC}"
    echo -e "   请务必配置 .env 文件中的API密钥"
    echo ""
    echo -e "${GREEN}🎉 智能体商业系统安装完成！开始您的创作之旅吧！${NC}"
}

# 最小安装
minimal_install() {
    INSTALL_MODE="最小安装"
    log_info "开始最小安装..."
    
    check_environment
    install_python_deps
    configure_environment
    
    log_success "最小安装完成"
}

# 完整安装
full_install() {
    INSTALL_MODE="完整安装"
    log_info "开始完整安装..."
    
    check_environment
    install_system_deps
    install_nodejs
    install_python_deps
    install_hyperframes_deps
    configure_environment
    
    log_success "完整安装完成"
}

# Docker安装
docker_install() {
    INSTALL_MODE="Docker安装"
    log_info "开始Docker安装..."
    
    # 检查Docker
    if ! check_command "docker"; then
        log_error "Docker未安装"
        exit 1
    fi
    
    # 检查Docker Compose
    if ! check_command "docker-compose"; then
        log_warning "Docker Compose未安装，尝试安装..."
        
        if [[ "$OS" == "Linux" ]]; then
            sudo apt-get install -y docker-compose
        elif [[ "$OS" == "macOS" ]]; then
            brew install docker-compose
        fi
    fi
    
    # 创建docker-compose.yml
    cat > docker-compose.yml << 'EOF'
version: '3.8'
services:
  koubo-ai:
    image: koubo-ai:latest
    build: .
    container_name: koubo-ai
    ports:
      - "8000:8000"
    volumes:
      - ./outputs:/app/outputs
      - ./config:/app/config
      - ./logs:/app/logs
    environment:
      - NODE_OPTIONS=--max-old-space-size=4096
    restart: unless-stopped
EOF

    # 创建Dockerfile
    cat > Dockerfile << 'EOF'
FROM node:22-alpine AS hyperframes-builder
WORKDIR /app/hyperframes
COPY hyperframes-integration/ .
RUN npm ci --only=production

FROM python:3.11-slim
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# 复制HyperFrames
COPY --from=hyperframes-builder /app/hyperframes /app/hyperframes

# 复制Python项目
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# 设置环境变量
ENV HYPERFRAMES_PATH=/app/hyperframes
ENV PYTHONPATH=/app

# 启动命令
CMD ["python", "main_commercial_hyperframes.py"]
EOF

    # 构建镜像
    log_info "构建Docker镜像..."
    docker build -t koubo-ai:latest .
    
    if [ $? -eq 0 ]; then
        log_success "Docker镜像构建成功"
    else
        log_error "Docker镜像构建失败"
        exit 1
    fi
    
    log_success "Docker安装完成"
}

# 更新系统
update_system() {
    log_info "更新系统..."
    
    # 备份配置文件
    if [[ -f ".env" ]]; then
        cp .env .env.backup
        log_info "已备份.env文件"
    fi
    
    # 更新代码
    if [[ -d ".git" ]]; then
        git pull origin main
    else
        log_warning "非Git仓库，跳过代码更新"
    fi
    
    # 更新依赖
    install_python_deps
    install_hyperframes_deps
    
    # 恢复配置文件
    if [[ -f ".env.backup" ]]; then
        mv .env.backup .env
    fi
    
    log_success "系统更新完成"
}

# 重置系统
reset_system() {
    log_warning "这将删除所有生成的文件，包括输出、日志和缓存"
    read -p "确定要重置系统吗？(y/N): " -n 1 -r
    echo
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        log_info "重置系统..."
        
        # 删除生成的文件
        rm -rf \
            outputs \
            temp \
            logs \
            test_results \
            __pycache__ \
            src/__pycache__ \
            src/*/__pycache__
        
        # 删除node_modules（可选）
        read -p "是否删除node_modules？这需要重新安装依赖 (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            rm -rf hyperframes-integration/node_modules
        fi
        
        log_success "系统重置完成"
    else
        log_info "取消重置"
    fi
}

# 主函数
main() {
    show_banner
    
    # 默认安装模式
    INSTALL_MODE="完整安装"
    RUN_TESTS=false
    
    # 解析参数
    if [[ $# -eq 0 ]]; then
        # 默认完整安装
        full_install
        RUN_TESTS=true
    else
        case $1 in
            --help)
                show_help
                exit 0
                ;;
            --minimal)
                minimal_install
                ;;
            --full)
                full_install
                RUN_TESTS=true
                ;;
            --docker)
                docker_install
                ;;
            --update)
                update_system
                ;;
            --reset)
                reset_system
                exit 0
                ;;
            --test)
                run_tests
                exit 0
                ;;
            *)
                log_error "未知参数: $1"
                show_help
                exit 1
                ;;
        esac
    fi
    
    # 运行测试
    if [[ "$RUN_TESTS" == true ]]; then
        run_tests
    fi
    
    # 显示总结
    show_summary
}

# 运行主函数
main "$@"