#!/bin/bash
# =============================================================================
# AI口播智能体 - 平板部署包创建工具
# 版本: 1.0.0
# 用途: 将workbuddy上的项目打包，方便传输到平板电脑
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

# 显示标题
show_title() {
    echo -e "${CYAN}"
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║          AI口播智能体 - 平板部署包创建工具                 ║"
    echo "║          从workbuddy打包项目，传输到平板电脑               ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo ""
}

# 检查当前目录
check_current_dir() {
    log_step "1. 检查项目目录..."
    
    if [ ! -f "main_commercial.py" ]; then
        log_error "当前目录不是AI口播智能体项目目录"
        log_info "请进入项目目录: cd /workspace/koubo-ai"
        exit 1
    fi
    
    if [ ! -f "install-termux.sh" ]; then
        log_error "找不到平板安装脚本: install-termux.sh"
        exit 1
    fi
    
    log_success "项目目录检查通过"
    log_info "当前目录: $(pwd)"
    echo ""
}

# 创建平板专用配置
create_tablet_config() {
    log_step "2. 创建平板专用配置..."
    
    # 创建平板优化版.env
    if [ ! -f ".env.tablet" ]; then
        cat > .env.tablet << 'EOF'
# AI口播智能体 - 平板专用配置
# 请将yourapikey替换为您的真实API密钥

# ========== 必需API密钥 ==========
# DeepSeek API密钥（必需）
DEEPSEEK_API_KEY=yourapikey

# 百度智能云语音合成
BAIDU_API_KEY=yourapikey
BAIDU_SECRET_KEY=yourapikey

# ========== 可选API密钥 ==========
# HeyGen数字人API（可选）
HEYGEN_API_KEY=yourapikey

# Fish Audio API（可选）
FISH_AUDIO_API_KEY=

# ========== 平板优化配置 ==========
# 性能优化：减少内存占用
MAX_WORKERS=1
LOG_LEVEL=INFO

# 超时设置：平板性能有限，增加超时
REQUEST_TIMEOUT=60
TASK_TIMEOUT=300

# 资源限制：避免平板过热
MAX_CONCURRENT_TASKS=1
VIDEO_QUALITY=medium

# 存储路径：使用平板专用路径
OUTPUT_DIR=/root/koubo-ai/outputs
LOG_DIR=/root/koubo-ai/logs

# 网络优化：使用HTTP/1.1
HTTP_VERSION=1.1
EOF
        log_success "已创建平板专用配置文件: .env.tablet"
    else
        log_info "平板专用配置文件已存在"
    fi
    
    # 创建平板专用requirements.txt
    if [ ! -f "requirements-tablet.txt" ]; then
        cat > requirements-tablet.txt << 'EOF'
# AI口播智能体 - 平板精简依赖
# 适合ARM架构的平板设备

# Web框架
fastapi==0.115.0
uvicorn==0.30.0
pydantic==2.9.0
starlette==0.36.3

# 异步支持
aiofiles==24.1.0
httpx==0.26.0

# 日志和配置
loguru==0.7.2
python-dotenv==1.0.1
pyyaml==6.0.2

# AI和API
openai==1.47.0
requests==2.32.0
tqdm==4.66.0

# 媒体处理（精简版）
pydub==0.25.1
moviepy==1.0.3
pillow==10.4.0

# 视频下载
yt-dlp==2023.11.16

# 模板引擎
jinja2==3.1.2

# 可选：语音合成（本地）
edge-tts==6.1.9
EOF
        log_success "已创建平板专用依赖文件: requirements-tablet.txt"
    else
        log_info "平板专用依赖文件已存在"
    fi
    
    echo ""
}

