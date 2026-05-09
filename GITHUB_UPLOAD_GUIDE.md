# AI口播智能体 - GitHub仓库上传详细指南

## 🎯 指南概述

本指南将帮助你**一步一步**将AI口播智能体商业系统上传到你的GitHub仓库 `qscwzby7t6-svg/Peter`。

**预计完成时间**：10-15分钟

---

## 📋 准备工作

### 1. 检查项目文件
确保你有以下文件（我已为你准备好）：

| 文件 | 说明 | 位置 |
|------|------|------|
| `koubo-ai-complete.tar.gz` | 完整项目压缩包 | `/workspace/koubo-ai-complete.tar.gz` |
| `koubo-ai/` 目录 | 项目源代码 | `/workspace/koubo-ai/` |

### 2. 你需要准备的
- ✅ **GitHub账户**：`qscwzby7t6-svg`
- ✅ **网络连接**：能访问GitHub
- ✅ **5-10分钟时间**

---

## 🚀 方法一：网页上传（推荐给新手）

### 步骤1：登录GitHub
1. 打开浏览器，访问 https://github.com
2. 点击右上角 **Sign in** 登录
3. 输入用户名：`qscwzby7t6-svg` 和密码

### 步骤2：创建新仓库
1. 点击右上角的 **+** 号（加号图标）
2. 选择 **New repository**
3. 填写仓库信息：

| 字段 | 填写内容 | 说明 |
|------|----------|------|
| Repository name | `Peter` | 仓库名称 |
| Description | `AI口播智能体商业系统 - Windows版与平板极简版` | 项目描述 |
| Public / Private | **Public**（公开）或 **Private**（私有） | 建议先选Public |
| Initialize this repository... | **不要勾选任何选项** | 重要！我们已经有完整文件 |

4. 点击 **Create repository**

### 步骤3：上传项目文件（两种方式）

#### 方式A：直接上传压缩包（最简单）
1. 在仓库页面，点击 **Add file** → **Upload files**
2. 将 `koubo-ai-complete.tar.gz` 拖拽到上传区域
3. 点击 **Commit changes**

#### 方式B：上传解压后的文件夹
1. 解压压缩包到本地：
   ```bash
   tar -xzf koubo-ai-complete.tar.gz
   ```
2. 在仓库页面，点击 **Add file** → **Upload files**
3. 选择整个 `koubo-ai` 文件夹的所有文件
4. 点击 **Commit changes**

### 步骤4：验证上传成功
上传后，你应该能看到以下文件结构：
```
Peter/
├── README.md
├── install-windows.ps1
├── install-windows.bat
├── install-tablet-simple.sh
├── AI口播_手机平板极简版_修复版.py
├── main_commercial.py
├── src/
├── frontend/
└── ...其他文件
```

---

## 💻 方法二：命令行上传（推荐给开发者）

### 步骤1：准备本地环境
```bash
# 1. 打开终端（Windows: PowerShell/Mac: Terminal）
# 2. 下载项目压缩包到本地（如果还没下载）

# 如果你在当前环境，可以直接使用：
cp /workspace/koubo-ai-complete.tar.gz ~/Downloads/
```

### 步骤2：解压项目
```bash
# 进入下载目录
cd ~/Downloads

# 解压压缩包
tar -xzf koubo-ai-complete.tar.gz

# 进入项目目录
cd koubo-ai
```

### 步骤3：配置Git
```bash
# 配置用户信息（替换为你的信息）
git config --global user.name "qscwzby7t6-svg"
git config --global user.email "你的邮箱@example.com"
```

### 步骤4：创建本地仓库
```bash
# 初始化Git仓库
git init

# 添加所有文件
git add .

# 提交更改
git commit -m "feat: 上传完整的AI口播智能体商业系统

包括：
1. Windows商业版（完整功能，支持Web界面）
2. 平板极简版（单文件运行，免安装）
3. 输入长度保护功能（v2.1.0新特性）
4. 完善的一键安装脚本
5. 完整文档和测试套件"
```

### 步骤5：连接到GitHub仓库
```bash
# 添加远程仓库
git remote add origin https://github.com/qscwzby7t6-svg/Peter.git
```

### 步骤6：推送代码
```bash
# 推送到GitHub
git push -u origin master
```

**注意**：如果提示需要认证，请使用以下方式之一：

#### 方式A：使用GitHub Token（推荐）
1. 生成Token：访问 https://github.com/settings/tokens
2. 点击 **Generate new token** → **Generate new token (classic)**
3. 勾选 `repo` 权限
4. 复制Token
5. 推送时使用：
   ```bash
   git push https://你的Token@github.com/qscwzby7t6-svg/Peter.git master
   ```

#### 方式B：使用SSH密钥
```bash
# 生成SSH密钥
ssh-keygen -t ed25519 -C "你的邮箱@example.com"

# 查看公钥
cat ~/.ssh/id_ed25519.pub

# 将公钥添加到GitHub：
# Settings → SSH and GPG keys → New SSH key
```

#### 方式C：使用GitHub CLI
```bash
# 安装GitHub CLI
# Windows: winget install GitHub.cli
# Mac: brew install gh

# 登录
gh auth login

# 推送
git push -u origin master
```

---

## ✅ 验证上传成功

