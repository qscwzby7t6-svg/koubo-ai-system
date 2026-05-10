#!/bin/bash

# 智能体商业系统 - GitHub部署脚本
# 使用提供的GitHub token上传到远程仓库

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

# 显示横幅
show_banner() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════╗"
    echo "║            智能体商业系统 GitHub部署工具               ║"
    echo "║                    版本: v5.0.0                          ║"
    echo "╚══════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

# 检查必要命令
check_commands() {
    local commands=("git" "curl")
    
    for cmd in "${commands[@]}"; do
        if ! command -v $cmd &> /dev/null; then
            log_error "命令 $cmd 未找到，请先安装"
            return 1
        fi
    done
    return 0
}

# 配置Git用户信息
setup_git_config() {
    log_info "配置Git用户信息..."
    
    git config --global user.email "koubo-ai@example.com"
    git config --global user.name "Koubo AI System"
    
    log_success "Git配置完成"
}

# 添加GitHub token到仓库
setup_github_token() {
    local token="$1"
    local repo_url="$2"
    
    log_info "配置GitHub token..."
    
    # 使用token替换URL中的密码部分
    if [[ "$repo_url" == https://github.com/* ]] || [[ "$repo_url" == https://api.github.com/* ]]; then
        # 提取用户名和仓库名
        local repo_path="${repo_url#https://github.com/}"
        repo_path="${repo_path#https://api.github.com/repos/}"
        
        # 确保repo_path正确
        if [[ -z "$repo_path" ]]; then
            log_error "无法从URL提取仓库路径: $repo_url"
            return 1
        fi
        
        local auth_url="https://${token}@github.com/${repo_path}"
        
        # 添加远程仓库
        git remote remove origin 2>/dev/null || true
        git remote add origin "$auth_url"
        
        log_success "GitHub token配置完成: $auth_url"
        return 0
    else
        log_error "无效的GitHub仓库URL: $repo_url"
        return 1
    fi
}

# 检查Git状态
check_git_status() {
    log_info "检查Git状态..."
    
    # 检查是否在Git仓库中
    if ! git rev-parse --is-inside-work-tree &> /dev/null; then
        log_error "当前目录不是Git仓库"
        return 1
    fi
    
    # 检查是否有未提交的更改
    if [[ -n "$(git status --porcelain)" ]]; then
        log_warning "有未提交的更改"
        git status --short
        return 2
    fi
    
    log_success "Git状态正常"
    return 0
}

# 创建新的提交
create_commit() {
    local commit_message="$1"
    
    log_info "创建新的提交..."
    
    # 添加所有文件
    git add .
    
    # 创建提交
    git commit -m "$commit_message"
    
    if [ $? -eq 0 ]; then
        log_success "提交创建成功: $commit_message"
        return 0
    else
        log_error "提交创建失败"
        return 1
    fi
}

# 推送到远程仓库
push_to_remote() {
    local branch="${1:-main}"
    
    log_info "推送到远程仓库 (分支: $branch)..."
    
    # 推送代码
    git push -u origin "$branch"
    
    if [ $? -eq 0 ]; then
        log_success "推送成功到 origin/$branch"
        return 0
    else
        log_error "推送失败"
        return 1
    fi
}

# 创建标签
create_tag() {
    local version="$1"
    
    log_info "创建版本标签: $version..."
    
    git tag -a "v$version" -m "智能体商业系统版本 $version"
    
    if [ $? -eq 0 ]; then
        log_success "标签创建成功: v$version"
        return 0
    else
        log_error "标签创建失败"
        return 1
    fi
}

# 推送标签
push_tags() {
    log_info "推送标签到远程仓库..."
    
    git push --tags
    
    if [ $? -eq 0 ]; then
        log_success "标签推送成功"
        return 0
    else
        log_error "标签推送失败"
        return 1
    fi
}

# 验证GitHub token
validate_github_token() {
    local token="$1"
    
    log_info "验证GitHub token..."
    
    # 使用API验证token
    local response=$(curl -s -H "Authorization: token $token" \
        https://api.github.com/user)
    
    if echo "$response" | grep -q '"login"'; then
        local username=$(echo "$response" | grep '"login"' | head -1 | cut -d'"' -f4)
        log_success "GitHub token验证成功，用户: $username"
        return 0
    else
        log_error "GitHub token验证失败"
        return 1
    fi
}

# 创建仓库（如果需要）
create_github_repo() {
    local token="$1"
    local repo_name="$2"
    local description="$3"
    local is_private="$4"
    
    log_info "创建GitHub仓库: $repo_name..."
    
    local private="false"
    if [[ "$is_private" == "true" ]]; then
        private="true"
    fi
    
    local data=$(cat <<EOF
{
    "name": "$repo_name",
    "description": "$description",
    "private": $private,
    "auto_init": true,
    "gitignore_template": "Python",
    "license_template": "mit"
}
EOF
)
    
    local response=$(curl -s -X POST \
        -H "Authorization: token $token" \
        -H "Accept: application/vnd.github.v3+json" \
        https://api.github.com/user/repos \
        -d "$data")
    
    if echo "$response" | grep -q '"html_url"'; then
        local repo_url=$(echo "$response" | grep '"html_url"' | head -1 | cut -d'"' -f4)
        log_success "仓库创建成功: $repo_url"
        echo "$repo_url"
        return 0
    else
        log_error "仓库创建失败"
        echo ""
        return 1
    fi
}

# 显示部署总结
show_deployment_summary() {
    local repo_url="$1"
    local version="$2"
    
    echo ""
    echo -e "${GREEN}╔══════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║                   部署完成！                            ║${NC}"
    echo -e "${GREEN}╚══════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "${BLUE}📦 部署信息${NC}"
    echo -e "   系统版本: v$version"
    echo -e "   仓库地址: $repo_url"
    echo -e "   部署时间: $(date)"
    echo ""
    echo -e "${BLUE}📁 部署内容${NC}"
    echo -e "   ✅ 核心系统文件"
    echo -e "   ✅ HyperFrames集成模块"
    echo -e "   ✅ 操作手册和文档"
    echo -e "   ✅ 一键安装脚本"
    echo -e "   ✅ 配置文件"
    echo ""
    echo -e "${BLUE}🚀 访问方式${NC}"
    echo -e "   克隆仓库:"
    echo -e "     git clone $repo_url"
    echo -e "   一键安装:"
    echo -e "     chmod +x setup.sh && ./setup.sh --full"
    echo ""
    echo -e "${BLUE}📚 文档${NC}"
    echo -e "   操作手册: OPERATION_MANUAL.md"
    echo -e "   快速安装: QUICK_INSTALL.md"
    echo -e "   HyperFrames: README_HYPERFRAMES.md"
    echo ""
    echo -e "${GREEN}🎉 智能体商业系统已成功部署到GitHub！${NC}"
}

# 主部署函数
deploy_to_github() {
    local token="$1"
    local repo_url="$2"
    local version="5.0.0"
    local branch="main"
    
    log_info "开始部署智能体商业系统 v$version"
    
    # 检查命令
    if ! check_commands; then
        exit 1
    fi
    
    # 验证GitHub token
    if ! validate_github_token "$token"; then
        exit 1
    fi
    
    # 配置Git
    setup_git_config
    
    # 设置GitHub token
    if ! setup_github_token "$token" "$repo_url"; then
        exit 1
    fi
    
    # 检查Git状态
    check_git_status
    
    # 创建提交
    local commit_message="智能体商业系统 v$version - HyperFrames集成增强版\n\n主要更新：\n- 集成HyperFrames三种视频处理范式\n- 新增13个AI Agent技能\n- 完善的操作手册和文档\n- 一键安装脚本\n- 抖音链接处理工作流"
    
    if ! create_commit "$commit_message"; then
        log_warning "尝试强制提交..."
        git add .
        git commit -m "$commit_message" --allow-empty
    fi
    
    # 推送代码
    if ! push_to_remote "$branch"; then
        log_error "推送失败，请检查网络和权限"
        exit 1
    fi
    
    # 创建并推送标签
    create_tag "$version"
    push_tags
    
    # 显示总结
    show_deployment_summary "$repo_url" "$version"
}

# 自动创建并部署
auto_create_and_deploy() {
    local token="$1"
    local repo_name="${2:-koubo-ai-system}"
    local description="${3:-智能体商业系统 - AI视频创作平台}"
    local is_private="${4:-false}"
    local version="5.0.0"
    
    log_info "自动创建并部署仓库: $repo_name"
    
    # 检查命令
    if ! check_commands; then
        exit 1
    fi
    
    # 验证GitHub token
    if ! validate_github_token "$token"; then
        exit 1
    fi
    
    # 创建仓库
    local repo_url=$(create_github_repo "$token" "$repo_name" "$description" "$is_private")
    if [[ -z "$repo_url" ]]; then
        exit 1
    fi
    
    # 初始化Git仓库（如果尚未初始化）
    if ! git rev-parse --is-inside-work-tree &> /dev/null; then
        log_info "初始化Git仓库..."
        git init
        git add .
        git commit -m "Initial commit: 智能体商业系统 v$version"
    fi
    
    # 配置Git
    setup_git_config
    
    # 设置GitHub token
    if ! setup_github_token "$token" "$repo_url"; then
        exit 1
    fi
    
    # 推送代码
    if ! push_to_remote "main"; then
        # 如果是第一次推送，可能需要设置上游分支
        git push --set-upstream origin main
    fi
    
    # 创建并推送标签
    create_tag "$version"
    push_tags
    
    # 显示总结
    show_deployment_summary "$repo_url" "$version"
}

# 显示帮助
show_help() {
    echo "用法: $0 [选项]"
    echo ""
    echo "选项:"
    echo "  --token TOKEN         GitHub个人访问令牌 (必需)"
    echo "  --repo URL           GitHub仓库URL (示例: https://github.com/username/repo)"
    echo "  --create NAME        自动创建新仓库并部署"
    echo "  --description TEXT   仓库描述 (默认: 智能体商业系统 - AI视频创作平台)"
    echo "  --private            创建私有仓库 (默认: 公开)"
    echo "  --help              显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  $0 --token ghp_xxx --repo https://github.com/username/koubo-ai"
    echo "  $0 --token ghp_xxx --create koubo-ai-system --private"
    echo ""
    echo "环境变量:"
    echo "  也可以设置环境变量:"
    echo "  export GITHUB_TOKEN=ghp_xxx"
    echo "  export GITHUB_REPO=https://github.com/username/repo"
}

# 主函数
main() {
    show_banner
    
    local token=""
    local repo_url=""
    local create_repo=""
    local repo_description="智能体商业系统 - AI视频创作平台"
    local is_private="false"
    
    # 解析参数
    while [[ $# -gt 0 ]]; do
        case $1 in
            --token)
                token="$2"
                shift 2
                ;;
            --repo)
                repo_url="$2"
                shift 2
                ;;
            --create)
                create_repo="$2"
                shift 2
                ;;
            --description)
                repo_description="$2"
                shift 2
                ;;
            --private)
                is_private="true"
                shift
                ;;
            --help)
                show_help
                exit 0
                ;;
            *)
                log_error "未知参数: $1"
                show_help
                exit 1
                ;;
        esac
    done
    
    # 检查环境变量
    if [[ -z "$token" ]] && [[ -n "$GITHUB_TOKEN" ]]; then
        token="$GITHUB_TOKEN"
    fi
    
    if [[ -z "$repo_url" ]] && [[ -n "$GITHUB_REPO" ]]; then
        repo_url="$GITHUB_REPO"
    fi
    
    # 验证参数
    if [[ -z "$token" ]]; then
        log_error "必须提供GitHub token"
        show_help
        exit 1
    fi
    
    # 执行部署
    if [[ -n "$create_repo" ]]; then
        # 自动创建并部署
        auto_create_and_deploy "$token" "$create_repo" "$repo_description" "$is_private"
    elif [[ -n "$repo_url" ]]; then
        # 部署到现有仓库
        deploy_to_github "$token" "$repo_url"
    else
        log_error "必须指定 --repo 或 --create 参数"
        show_help
        exit 1
    fi
}

# 运行主函数
main "$@"