# 创建平板安装说明
create_tablet_guide() {
    log_step "3. 创建平板安装说明..."
    
    cat > README_TABLET.md << 'EOF'
# AI口播智能体 - 平板安装说明

## 📱 适用于
- Android 12+ / Android 16 平板
- MagicOS 10 平板（华为/荣耀）
- 其他Android平板（需要ARM64架构）

## 🚀 快速开始

### 第一步：准备文件
1. 将此文件夹复制到平板电脑
2. 可以通过以下方式传输：
   - 微信/QQ发送到平板
   - USB数据线复制
   - 云盘同步（百度网盘等）

### 第二步：在平板上安装Termux
**重要**: 必须从 **F-Droid** 安装（不要从Google Play）
下载地址: https://f-droid.org/packages/com.termux/

### 第三步：安装Termux后
```bash
# 打开Termux，执行以下命令：

# 授予存储权限
termux-setup-storage
选择"允许"

# 进入存储目录
cd ~/storage/downloads

# 查找项目文件夹
ls -la
```

### 第四步：复制项目文件
```bash
# 假设项目文件夹在Download目录中
cp -r koubo-ai ~/

# 进入项目目录
cd ~/koubo-ai
```

### 第五步：执行安装
```bash
# 添加执行权限
chmod +x install-termux.sh

# 开始安装（需要20-40分钟）
bash install-termux.sh
```

### 第六步：配置API密钥
```bash
# 编辑配置文件
nano .env

# 将 yourapikey 替换为你的真实API密钥
# 保存: Ctrl+O → 回车 → Ctrl+X
```

### 第七步：启动服务
```bash
# 启动AI口播智能体
./koubo.sh start

# 查看状态
./koubo.sh status
```

### 第八步：访问系统
在平板浏览器中打开：
```
http://localhost:8000
```

## ⚙️ 配置说明

### 1. API密钥配置
编辑 `~/.env` 文件，配置以下密钥：
- `DEEPSEEK_API_KEY`: DeepSeek API密钥（必需）
- `BAIDU_API_KEY`: 百度智能云API密钥
- `BAIDU_SECRET_KEY`: 百度智能云密钥
- `HEYGEN_API_KEY`: HeyGen数字人API密钥（可选）

### 2. 平板优化配置
默认已针对平板进行优化：
- 内存占用减少
- 任务超时延长
- 并发任务限制为1个

## 🔧 管理命令

安装后可以使用以下命令管理：

| 命令 | 功能 | 说明 |
|------|------|------|
| `./koubo.sh start` | 启动服务 | 启动API服务 |
| `./koubo.sh stop` | 停止服务 | 停止所有服务 |
| `./koubo.sh restart` | 重启服务 | 重新启动 |
| `./koubo.sh status` | 查看状态 | 检查运行状态 |
| `./koubo.sh logs` | 查看日志 | 实时查看日志 |
| `./koubo.sh cleanup` | 清理缓存 | 清理临时文件 |

## 🚨 故障排除

### 1. 安装过程卡住
```bash
# 更换国内镜像源
termux-change-repo
# 选择清华或中科大镜像
```

### 2. 存储权限问题
1. 平板设置 → 应用 → Termux → 权限
2. 打开"存储"权限
3. 重新执行 `termux-setup-storage`

### 3. Python依赖安装失败
```bash
# 手动安装核心依赖
cd ~/koubo-ai
bash install-python-deps.sh
```

### 4. 服务无法启动
```bash
# 查看详细日志
./koubo.sh logs

# 检查端口占用
netstat -tuln | grep 8000
```

## 📞 获取帮助

如果遇到问题，请提供以下信息：
1. 平板型号和Android版本
2. Termux版本（运行 `termux-info`）
3. 错误日志（运行 `./koubo.sh logs > error.log`）
4. 安装过程截图

## 📊 性能提示

1. **首次运行**可能需要下载模型文件，请连接Wi-Fi
2. **视频处理**任务较耗时，建议连接充电器
3. **批量任务**建议逐个执行，避免平板过热
4. **定期清理**临时文件：`./koubo.sh cleanup`

## 🎉 安装成功标志

当看到以下内容时，表示安装成功：
```
╔════════════════════════════════════════════════════════════╗
║                🎉 平板安装完成！                            ║
╚════════════════════════════════════════════════════════════╝

📱 访问地址: http://localhost:8000
📱 管理命令: ./koubo.sh [start|stop|status|logs]
```

---
**开始你的平板AI口播之旅吧！**
EOF
    
    log_success "已创建平板安装说明: README_TABLET.md"
    echo ""
}

# 创建便携式安装脚本
create_portable_installer() {
    log_step "4. 创建便携式安装脚本..."
    
    cat > setup-tablet.sh << 'EOF'
#!/bin/bash
# AI口播智能体 - 平板便携式安装脚本
# 可以直接在Termux中下载和执行

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}"
echo "╔════════════════════════════════════════════════════════════╗"
echo "║          AI口播智能体 - 平板便携式安装                      ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo -e "${NC}"
echo ""

# 检查Termux环境
if [ ! -d "/data/data/com.termux" ]; then
    echo -e "${RED}[错误] 此脚本必须在Termux中运行${NC}"
    echo "请先安装Termux: https://f-droid.org/packages/com.termux/"
    exit 1
fi

# 检查存储权限
if [ ! -d ~/storage ]; then
    echo -e "${YELLOW}[警告] 未授予存储权限${NC}"
    echo "请先运行: termux-setup-storage"
    echo "然后在设置中授予Termux存储权限"
    read -p "是否继续？(y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo "[步骤1] 准备安装目录..."
