# AI口播智能体商业系统

## 🎯 项目概述

一个完整的AI口播智能体商业系统，支持**Windows一键安装**和**平板极简部署**两套方案。

### 📱 双版本架构

| 版本 | 适用场景 | 安装方式 | 功能特点 |
|------|----------|----------|----------|
| **Windows商业版** | 专业用户、商业场景 | 一键安装脚本 | 完整功能，Web界面，多API支持 |
| **平板极简版** | 移动设备、快速使用 | 单文件运行 | 轻量级，免安装，基础口播功能 |

## 🚀 快速开始

### Windows版（完整商业系统）

```bash
# 方法1：PowerShell脚本（推荐）
右键点击 install-windows.ps1 → 以管理员身份运行

# 方法2：批处理脚本
双击 install-windows.bat

# 方法3：Linux/Mac安装
bash install.sh
```

### 平板版（极简单文件）

```bash
# 在Termux中运行（Android/平板）
curl -L https://raw.githubusercontent.com/qscwzby7t6-svg/Peter/main/install-tablet-simple.sh | bash

# 或手动下载单个文件
cd ~/ai-speaker
python ai_speaker_simple.py
```

## 📦 文件结构

```
koubo-ai/
├── README.md                           # 本文档
├── README_ONE_CLICK_DEPLOY.md          # Windows部署详细说明
├── README_TABLET.md                    # 平板版使用指南
├── CHANGELOG_2.1.0.md                  # 版本更新日志
├── .gitignore                          # Git忽略文件
│
├── 📱 平板极简版
│   ├── AI口播_手机平板极简版.py           # 平板版主程序
│   ├── AI口播_手机平板极简版_修复版.py     # 修复版（带输入长度保护）
│   ├── install-tablet-simple.sh       # 平板一键安装脚本
│   └── 平板手机极简使用指南.md            # 平板详细使用指南
│
├── 🪟 Windows商业版
│   ├── install-windows.ps1            # PowerShell安装脚本
│   ├── install-windows.bat            # 批处理安装脚本
│   ├── install.sh                     # Linux/Mac安装脚本
│   ├── main_commercial.py             # 商业版主程序
│   ├── src/                           # 源代码目录
│   └── config/                        # 配置文件
│
├── 🔧 安装脚本
│   ├── deploy.sh                      # 部署管理脚本
│   ├── install-termux.sh              # Termux完整安装脚本
│   └── setup-tablet.sh                # 平板环境设置
│
├── 📊 测试文件
│   ├── test_input_length_fix.py       # 输入长度保护测试
│   ├── test_*.py                      # 各种测试脚本
│   └── *_REPORT.md                    # 测试报告
│
└── 📋 文档
    ├── API_USAGE_GUIDE.md             # API使用指南
    ├── WINDOWS_INSTALL_GUIDE.md       # Windows安装指南
    ├── TERMUX_INSTALL_FIX.md          # Termux安装修复
    └── *_GUIDE.md                     # 其他指南文档
```

## 🛠️ 核心功能

### 🔧 输入长度保护（v2.1.0新特性）
- **自动截断**：超过限制自动截断文本
- **详细错误提示**：明确指导用户调整输入
- **智能警告**：输入时提示文本长度

| 版本 | 限制长度 | 保护机制 |
|------|----------|----------|
| Windows版 | 16000字符 | 自动截断 + 详细日志 |
| 平板版 | 8000字符 | 自动截断 + 用户提示 |

### 🎯 AI口播功能
- **文案重写**：普通文本→口播文案
- **语音合成**：支持百度TTS（可选）
- **批量处理**：从文件批量生成口播
- **多风格支持**：专业/休闲/搞笑等多种风格

### 🌐 Web界面（仅Windows版）
- **API文档**：Swagger UI自动生成
- **健康检查**：系统状态监控
- **任务管理**：异步任务队列

## 🔄 版本更新

### v2.1.0 (2025-05-09)
- ✅ 新增输入长度保护，防止API 400错误
- ✅ 自动截断超长文本功能
- ✅ 详细错误提示，指导用户调整输入
- ✅ 更新所有安装脚本至v2.1.0
- ✅ 创建完整的测试套件

### v2.0.0 (2025-05-08)
- 初始商业版本发布
- 支持DeepSeek/Baidu/HeyGen多API
- 完整的商业系统功能

## 📖 详细文档

### Windows版文档
- [一键部署方案](README_ONE_CLICK_DEPLOY.md)
- [Windows安装指南](WINDOWS_INSTALL_GUIDE.md)
- [API使用指南](API_USAGE_GUIDE.md)
- [版本更新日志](CHANGELOG_2.1.0.md)

### 平板版文档
- [平板使用指南](README_TABLET.md)
- [平板极简指南](平板手机极简使用指南.md)
- [Termux安装修复](TERMUX_INSTALL_FIX.md)

## 🔧 开发与测试

### 测试输入长度保护
```bash
# 测试Windows版
python test_input_length_fix.py

# 测试平板版
python AI口播_手机平板极简版_修复版.py
```

### 运行完整测试
```bash
# Windows商业版测试
python test_system_comprehensive.py

# 商业流程测试
python test_business_workflow.py
```

## 📞 技术支持

### 常见问题

**Q：安装时遇到权限问题？**
A：Windows版需要管理员权限，平板版需要Termux存储权限。

**Q：遇到"400 input length too long"错误？**
A：v2.1.0已内置输入长度保护，会自动截断超长文本。

**Q：语音合成失败？**
A：需要配置百度API密钥，或使用文字版功能。

**Q：Termux安装失败？**
A：确保从F-Droid下载Termux，不要用Google Play版本。

### 故障排除
1. 查看日志文件：`logs/` 目录
2. 检查API密钥：确保.env文件正确配置
3. 测试连接：运行 `python test_basic.py`
4. 查看健康状态：访问 `http://localhost:8000/health`

## 🤝 贡献指南

### 代码提交
```bash
# 提交更改
git add .
git commit -m "feat: 添加输入长度保护功能"

# 推送到GitHub
git push origin main
```

### 版本发布
1. 更新版本号：修改所有安装脚本版本号
2. 更新CHANGELOG：记录所有变更
3. 创建Git标签：`git tag v2.1.0`
4. 推送到远程：`git push origin v2.1.0`

## 📄 许可证

本项目仅供学习和研究使用，商业使用请联系作者。

---

**创建时间**：2025年5月  
**最后更新**：v2.1.0 (2025-05-09)  
**维护者**：Peter  
**GitHub仓库**：https://github.com/qscwzby7t6-svg/Peter