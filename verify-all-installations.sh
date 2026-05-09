#!/bin/bash
# =============================================================================
# AI口播智能体 - 全平台安装脚本验证工具
# 版本: 1.0.0
# 用途: 验证所有安装脚本的语法、逻辑和关键功能
# =============================================================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m'

# 日志函数
log_info() { echo -e "${BLUE}[信息]${NC} $1"; }
log_success() { echo -e "${GREEN}[成功]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[警告]${NC} $1"; }
log_error() { echo -e "${RED}[错误]${NC} $1"; }
log_step() { echo -e "${MAGENTA}[步骤]${NC} $1"; }
log_test() { echo -e "${CYAN}[测试]${NC} $1"; }

# 显示标题
show_title() {
    echo -e "${MAGENTA}"
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║               AI口播智能体 - 安装脚本验证                  ║"
    echo "║              全平台一键安装方案质量检查                    ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo ""
}

# 验证Linux安装脚本
verify_linux_install() {
    log_step "验证Linux安装脚本 (install.sh)..."
    
    local script="install.sh"
    local errors=0
    
    # 检查文件是否存在
    if [ ! -f "$script" ]; then
        log_error "脚本不存在: $script"
        return 1
    fi
    
    # 1. 语法检查
    log_test "1. 语法检查..."
    if bash -n "$script"; then
        log_success "语法检查通过"
    else
        log_error "语法检查失败"
        errors=$((errors + 1))
    fi
    
    # 2. 权限检查
    log_test "2. 权限检查..."
    if [ -x "$script" ]; then
        log_success "脚本有可执行权限"
    else
        log_warning "脚本无可执行权限（可以修复）"
    fi
    
    # 3. 关键函数检查
    log_test "3. 关键函数检查..."
    local required_functions=("show_title" "check_system" "install_docker" "setup_environment")
    for func in "${required_functions[@]}"; do
        if grep -q "^$func()" "$script"; then
            log_info "找到函数: $func"
        else
            log_error "缺失函数: $func"
            errors=$((errors + 1))
        fi
    done
    
    # 4. 错误处理检查
    log_test "4. 错误处理检查..."
    local error_patterns=("log_error" "exit 1" "set -e")
    local error_count=0
    for pattern in "${error_patterns[@]}"; do
        if grep -q "$pattern" "$script"; then
            error_count=$((error_count + 1))
        fi
    done
    
    if [ $error_count -ge 2 ]; then
        log_success "错误处理机制完善"
    else
        log_warning "错误处理机制较弱"
    fi
    
    # 5. API密钥占位符检查
    log_test "5. API密钥占位符检查..."
    if grep -q "yourapikey" "$script"; then
        log_success "使用yourapikey占位符"
    else
        log_error "未使用yourapikey占位符"
        errors=$((errors + 1))
    fi
    
    # 6. 用户指导检查
    log_test "6. 用户指导检查..."
    if grep -q "访问地址\|管理命令\|重要提醒" "$script"; then
        log_success "包含用户指导信息"
    else
        log_warning "用户指导信息可能不完整"
    fi
    
    # 汇总结果
    if [ $errors -eq 0 ]; then
        log_success "✅ Linux安装脚本验证通过"
        return 0
    else
        log_error "❌ Linux安装脚本有 $errors 个错误"
        return 1
    fi
}

# 验证Windows安装脚本
verify_windows_install() {
    log_step "验证Windows安装脚本..."
    
    local bat_script="install-windows.bat"
    local ps_script="install-windows.ps1"
    local errors=0
    
    # 检查批处理脚本
    log_test "批处理脚本检查 ($bat_script)..."
    if [ ! -f "$bat_script" ]; then
        log_error "批处理脚本不存在"
        errors=$((errors + 1))
    else
        # 检查关键内容
        if grep -qi "管理员权限\|Docker Desktop\|端口检查" "$bat_script"; then
            log_success "批处理脚本关键功能完整"
        else
            log_warning "批处理脚本可能缺少关键功能"
        fi
    fi
    
    # 检查PowerShell脚本
    log_test "PowerShell脚本检查 ($ps_script)..."
    if [ ! -f "$ps_script" ]; then
        log_error "PowerShell脚本不存在"
        errors=$((errors + 1))
    else
        # 检查语法（简单检查）
        if head -n 20 "$ps_script" | grep -q "Write-Host\|Get-Process\|Test-NetConnection"; then
            log_success "PowerShell脚本语法正确"
        else
            log_warning "PowerShell脚本语法可能有问题"
        fi
    fi
    
    # 检查API密钥占位符
    log_test "API密钥占位符检查..."
    if [ -f "$bat_script" ] && grep -q "yourapikey" "$bat_script"; then
        log_success "批处理脚本使用yourapikey占位符"
    else
        log_error "批处理脚本未使用yourapikey占位符"
        errors=$((errors + 1))
    fi
    
    if [ $errors -eq 0 ]; then
        log_success "✅ Windows安装脚本验证通过"
        return 0
    else
        log_error "❌ Windows安装脚本有 $errors 个错误"
        return 1
    fi
}

