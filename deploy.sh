#!/bin/bash
# AI口播智能体 - 生产环境部署脚本

set -e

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

# 检查环境变量
check_env() {
    log_info "检查环境变量..."
    
    required_vars=("DEEPSEEK_API_KEY" "BAIDU_API_KEY" "BAIDU_SECRET_KEY")
    missing_vars=()
    
    for var in "${required_vars[@]}"; do
        if [ -z "${!var}" ]; then
            missing_vars+=("$var")
        fi
    done
    
    if [ ${#missing_vars[@]} -gt 0 ]; then
        log_error "缺少必要的环境变量:"
        for var in "${missing_vars[@]}"; do
            echo "  - $var"
        done
        echo ""
        echo "请设置环境变量:"
        echo "  export DEEPSEEK_API_KEY=your_key"
        echo "  export BAIDU_API_KEY=your_key"
        echo "  export BAIDU_SECRET_KEY=your_secret"
        exit 1
    fi
    
    log_success "环境变量检查通过"
}

# 检查Docker
check_docker() {
    log_info "检查Docker环境..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker未安装"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose未安装"
        exit 1
    fi
    
    log_success "Docker环境检查通过"
}

# 构建镜像
build_images() {
    log_info "构建Docker镜像..."
    
    docker build -t koubo-ai-api:latest .
    
    if [ $? -eq 0 ]; then
        log_success "镜像构建成功"
    else
        log_error "镜像构建失败"
        exit 1
    fi
}

# 启动服务
start_services() {
    log_info "启动服务..."
    
    docker-compose -f docker-compose.yml up -d
    
    if [ $? -eq 0 ]; then
        log_success "服务启动成功"
    else
        log_error "服务启动失败"
        exit 1
    fi
}

# 检查服务状态
check_status() {
    log_info "检查服务状态..."
    
    sleep 10
    
    # 检查API服务
    if curl -s http://localhost:8000/health > /dev/null; then
        log_success "API服务运行正常"
    else
        log_error "API服务未响应"
        docker-compose logs api
        exit 1
    fi
    
    # 检查前端服务（如果启用）
    if curl -s http://localhost:3000 > /dev/null; then
        log_success "前端服务运行正常"
    else
        log_warning "前端服务未响应（可能未启用）"
    fi
}

# 显示部署信息
show_info() {
    echo ""
    log_success "部署完成！"
    echo ""
    echo "访问地址:"
    echo "  - API服务: http://localhost:8000"
    echo "  - API文档: http://localhost:8000/docs"
    echo "  - 前端界面: http://localhost:3000"
    echo "  - 健康检查: http://localhost:8000/health"
    echo ""
    echo "管理命令:"
    echo "  - 查看日志: docker-compose logs -f"
    echo "  - 停止服务: docker-compose down"
    echo "  - 重启服务: docker-compose restart"
    echo "  - 查看状态: docker-compose ps"
    echo ""
    echo "数据目录:"
    echo "  - 输出文件: ./outputs"
    echo "  - 日志文件: ./logs"
    echo "  - 素材库: ./assets"
    echo ""
}

# 生产环境部署
deploy_prod() {
    log_info "开始生产环境部署..."
    
    check_env
    check_docker
    build_images
    
    log_info "使用生产环境配置..."
    docker-compose -f docker-compose.prod.yml up -d
    
    if [ $? -eq 0 ]; then
        log_success "生产环境部署成功"
    else
        log_error "生产环境部署失败"
        exit 1
    fi
    
    # 生产环境信息
    echo ""
    log_success "生产环境部署完成！"
    echo ""
    echo "生产环境访问:"
    echo "  - API服务: http://your-domain:8000"
    echo "  - Web界面: http://your-domain"
    echo ""
    echo "建议配置:"
    echo "  1. 配置Nginx SSL证书"
    echo "  2. 设置域名解析"
    echo "  3. 配置防火墙规则"
    echo "  4. 设置定期备份"
    echo ""
}

# 备份数据
backup_data() {
    log_info "备份数据..."
    
    BACKUP_DIR="./backups/$(date +%Y%m%d_%H%M%S)"
    mkdir -p "$BACKUP_DIR"
    
    # 备份输出文件
    if [ -d "./outputs" ]; then
        tar -czf "$BACKUP_DIR/outputs.tar.gz" ./outputs
        log_success "输出文件备份完成"
    fi
    
    # 备份配置
    if [ -d "./config" ]; then
        tar -czf "$BACKUP_DIR/config.tar.gz" ./config
        log_success "配置文件备份完成"
    fi
    
    # 备份数据库（如果启用）
    # if docker ps | grep -q "koubo-ai-db"; then
    #     docker exec koubo-ai-db pg_dump -U kouboai kouboai > "$BACKUP_DIR/database.sql"
    #     log_success "数据库备份完成"
    # fi
    
    log_success "数据备份完成: $BACKUP_DIR"
}

# 恢复数据
restore_data() {
    log_info "恢复数据..."
    
    BACKUP_DIR="./backups"
    
    if [ ! -d "$BACKUP_DIR" ]; then
        log_error "备份目录不存在"
        exit 1
    fi
    
    LATEST_BACKUP=$(ls -td "$BACKUP_DIR"/* | head -1)
    
    if [ -z "$LATEST_BACKUP" ]; then
        log_error "未找到备份文件"
        exit 1
    fi
    
    log_info "使用备份: $LATEST_BACKUP"
    
    # 恢复输出文件
    if [ -f "$LATEST_BACKUP/outputs.tar.gz" ]; then
        tar -xzf "$LATEST_BACKUP/outputs.tar.gz" -C ./
        log_success "输出文件恢复完成"
    fi
    
    # 恢复配置
    if [ -f "$LATEST_BACKUP/config.tar.gz" ]; then
        tar -xzf "$LATEST_BACKUP/config.tar.gz" -C ./
        log_success "配置文件恢复完成"
    fi
    
    log_success "数据恢复完成"
}

# 主菜单
main() {
    echo ""
    echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║    AI口播智能体 - 部署管理脚本         ║${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"
    echo ""
    
    case "$1" in
        "dev")
            log_info "开发环境部署"
            check_docker
            start_services
            check_status
            show_info
            ;;
        "prod")
            log_info "生产环境部署"
            deploy_prod
            ;;
        "build")
            log_info "仅构建镜像"
            check_docker
            build_images
            ;;
        "start")
            log_info "启动服务"
            check_docker
            start_services
            check_status
            show_info
            ;;
        "stop")
            log_info "停止服务"
            docker-compose down
            log_success "服务已停止"
            ;;
        "restart")
            log_info "重启服务"
            docker-compose restart
            log_success "服务已重启"
            ;;
        "status")
            log_info "服务状态"
            docker-compose ps
            curl -s http://localhost:8000/health | python3 -m json.tool 2>/dev/null || curl -s http://localhost:8000/health
            ;;
        "logs")
            log_info "查看日志"
            docker-compose logs -f
            ;;
        "backup")
            backup_data
            ;;
        "restore")
            restore_data
            ;;
        "update")
            log_info "更新服务"
            check_docker
            docker-compose pull
            docker-compose up -d --force-recreate
            log_success "服务已更新"
            ;;
        *)
            echo "使用方法: $0 {dev|prod|build|start|stop|restart|status|logs|backup|restore|update}"
            echo ""
            echo "命令说明:"
            echo "  dev      - 开发环境部署"
            echo "  prod     - 生产环境部署"
            echo "  build    - 仅构建镜像"
            echo "  start    - 启动服务"
            echo "  stop     - 停止服务"
            echo "  restart  - 重启服务"
            echo "  status   - 查看状态"
            echo "  logs     - 查看日志"
            echo "  backup   - 备份数据"
            echo "  restore  - 恢复数据"
            echo "  update   - 更新服务"
            exit 1
            ;;
    esac
}

# 执行主函数
main "$@"