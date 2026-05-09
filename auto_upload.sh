#!/bin/bash
# AI口播智能体 - 自动上传到GitHub脚本

set -e

echo "🚀 开始上传AI口播智能体项目到GitHub..."
echo "=================================================="

# 检查是否在项目目录
if [ ! -f "main_commercial.py" ]; then
    echo "❌ 错误：未找到项目文件，请确保在项目根目录运行"
    exit 1
fi

# 配置Git用户信息
git config --local user.email "peter@example.com"
git config --local user.name "Peter"

# 检查并更新远程仓库
REMOTE_URL="https://github.com/qscwzby7t6-svg/Peter.git"
echo "🔗 远程仓库地址: $REMOTE_URL"

# 检查当前远程配置
if git remote | grep -q origin; then
    echo "📝 更新远程仓库地址..."
    git remote set-url origin "$REMOTE_URL"
else
    echo "📝 添加远程仓库..."
    git remote add origin "$REMOTE_URL"
fi

# 检查当前分支
CURRENT_BRANCH=$(git branch --show-current)
if [ -z "$CURRENT_BRANCH" ]; then
    echo "🌿 初始化分支..."
    git checkout -b master
fi

# 添加新增文件
echo "📂 添加文件到暂存区..."
if [ -f "GITHUB_UPLOAD_GUIDE.md" ]; then
    git add GITHUB_UPLOAD_GUIDE.md
fi

# 如果有未提交的更改，先提交
if ! git diff --cached --quiet || ! git diff --quiet; then
    echo "💾 提交更新..."
    git add -A
    git commit -m "feat: 添加GitHub上传指南和完整项目文档
    
包含：
1. GITHUB_UPLOAD_GUIDE.md - 完整上传指南
2. README.md - 项目总说明
3. CHANGELOG_2.1.0.md - 版本更新日志
4. 完整项目文件结构
5. 所有安装脚本更新至v2.1.0"
fi

# 尝试推送
echo "⬆️  尝试推送到GitHub仓库..."
echo "   地址: $REMOTE_URL"
echo "   分支: $(git branch --show-current)"

# 尝试推送
if git push -u origin $(git branch --show-current) 2>&1; then
    echo "✅ 推送成功！"
    echo ""
    echo "🎉 项目已成功上传到GitHub！"
    echo "📦 仓库地址: https://github.com/qscwzby7t6-svg/Peter"
    echo ""
    echo "📊 文件统计:"
    git ls-tree -r $(git branch --show-current) --name-only | wc -l
    echo "个文件已上传"
    echo ""
    echo "🚀 测试安装脚本:"
    echo "Windows版: curl -L https://raw.githubusercontent.com/qscwzby7t6-svg/Peter/main/install-windows.ps1 | head -20"
    echo "平板版: curl -L https://raw.githubusercontent.com/qscwzby7t6-svg/Peter/main/install-tablet-simple.sh | head -20"
    exit 0
else
    echo "⚠️  推送失败！尝试其他方法..."
    
    # 显示可能的错误
    echo ""
    echo "可能的原因:"
    echo "1. 仓库不存在：需要先在GitHub创建仓库"
    echo "2. 认证失败：需要有效的GitHub认证"
    echo "3. 权限不足：用户 'qscwzby7t6-svg' 可能没有权限"
    echo ""
    echo "📋 解决方案:"
    echo "1. 访问 https://github.com/new 创建 'Peter' 仓库"
    echo "2. 使用GitHub Token: git remote set-url origin https://YOUR_TOKEN@github.com/qscwzby7t6-svg/Peter.git"
    echo "3. 使用SSH: git remote set-url origin git@github.com:qscwzby7t6-svg/Peter.git"
    echo ""
    echo "📦 已为您创建完整项目压缩包:"
    echo "   /workspace/koubo-ai-complete.tar.gz"
    echo ""
    echo "您也可以手动下载此文件并通过GitHub网页上传。"
    exit 1
fi