PROJECT_DIR="$HOME/koubo-ai"
mkdir -p "$PROJECT_DIR"
cd "$PROJECT_DIR"

echo "[步骤2] 下载必要文件..."
# 这里可以替换为实际的下载链接
echo "请将AI口播智能体项目文件复制到:"
echo "  $PROJECT_DIR"
echo ""
echo "需要包含以下文件："
echo "  • main_commercial.py"
echo "  • install-termux.sh"
echo "  • .env.tablet"
echo "  • requirements-tablet.txt"
echo ""

read -p "文件已复制完成？(按回车继续)" -n 1 -r
echo

echo "[步骤3] 检查文件..."
if [ ! -f "install-termux.sh" ]; then
    echo -e "${RED}[错误] 找不到安装脚本${NC}"
    echo "请确保已复制所有项目文件"
    exit 1
fi

echo "[步骤4] 开始安装..."
chmod +x install-termux.sh
bash install-termux.sh

echo -e "${GREEN}"
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                    安装完成！                              ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo -e "${NC}"
echo ""
echo "下一步："
echo "1. 配置API密钥: nano $PROJECT_DIR/.env"
echo "2. 启动服务: cd $PROJECT_DIR && ./koubo.sh start"
echo "3. 访问系统: http://localhost:8000"
echo ""
EOF
    
    chmod +x setup-tablet.sh
    log_success "已创建便携式安装脚本: setup-tablet.sh"
    echo ""
}