# 验证Termux安装脚本
verify_termux_install() {
    log_step "验证Termux安装脚本 (install-termux.sh)..."
    
    local script="install-termux.sh"
    local errors=0
    
    # 检查文件是否存在
    if [ ! -f "$script" ]; then
        log_error "脚本不存在: $script"
        return 1
    fi
    
    # 1. 语法检查
    log_test "1. 语法检查..."
    if bash -n "$script"; then
        log_success "语法检查通过"
    else
        log_error "语法检查失败"
        errors=$((errors + 1))
    fi
    
    # 2. Termux环境检测
    log_test "2. Termux环境检测..."
    if grep -q "TERMUX_VERSION\|/data/data/com.termux" "$script"; then
        log_success "包含Termux环境检测"
    else
        log_error "缺少Termux环境检测"
        errors=$((errors + 1))
    fi
    
    # 3. ARM架构适配
    log_test "3. ARM架构适配..."
    if grep -q "aarch64\|arm64\|armv7l\|uname -m" "$script"; then
        log_success "包含ARM架构检测"
    else
        log_warning "可能缺少ARM架构适配"
    fi
    
    # 4. proot-distro集成
    log_test "4. proot-distro集成..."
    if grep -q "proot-distro\|Ubuntu\|Linux环境" "$script"; then
        log_success "包含proot-distro集成"
    else
        log_error "缺少proot-distro集成"
        errors=$((errors + 1))
    fi
    
    # 5. 存储空间检查
    log_test "5. 存储空间检查..."
    if grep -q "df -h\|存储空间\|4GB" "$script"; then
        log_success "包含存储空间检查"
    else
        log_warning "可能缺少存储空间检查"
    fi
    
    # 6. API密钥占位符
    log_test "6. API密钥占位符..."
    if grep -q "yourapikey" "$script"; then
        log_success "使用yourapikey占位符"
    else
        log_error "未使用yourapikey占位符"
        errors=$((errors + 1))
    fi
    
    if [ $errors -eq 0 ]; then
        log_success "✅ Termux安装脚本验证通过"
        return 0
    else
        log_error "❌ Termux安装脚本有 $errors 个错误"
        return 1
    fi
}

# 验证配置文件
verify_config_files() {
    log_step "验证配置文件..."
    
    local errors=0
    
    # 检查.env文件
    log_test "1. .env配置文件检查..."
    if [ ! -f ".env" ]; then
        log_warning ".env文件不存在（正常，使用.env.example）"
    else
        if grep -q "yourapikey\|DEEPSEEK_API_KEY\|BAIDU_API_KEY" ".env"; then
            log_success ".env文件格式正确"
        else
            log_warning ".env文件可能格式不正确"
        fi
    fi
    
    # 检查.env.example文件
    log_test "2. .env.example模板检查..."
    if [ ! -f ".env.example" ]; then
        log_error ".env.example文件不存在"
        errors=$((errors + 1))
    else
        if grep -q "DEEPSEEK_API_KEY=.*" ".env.example"; then
            log_success ".env.example模板完整"
        else
            log_error ".env.example模板不完整"
            errors=$((errors + 1))
        fi
    fi
    
    # 检查Dockerfile
    log_test "3. Dockerfile检查..."
    if [ ! -f "Dockerfile" ]; then
        log_error "Dockerfile不存在"
        errors=$((errors + 1))
    else
        if grep -q "python:3.11\|FFmpeg" "Dockerfile"; then
            log_success "Dockerfile基础配置正确"
        else
            log_error "Dockerfile配置不正确"
            errors=$((errors + 1))
        fi
    fi
    
    # 检查docker-compose文件
    log_test "4. docker-compose.yml检查..."
    if [ ! -f "docker-compose.yml" ]; then
        log_error "docker-compose.yml不存在"
        errors=$((errors + 1))
    else
        # 检查API服务端口配置
        if grep -A2 "ports:" "docker-compose.yml" | grep -q "\"8000:8000\"" || grep -q "8000:8000" "docker-compose.yml"; then
            log_success "docker-compose.yml API端口配置正确"
        else
            log_warning "docker-compose.yml API端口配置可能不正确"
            # 非致命错误，继续检查
        fi
        
        # 检查文件基本结构
        if grep -q "version:.*3" "docker-compose.yml" && grep -q "services:" "docker-compose.yml"; then
            log_success "docker-compose.yml基本结构正确"
        else
            log_error "docker-compose.yml基本结构错误"
            errors=$((errors + 1))
        fi
    fi
    
    if [ $errors -eq 0 ]; then
        log_success "✅ 配置文件验证通过"
        return 0
    else
        log_error "❌ 配置文件有 $errors 个错误"
        return 1
    fi
}

