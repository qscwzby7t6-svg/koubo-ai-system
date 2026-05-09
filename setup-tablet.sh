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