# 创建完整的部署包
create_deployment_package() {
    log_step "5. 创建完整部署包..."
    
    PACKAGE_NAME="koubo-ai-tablet-$(date +%Y%m%d_%H%M%S).tar.gz"
    
    # 创建临时目录
    TEMP_DIR="/tmp/koubo-ai-tablet-$$"
    mkdir -p "$TEMP_DIR"
    
    log_info "收集文件到临时目录..."
    
    # 复制核心文件
    cp -r ./* "$TEMP_DIR/" 2>/dev/null || true
    
    # 清理不需要的文件
    cd "$TEMP_DIR"
    rm -rf __pycache__ *.pyc .git .github node_modules frontend/dist 2>/dev/null || true
    
    # 创建包含清单
    cat > PACKAGE_CONTENTS.md << 'EOF'
# AI口播智能体 - 平板部署包内容清单

## 📁 目录结构
```
koubo-ai-tablet/
├── 📄 main_commercial.py          # 主程序
├── 📄 install-termux.sh           # 平板安装脚本
├── 📄 setup-tablet.sh             # 便携式安装器
├── 📄 README_TABLET.md            # 平板安装说明
├── 📄 .env.tablet                 # 平板专用配置模板
├── 📄 requirements-tablet.txt     # 平板精简依赖
├── 📄 .env.example                # 环境变量示例
├── 📄 Dockerfile                  # Docker配置（备用）
├── 📄 docker-compose.yml          # Docker编排（备用）
├── 📄 deploy.sh                   # 部署管理脚本
├── 📄 verify-all-installations.sh # 安装验证工具
├── 📄 TABLET_DEPLOYMENT_GUIDE.md  # 完整部署指南
├── 📄 INSTALLATION_CHECK_REPORT.md # 安装检查报告
├── 📄 TERMUX_INSTALL_FIX.md       # Termux问题修复
├── 📄 README_ONE_CLICK_DEPLOY.md  # 一键部署说明
├── 📄 WINDOWS_INSTALL_GUIDE.md    # Windows安装指南
├── 📄 TERMUX_DEPLOY_GUIDE.md      # Termux部署指南
├── 📄 API_USAGE_GUIDE.md          # API使用指南
├── 📄 PRODUCTION_DEPLOYMENT_GUIDE.md # 生产部署指南
├── 📄 FINAL_ZERO_BASE_INSTALL_CHECK.md # 零基础检查
├── 📄 BUSINESS_FLOW_TEST_REPORT.md # 业务流程测试
├── 📄 END_TO_END_TEST_REPORT.md   # 端到端测试
├── 📄 FINAL_SYSTEM_TEST_REPORT.md # 最终系统测试
├── 📄 FINAL_FIX_REPORT.md         # 修复报告
├── 📄 create_deployment_package.py # 部署包创建脚本
├── 📄 issue_fix.py                # 问题修复脚本
├── 📄 fix_imports.py              # 导入修复
├── 📄 fix_remaining_issues.py     # 剩余问题修复
├── 📂 assets/                     # 静态资源
├── 📂 config/                     # 配置文件
├── 📂 data/                       # 数据目录
├── 📂 logs/                       # 日志目录
└── 📂 frontend/                   # 前端文件（可选）
```

## 🎯 核心文件说明

### 必须的文件（平板安装必需）
1. **main_commercial.py** - AI口播智能体主程序
2. **install-termux.sh** - 平板一键安装脚本
3. **.env.tablet** - 平板优化配置模板
4. **requirements-tablet.txt** - 平板精简依赖列表

### 辅助文件（建议保留）
1. **README_TABLET.md** - 平板专用安装说明
2. **setup-tablet.sh** - 便携式安装器
3. **TABLET_DEPLOYMENT_GUIDE.md** - 完整部署指南

### 可选文件（可删除以减小体积）
1. **frontend/** - 前端文件（如果不需要Web界面）
2. **Dockerfile, docker-compose.yml** - Docker相关（平板不需要）
3. **各种测试报告文档** - 开发文档

## 📱 平板安装流程

1. **传输文件**: 将此文件夹复制到平板
2. **安装Termux**: 从F-Droid安装Termux
3. **执行安装**: 在Termux中运行 `bash install-termux.sh`
4. **配置密钥**: 编辑 `.env` 文件，填入API密钥
5. **启动服务**: 运行 `./koubo.sh start`
6. **访问系统**: 浏览器打开 `http://localhost:8000`

## ⚠️ 注意事项

1. **存储空间**: 需要至少4GB可用空间
2. **网络要求**: 首次安装需要Wi-Fi下载依赖
3. **API密钥**: 必须配置有效的API密钥
4. **性能限制**: 平板性能有限，建议单个任务执行

## 🔄 更新和维护

### 更新项目
```bash
# 如果有新版本，替换整个文件夹
rm -rf ~/koubo-ai
# 复制新版本文件
cp -r /path/to/new-version ~/koubo-ai
# 重新安装依赖
cd ~/koubo-ai
bash install-termux.sh --update
```

### 备份数据
```bash
# 备份重要数据
tar -czf backup-$(date +%Y%m%d).tar.gz \
    ~/koubo-ai/outputs \
    ~/koubo-ai/data \
    ~/koubo-ai/config \
    ~/koubo-ai/.env
```

## 📞 技术支持

如需帮助，请提供：
1. 平板型号和Android版本
2. Termux版本 (`termux-info`)
3. 错误日志 (`./koubo.sh logs > error.log`)
4. `.env` 配置文件（隐藏API密钥后）
EOF
    
    # 返回项目目录
    cd - > /dev/null
    
    # 创建压缩包
    log_info "创建压缩包: $PACKAGE_NAME"
    tar -czf "$PACKAGE_NAME" -C /tmp "koubo-ai-tablet-$$" 2>/dev/null || {
        log_error "创建压缩包失败"
        rm -rf "$TEMP_DIR"
        exit 1
    }
    
    # 清理临时目录
    rm -rf "$TEMP_DIR"
    
    # 显示包信息
    PACKAGE_SIZE=$(du -h "$PACKAGE_NAME" | cut -f1)
    log_success "部署包创建完成: $PACKAGE_NAME"
    log_info "文件大小: $PACKAGE_SIZE"
    log_info "包含文件数: $(tar -tzf "$PACKAGE_NAME" | wc -l)"
    echo ""
}

# 显示使用说明
show_usage() {
    echo "使用方法: $0 [选项]"
    echo ""
    echo "选项:"
    echo "  package   创建完整的部署包（默认）"
    echo "  config    仅创建平板配置文件"
    echo "  guide     仅创建安装指南"
    echo "  help      显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  $0          # 创建完整部署包"
    echo "  $0 config   # 仅创建配置文件"
    echo "  $0 guide    # 仅创建安装指南"
    echo ""
}

# 主函数
main() {
    show_title
    
    case "$1" in
        "config")
            check_current_dir
            create_tablet_config
            log_success "平板配置文件创建完成"
            ;;
        "guide")
            check_current_dir
            create_tablet_guide
            create_portable_installer
            log_success "平板安装指南创建完成"
            ;;
        "help"|"-h"|"--help")
            show_usage
            ;;
        ""|"package")
            check_current_dir
            create_tablet_config
            create_tablet_guide
            create_portable_installer
            create_deployment_package
            log_success "🎉 平板部署包创建完成！"
            echo ""
            echo -e "${GREEN}下一步操作：${NC}"
            echo "1. 传输部署包到平板: $(pwd)/koubo-ai-tablet-*.tar.gz"
            echo "2. 在平板上安装Termux（从F-Droid）"
            echo "3. 解压并按照 README_TABLET.md 说明安装"
            echo ""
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