### 检查仓库页面
1. 访问：https://github.com/qscwzby7t6-svg/Peter
2. 应该能看到：
   - ✅ **README.md** 文件（项目介绍）
   - ✅ **install-windows.ps1**（Windows安装脚本）
   - ✅ **install-tablet-simple.sh**（平板安装脚本）
   - ✅ **src/** 目录（源代码）
   - ✅ **106个文件** 左右

### 测试安装脚本可访问性
```bash
# 测试Windows安装脚本
curl -L https://raw.githubusercontent.com/qscwzby7t6-svg/Peter/main/install-windows.ps1 | head -20

# 测试平板安装脚本
curl -L https://raw.githubusercontent.com/qscwzby7t6-svg/Peter/main/install-tablet-simple.sh | head -20
```

---

## 🚀 一键安装URL（上传后可用）

### Windows用户安装
```bash
# PowerShell方式（推荐）
powershell -ExecutionPolicy Bypass -Command "Invoke-WebRequest -Uri 'https://raw.githubusercontent.com/qscwzby7t6-svg/Peter/main/install-windows.ps1' -OutFile 'install.ps1'; .\install.ps1"

# 或分两步
curl -L https://raw.githubusercontent.com/qscwzby7t6-svg/Peter/main/install-windows.ps1 -o install.ps1
powershell -ExecutionPolicy Bypass -File install.ps1
```

### 平板用户安装
```bash
# 在Termux中运行
curl -L https://raw.githubusercontent.com/qscwzby7t6-svg/Peter/main/install-tablet-simple.sh | bash

# 或下载单个文件
curl -L https://raw.githubusercontent.com/qscwzby7t6-svg/Peter/main/AI口播_手机平板极简版_修复版.py -o ai_speaker.py
python ai_speaker.py
```

---

## 🔧 常见问题解决

### 问题1：上传时遇到"Large files detected"
**原因**：GitHub限制单个文件最大100MB
**解决**：
1. 检查是否有大文件：
   ```bash
   find . -type f -size +50M
   ```
2. 删除或压缩大文件
3. 重新上传

### 问题2：git push需要用户名密码
**解决**：
```bash
# 使用Token代替密码
git remote set-url origin https://你的Token@github.com/qscwzby7t6-svg/Peter.git
git push -u origin master
```

### 问题3：仓库已存在文件冲突
**解决**：
```bash
# 强制推送（慎用）
git push -f origin master

# 或先拉取再推送
git pull origin master --allow-unrelated-histories
git push -u origin master
```

### 问题4：无法访问GitHub
**解决**：
1. 检查网络连接
2. 尝试使用SSH方式
3. 使用GitHub Desktop客户端

### 问题5：文件名乱码
**解决**：
```bash
# 配置Git支持中文
git config --global core.quotepath false
git config --global i18n.logoutputencoding utf8
git config --global i18n.commitencoding utf8
```

---

## 📈 后续管理建议

### 1. 创建版本标签
```bash
# 创建v2.1.0标签
git tag v2.1.0
git push origin v2.1.0

# 创建Release
# 访问：https://github.com/qscwzby7t6-svg/Peter/releases/new
```

### 2. 设置项目描述
1. 访问仓库设置：Settings → Options
2. 在 **Description** 填写：`AI口播智能体商业系统 - Windows版与平板极简版`
3. 添加Topics：`ai-speech`, `video-generation`, `automation`

### 3. 配置README显示
1. 确保 `README.md` 文件在根目录
2. 添加项目徽章（可选）：
   ```
   ![Version](https://img.shields.io/badge/version-v2.1.0-blue)
   ![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Android-lightgrey)
   ```

### 4. 添加协作人员（如果需要）
1. Settings → Collaborators
2. 添加其他GitHub用户

---

## 📞 技术支持

### 如果遇到问题
1. **查看GitHub帮助**：https://docs.github.com
2. **搜索类似问题**：在GitHub Issues中搜索
3. **联系GitHub支持**：https://support.github.com

### 本项目相关帮助
- **安装问题**：查看 `README_ONE_CLICK_DEPLOY.md`
- **使用问题**：查看 `平板手机极简使用指南.md`
- **技术问题**：查看 `CHANGELOG_2.1.0.md`

---

## ✅ 完成检查清单

上传完成后，请检查：

- [ ] 仓库地址能访问：https://github.com/qscwzby7t6-svg/Peter
- [ ] README.md文件正常显示
- [ ] 安装脚本能下载：测试curl命令
- [ ] 文件结构完整：至少100个文件
- [ ] 版本号正确：v2.1.0
- [ ] 一键安装URL可用（上传后测试）

---

## 🎉 恭喜！

成功上传后，你的AI口播智能体商业系统就正式上线了！

**用户现在可以通过以下方式安装**：

### Windows用户
```bash
# 一条命令完成安装
powershell -ExecutionPolicy Bypass -Command "Invoke-WebRequest -Uri 'https://raw.githubusercontent.com/qscwzby7t6-svg/Peter/main/install-windows.ps1' -OutFile 'install.ps1'; .\install.ps1"
```

### 平板用户
```bash
# 在Termux中运行
curl -L https://raw.githubusercontent.com/qscwzby7t6-svg/Peter/main/install-tablet-simple.sh | bash
```

**项目特点**：
- ✅ **双版本架构**：Windows商业版 + 平板极简版
- ✅ **输入长度保护**：解决API 400错误
- ✅ **一键安装**：真正开箱即用
- ✅ **完整文档**：从安装到使用全覆盖

---

**最后更新**：2025年5月9日  
**维护者**：qscwzby7t6-svg  
**项目状态**：✅ 准备就绪，等待上传

**有任何问题，随时回来查看此指南！**