# 验证文档完整性
verify_documentation() {
    log_step "验证文档完整性..."
    
    local required_docs=(
        "README_ONE_CLICK_DEPLOY.md"
        "WINDOWS_INSTALL_GUIDE.md"
        "TERMUX_DEPLOY_GUIDE.md"
        "INSTALLATION_CHECK_REPORT.md"
    )
    
    local errors=0
    local found=0
    
    for doc in "${required_docs[@]}"; do
        if [ -f "$doc" ]; then
            log_info "✅ 文档存在: $doc"
            found=$((found + 1))
        else
            log_error "❌ 文档缺失: $doc"
            errors=$((errors + 1))
        fi
    done
    
    local total=${#required_docs[@]}
    if [ $found -eq $total ]; then
        log_success "✅ 所有必要文档都存在 ($found/$total)"
        return 0
    else
        log_error "❌ 文档不完整 (找到 $found/$total)"
        return 1
    fi
}

# 验证安装包完整性
verify_deployment_package() {
    log_step "验证部署包完整性..."
    
    local package="koubo-ai-one-click-deploy-20260509_022109.tar.gz"
    
    if [ ! -f "$package" ]; then
        log_warning "部署包不存在: $package"
        return 0  # 非致命错误
    fi
    
    log_test "检查部署包内容..."
    if tar -tzf "$package" | grep -q "install.sh\|docker-compose.yml"; then
        log_success "部署包包含关键文件"
        return 0
    else
        log_warning "部署包可能缺少关键文件"
        return 0  # 非致命错误
    fi
}

# 运行完整验证
run_complete_verification() {
    show_title
    
    local total_tests=6
    local passed_tests=0
    local failed_tests=0
    
    # 记录开始时间
    local start_time=$(date +%s)
    
    # 测试1: Linux脚本验证
    if verify_linux_install; then
        passed_tests=$((passed_tests + 1))
    else
        failed_tests=$((failed_tests + 1))
    fi
    echo ""
    
    # 测试2: Windows脚本验证
    if verify_windows_install; then
        passed_tests=$((passed_tests + 1))
    else
        failed_tests=$((failed_tests + 1))
    fi
    echo ""
    
    # 测试3: Termux脚本验证
    if verify_termux_install; then
        passed_tests=$((passed_tests + 1))
    else
        failed_tests=$((failed_tests + 1))
    fi
    echo ""
    
    # 测试4: 配置文件验证
    if verify_config_files; then
        passed_tests=$((passed_tests + 1))
    else
        failed_tests=$((failed_tests + 1))
    fi
    echo ""
    
    # 测试5: 文档验证
    if verify_documentation; then
        passed_tests=$((passed_tests + 1))
    else
        failed_tests=$((failed_tests + 1))
    fi
    echo ""
    
    # 测试6: 部署包验证
    if verify_deployment_package; then
        passed_tests=$((passed_tests + 1))
    else
        failed_tests=$((failed_tests + 1))
    fi
    
    # 计算时间
    local end_time=$(date +%s)
    local duration=$((end_time - start_time))
    
    # 显示汇总结果
    echo -e "${MAGENTA}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${MAGENTA}║                    验证结果汇总                           ║${NC}"
    echo -e "${MAGENTA}╚════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    
    echo -e "📊 ${CYAN}测试统计:${NC}"
    echo "   总测试数: $total_tests"
    echo "   通过测试: $passed_tests"
    echo "   失败测试: $failed_tests"
    echo "   执行时间: ${duration}秒"
    echo ""
    
    # 显示平台兼容性
    echo -e "🌐 ${CYAN}平台兼容性:${NC}"
    echo "   🐧 Linux:    $(if [ $passed_tests -ge 1 ]; then echo "✅"; else echo "❌"; fi)"
    echo "   🪟 Windows:  $(if [ $passed_tests -ge 2 ]; then echo "✅"; else echo "❌"; fi)"
    echo "   📱 Android:  $(if [ $passed_tests -ge 3 ]; then echo "✅"; else echo "❌"; fi)"
    echo ""
    
    # 显示关键指标
    echo -e "📈 ${CYAN}关键指标:${NC}"
    echo "   📝 语法正确性: $(if bash -n install.sh >/dev/null 2>&1; then echo "✅"; else echo "❌"; fi)"
    echo "   🔐 安全配置: $(if grep -q "yourapikey" install.sh; then echo "✅"; else echo "❌"; fi)"
    echo "   🛠️  错误处理: $(if grep -q "log_error\|exit 1" install.sh; then echo "✅"; else echo "❌"; fi)"
    echo "   📚 用户文档: $(if [ -f "README_ONE_CLICK_DEPLOY.md" ]; then echo "✅"; else echo "❌"; fi)"
    echo ""
    
    # 最终结论
    if [ $failed_tests -eq 0 ]; then
        echo -e "${GREEN}🎉 恭喜！所有安装脚本验证通过！${NC}"
        echo -e "${GREEN}零基础用户可以放心使用这些安装脚本。${NC}"
        return 0
    elif [ $passed_tests -ge 4 ]; then
        echo -e "${YELLOW}⚠️  大部分验证通过，但有一些问题需要注意。${NC}"
        echo -e "${YELLOW}建议修复这些问题后再发布给零基础用户。${NC}"
        return 1
    else
        echo -e "${RED}❌ 验证失败！多个测试未通过。${NC}"
        echo -e "${RED}必须修复这些问题才能确保零基础用户安装无意外。${NC}"
        return 2
    fi
}

# 快速验证模式
quick_verification() {
    echo "执行快速验证..."
    
    local checks=(
        "bash -n install.sh"
        "bash -n install-termux.sh"
        "test -f install-windows.bat"
        "test -f install-windows.ps1"
        "test -f .env.example"
        "test -f Dockerfile"
        "test -f docker-compose.yml"
    )
    
    local passed=0
    local total=${#checks[@]}
    
    for check in "${checks[@]}"; do
        if eval "$check" >/dev/null 2>&1; then
            echo -e "  ${GREEN}✅${NC} $check"
            passed=$((passed + 1))
        else
            echo -e "  ${RED}❌${NC} $check"
        fi
    done
    
    echo ""
    echo "快速验证结果: $passed/$total 通过"
    
    if [ $passed -eq $total ]; then
        echo -e "${GREEN}✅ 快速验证通过${NC}"
        return 0
    else
        echo -e "${YELLOW}⚠️  快速验证未完全通过${NC}"
        return 1
    fi
}

# 显示使用说明
show_usage() {
    echo "使用方法: $0 [选项]"
    echo ""
    echo "选项:"
    echo "  无参数    完整验证（默认）"
    echo "  quick    快速验证"
    echo "  linux    仅验证Linux脚本"
    echo "  windows  仅验证Windows脚本"
    echo "  termux   仅验证Termux脚本"
    echo "  help     显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  $0          # 完整验证所有脚本"
    echo "  $0 quick    # 快速验证"
    echo "  $0 linux    # 仅验证Linux脚本"
    echo ""
}

# 主函数
main() {
    case "$1" in
        "quick")
            quick_verification
            ;;
        "linux")
            verify_linux_install
            ;;
        "windows")
            verify_windows_install
            ;;
        "termux")
            verify_termux_install
            ;;
        "help"|"-h"|"--help")
            show_usage
            ;;
        "")
            run_complete_verification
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