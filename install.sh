#!/bin/bash
# =============================================================================
# AI口播智能体 - 一键傻瓜式安装脚本
# 版本: 2.1.0
# 要求: Ubuntu/Debian/CentOS系统，支持Docker环境
# 
# 更新日志：
# v2.1.0 (2025-05-09)
#   - 新增：输入长度保护，防止API 400错误
#   - 新增：自动截断超长文本功能
#   - 优化：LLM客户端错误处理更详细
#   - 修复：解决"input length too long"问题
# 
# v2.0.0 (2025-05-08)
#   - 初始商业版本发布
#   - 支持DeepSeek/Baidu/HeyGen多API
#   - 完整的商业系统功能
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
    echo "║                    AI口播智能体 一键安装                     ║"
    echo "║              傻瓜式部署方案 - 开箱即用                        ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo ""
}

# 显示完成信息
show_complete() {
    echo ""
    echo -e "${GREEN}"
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║                    安装完成！🎉                              ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

# 检查系统
check_system() {
    log_step "1. 检查系统环境..."
    
    # 检查操作系统
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        OS=$NAME
        VER=$VERSION_ID
        log_info "操作系统: $OS $VER"
    else
        OS=$(uname -s)
        log_info "操作系统: $OS"
    fi
    
    # 检查是否为root用户
    if [ "$EUID" -ne 0 ]; then
        log_warning "建议使用root权限运行安装脚本"
        log_tip "可以使用: sudo bash install.sh"
    fi
    
    # 检查内存
    total_mem=$(free -m | awk '/^Mem:/{print $2}')
    if [ "$total_mem" -lt 2048 ]; then
        log_warning "系统内存: ${total_mem}MB (建议至少2GB)"
    else
        log_info "系统内存: ${total_mem}MB"
    fi
    
    # 检查磁盘空间
    disk_space=$(df -h . | awk 'NR==2{print $4}')
    log_info "可用磁盘空间: $disk_space"
    
    log_success "系统检查完成"
}

# 安装Docker和Docker Compose
install_docker() {
    log_step "2. 安装Docker环境..."
    
    # 检查Docker是否已安装
    if command -v docker &> /dev/null; then
        docker_version=$(docker --version | cut -d' ' -f3 | tr -d ',')
        log_info "Docker已安装: $docker_version"
    else
        log_info "正在安装Docker..."
        
        # 根据不同系统安装Docker
        if [ -f /etc/debian_version ]; then
            # Debian/Ubuntu
            apt-get update
            apt-get install -y apt-transport-https ca-certificates curl software-properties-common
            curl -fsSL https://download.docker.com/linux/ubuntu/gpg | apt-key add -
            add-apt-repository "deb [arch=amd64] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable"
            apt-get update
            apt-get install -y docker-ce docker-ce-cli containerd.io
        elif [ -f /etc/redhat-release ]; then
            # CentOS/RHEL
            yum install -y yum-utils
            yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
            yum install -y docker-ce docker-ce-cli containerd.io
            systemctl start docker
            systemctl enable docker
        else
            log_error "不支持的操作系统，请手动安装Docker"
            exit 1
        fi
        
        log_success "Docker安装完成"
    fi
    
    # 检查Docker Compose是否已安装
    if command -v docker-compose &> /dev/null; then
        compose_version=$(docker-compose --version | cut -d' ' -f3 | tr -d ',')
        log_info "Docker Compose已安装: $compose_version"
    else
        log_info "正在安装Docker Compose..."
        
        # 安装最新版Docker Compose
        curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
        chmod +x /usr/local/bin/docker-compose
        
        # 创建软链接
        ln -sf /usr/local/bin/docker-compose /usr/bin/docker-compose 2>/dev/null || true
        
        log_success "Docker Compose安装完成"
    fi
    
    # 测试Docker安装
    if docker --version > /dev/null 2>&1 && docker-compose --version > /dev/null 2>&1; then
        log_success "Docker环境就绪"
    else
        log_error "Docker环境测试失败"
        exit 1
    fi
}

# 准备项目文件
prepare_project() {
    log_step "3. 准备项目文件..."
    
    # 创建项目目录
    PROJECT_DIR="/opt/koubo-ai"
    if [ ! -d "$PROJECT_DIR" ]; then
        mkdir -p "$PROJECT_DIR"
        log_info "创建项目目录: $PROJECT_DIR"
    fi
    
    # 复制文件到项目目录
    if [ "$(pwd)" != "$PROJECT_DIR" ]; then
        log_info "复制项目文件到 $PROJECT_DIR ..."
        
        # 复制所有必需文件
        cp -r ./* "$PROJECT_DIR" 2>/dev/null || true
        cp .env.example "$PROJECT_DIR/.env" 2>/dev/null || true
        
        # 进入项目目录
        cd "$PROJECT_DIR"
    fi
    
    # 创建必要目录
    mkdir -p {logs,outputs,assets,data,config,backups} 2>/dev/null || true
    log_success "项目目录结构创建完成"
}

# 配置环境变量
setup_environment() {
    log_step "4. 配置环境变量..."
    
    ENV_FILE=".env"
    ENV_EXAMPLE=".env.example"
    
    if [ ! -f "$ENV_FILE" ] && [ -f "$ENV_EXAMPLE" ]; then
        cp "$ENV_EXAMPLE" "$ENV_FILE"
        log_info "已创建环境配置文件: $ENV_FILE"
    fi
    
    if [ -f "$ENV_FILE" ]; then
        # 配置默认API密钥（使用yourapikey占位符）
        sed -i "s/DEEPSEEK_API_KEY=.*/DEEPSEEK_API_KEY=yourapikey/" "$ENV_FILE" 2>/dev/null || true
        sed -i "s/BAIDU_API_KEY=.*/BAIDU_API_KEY=yourapikey/" "$ENV_FILE" 2>/dev/null || true
        sed -i "s/BAIDU_SECRET_KEY=.*/BAIDU_SECRET_KEY=yourapikey/" "$ENV_FILE" 2>/dev/null || true
        sed -i "s/HEYGEN_API_KEY=.*/HEYGEN_API_KEY=yourapikey/" "$ENV_FILE" 2>/dev/null || true
        
        log_info "环境变量已配置为默认值"
        log_tip "请编辑 $ENV_FILE 文件，将'yourapikey'替换为您的实际API密钥"
    else
        # 创建默认环境文件
        cat > "$ENV_FILE" << EOF
# AI口播智能体 - 环境变量配置
# 请将以下yourapikey替换为您的实际API密钥

# ========== LLM API 密钥 ==========
DEEPSEEK_API_KEY=yourapikey

# ========== 语音合成 API 密钥 ==========
BAIDU_API_KEY=yourapikey
BAIDU_SECRET_KEY=yourapikey

# ========== 数字人 API 密钥 ==========
HEYGEN_API_KEY=yourapikey

# ========== 系统配置 ==========
LOG_LEVEL=INFO
REQUEST_TIMEOUT=30
MAX_WORKERS=2
EOF
        log_info "已创建默认环境配置文件"
    fi
    
    log_success "环境配置完成"
}

# 构建Docker镜像
build_docker_images() {
    log_step "5. 构建Docker镜像..."
    
    # 检查Dockerfile是否存在
    if [ ! -f "Dockerfile" ]; then
        log_error "Dockerfile不存在，无法构建镜像"
        exit 1
    fi
    
    log_info "开始构建AI口播智能体镜像..."
    
    # 构建镜像
    if docker build -t koubo-ai:latest .; then
        log_success "Docker镜像构建成功"
    else
        log_error "Docker镜像构建失败"
        log_tip "请检查网络连接和Docker环境"
        exit 1
    fi
}

# 启动服务
start_services() {
    log_step "6. 启动AI口播智能体服务..."
    
    # 检查docker-compose文件
    if [ ! -f "docker-compose.yml" ]; then
        log_error "docker-compose.yml不存在"
        exit 1
    fi
    
    log_info "正在启动服务..."
    
    # 停止可能存在的旧服务
    docker-compose down 2>/dev/null || true
    
    # 启动新服务
    if docker-compose up -d; then
        log_success "服务启动成功"
    else
        log_error "服务启动失败"
        log_tip "请查看日志: docker-compose logs"
        exit 1
    fi
    
    # 等待服务启动
    log_info "等待服务启动完成..."
    sleep 15
    
    # 检查服务状态
    if curl -s http://localhost:8000/health > /dev/null; then
        log_success "API服务运行正常"
    else
        log_warning "API服务启动较慢，请稍后访问"
    fi
}

# 创建快捷命令
create_shortcuts() {
    log_step "7. 创建系统快捷命令..."
    
    # 创建管理脚本链接
    if [ -f "deploy.sh" ]; then
        chmod +x deploy.sh
        ln -sf "$(pwd)/deploy.sh" /usr/local/bin/koubo-ai 2>/dev/null || true
        
        log_info "已创建管理命令: koubo-ai"
        log_tip "使用命令: koubo-ai [dev|prod|start|stop|restart|status|logs]"
    fi
    
    # 创建服务控制脚本
    cat > /usr/local/bin/koubo-start << EOF
#!/bin/bash
cd /opt/koubo-ai
docker-compose up -d
echo "AI口播智能体已启动"
EOF
    
    cat > /usr/local/bin/koubo-stop << EOF
#!/bin/bash
cd /opt/koubo-ai
docker-compose down
echo "AI口播智能体已停止"
EOF
    
    cat > /usr/local/bin/koubo-status << EOF
#!/bin/bash
cd /opt/koubo-ai
echo "=== 容器状态 ==="
docker-compose ps
echo ""
echo "=== 服务健康 ==="
curl -s http://localhost:8000/health 2>/dev/null || echo "服务未运行"
EOF
    
    cat > /usr/local/bin/koubo-logs << EOF
#!/bin/bash
cd /opt/koubo-ai
docker-compose logs -f
EOF
    
    # 设置权限
    chmod +x /usr/local/bin/koubo-{start,stop,status,logs} 2>/dev/null || true
    
    log_success "快捷命令创建完成"
}

# 显示安装结果
show_installation_result() {
    log_step "8. 安装完成验证..."
    
    echo ""
    echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║                    🎉 安装成功！                            ║${NC}"
    echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    
    # 显示访问信息
    echo -e "${CYAN}📱 访问地址:${NC}"
    echo "  API服务:     http://localhost:8000"
    echo "  API文档:     http://localhost:8000/docs"
    echo "  健康检查:    http://localhost:8000/health"
    echo ""
    
    # 显示管理命令
    echo -e "${CYAN}🛠️  管理命令:${NC}"
    echo "  启动服务:    koubo-start 或 docker-compose up -d"
    echo "  停止服务:    koubo-stop 或 docker-compose down"
    echo "  查看状态:    koubo-status"
    echo "  查看日志:    koubo-logs"
    echo "  完整管理:    koubo-ai [命令]"
    echo ""
    
    # 显示配置信息
    echo -e "${CYAN}⚙️  配置说明:${NC}"
    echo "  配置文件:    /opt/koubo-ai/.env"
    echo "  数据目录:    /opt/koubo-ai/outputs"
    echo "  日志目录:    /opt/koubo-ai/logs"
    echo ""
    
    # 显示重要提醒
    echo -e "${YELLOW}⚠️  重要提醒:${NC}"
    echo "  1. 请编辑 /opt/koubo-ai/.env 文件"
    echo "     将 'yourapikey' 替换为您的实际API密钥"
    echo "  2. 首次启动需要下载依赖，请耐心等待"
    echo "  3. 确保服务器开放8000端口"
    echo ""
    
    # 测试API连接
    echo -e "${CYAN}🧪 快速测试:${NC}"
    echo "  测试API健康: curl http://localhost:8000/health"
    echo "  测试登录: curl -X POST http://localhost:8000/api/v1/auth/login \\"
    echo "    -H 'Content-Type: application/json' \\"
    echo "    -d '{\"username\":\"admin\",\"password\":\"admin123\"}'"
    echo ""
}

# 创建卸载脚本
create_uninstall_script() {
    log_step "9. 创建卸载脚本..."
    
    cat > /opt/koubo-ai/uninstall.sh << 'EOF'
#!/bin/bash
# AI口播智能体 - 卸载脚本

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m'

echo "⚠️  警告: 这将删除AI口播智能体及其所有数据"
read -p "确定要卸载吗？(y/N): " confirm

if [[ "$confirm" != "y" && "$confirm" != "Y" ]]; then
    echo "卸载已取消"
    exit 0
fi

echo "停止服务..."
cd /opt/koubo-ai 2>/dev/null && docker-compose down 2>/dev/null || true

echo "删除容器和镜像..."
docker-compose down -v 2>/dev/null || true
docker rmi koubo-ai:latest 2>/dev/null || true

echo "删除项目文件..."
rm -rf /opt/koubo-ai

echo "删除快捷命令..."
rm -f /usr/local/bin/koubo-{start,stop,status,logs} 2>/dev/null || true
rm -f /usr/local/bin/koubo-ai 2>/dev/null || true

echo -e "${GREEN}✅ 卸载完成${NC}"
EOF
    
    chmod +x /opt/koubo-ai/uninstall.sh
    
    log_info "卸载脚本已创建: /opt/koubo-ai/uninstall.sh"
}

# 主安装流程
main_install() {
    show_title
    
    # 执行安装步骤
    check_system
    install_docker
    prepare_project
    setup_environment
    build_docker_images
    start_services
    create_shortcuts
    create_uninstall_script
    show_installation_result
    
    show_complete
}

# 快速安装模式（无交互）
quick_install() {
    echo "开始快速安装模式..."
    check_system
    install_docker
    prepare_project
    setup_environment
    build_docker_images
    start_services
    create_shortcuts
    echo "快速安装完成！"
}

# 仅安装Docker模式
install_docker_only() {
    echo "仅安装Docker环境..."
    check_system
    install_docker
    echo "Docker环境安装完成！"
}

# 显示使用说明
show_usage() {
    echo "使用方法: $0 [选项]"
    echo ""
    echo "选项:"
    echo "  无参数    交互式完整安装"
    echo "  quick    快速安装（无交互）"
    echo "  docker   仅安装Docker环境"
    echo "  help     显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  $0          # 完整安装"
    echo "  $0 quick    # 快速安装"
    echo "  sudo $0    # 使用root权限安装"
    echo ""
}

# 主函数
main() {
    case "$1" in
        "quick")
            quick_install
            ;;
        "docker")
            install_docker_only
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