# AI口播智能体 - Android/MagicOS平板 Termux部署指南

## 🎯 适用设备

| 设备类型 | 系统版本 | 支持状态 | 部署方式 |
|---------|----------|---------|---------|
| **荣耀平板** | MagicOS 10 (Android 16) | ✅ 完全支持 | Termux + proot-distro |
| **华为MatePad** | HarmonyOS 4.x | ✅ 支持 | Termux + proot-distro |
| **三星平板** | Android 12-16 | ✅ 完全支持 | Termux + proot-distro |
| **小米/OPPO/vivo平板** | Android 12-16 | ✅ 完全支持 | Termux + proot-distro |
| **华为MatePad** | HarmonyOS NEXT 5+ | ❌ 不支持 | 无法运行Android APK |

> **关键区分**：MagicOS 10 = 荣耀(Honor)基于Android 16的定制系统，**支持Android APK**；
> HarmonyOS NEXT = 华为纯鸿蒙系统，**不支持Android APK**，无法使用Termux。

## 📋 安装前准备

### 硬件要求
| 项目 | 最低要求 | 推荐配置 |
|------|---------|---------|
| **内存** | 4GB | 8GB+ |
| **存储空间** | 4GB可用 | 8GB+可用 |
| **CPU** | 4核心 ARM64 | 8核心 ARM64 |
| **网络** | WiFi | 稳定WiFi |

### 软件要求
- **Termux** 0.118.3+ （必须从F-Droid安装）
- **Termux:API** （可选，同源安装）

## 🚀 一键安装（3种方式）

### 方式一：在线安装（推荐）
打开Termux，复制粘贴以下命令：
```bash
# 下载并执行安装脚本
pkg update -y && pkg install -y wget
wget -O install-termux.sh https://raw.githubusercontent.com/your-repo/koubo-ai/main/install-termux.sh
bash install-termux.sh
```

### 方式二：本地安装
```bash
# 1. 将部署包传输到平板
# 通过USB或网盘将 koubo-ai-deploy.zip 复制到平板

# 2. 解压到Termux可访问位置
# 在Termux中执行：
termux-setup-storage  # 授权存储访问
cd ~/storage/downloads
unzip koubo-ai-deploy.zip
cd koubo-ai-deploy
bash install-termux.sh
```

### 方式三：手动输入
```bash
# 如果无法下载脚本，可以直接创建
nano install-termux.sh
# 粘贴脚本内容，保存退出
bash install-termux.sh
```

## ⚡ 安装过程详解

### 步骤0：安装Termux
```bash
# ⚠️ 必须从F-Droid安装，不要用Google Play版本！

# 1. 安装F-Droid
# 浏览器打开: https://f-droid.org/
# 下载安装F-Droid应用商店

# 2. 在F-Droid中搜索Termux并安装

# 3. （可选）安装Termux:API
# 同样从F-Droid安装，必须与Termux同源
```

### MagicOS 10 特别注意
```bash
# 荣耀平板可能阻止安装，解决方法：
# 1. 设置 → 安全 → 关闭"纯净模式"
# 2. 设置 → 应用 → 安装未知应用 → 允许Termux安装
# 3. 如果弹出"为旧版Android设计"警告 → 点击"仍然安装"
```

### 步骤1：配置Termux
```bash
# 打开Termux后自动执行

# 配置国内镜像（加速下载）
termux-change-repo
# 选择: "Mirrors in Chinese Mainland" → 清华大学镜像

# 更新软件包
pkg update -y && pkg upgrade -y

# 授权存储访问
termux-setup-storage

# 防止后台被杀
termux-wake-lock
```

### 步骤2：安装Ubuntu子系统
```bash
# 自动执行，安装proot-distro + Ubuntu
pkg install -y proot-distro
proot-distro install ubuntu
```

### 步骤3：安装Python依赖
```bash
# 在Ubuntu子系统中安装
proot-distro login ubuntu -- bash -c '
    apt update && apt install -y python3 python3-pip ffmpeg
    pip install fastapi uvicorn pydantic loguru openai \
        pydub moviepy pillow requests pyyaml \
        tqdm python-dotenv aiofiles edge-tts yt-dlp \
        jinja2 starlette httpx
'
```

### 步骤4：配置API密钥
```bash
# 编辑配置文件
nano ~/koubo-ai/.env

# 将 yourapikey 替换为真实密钥:
DEEPSEEK_API_KEY=sk-your-real-key
BAIDU_API_KEY=your-baidu-key
BAIDU_SECRET_KEY=your-baidu-secret
```

### 步骤5：启动服务
```bash
# 后台启动
bash ~/koubo-ai/start-bg.sh

# 或前台启动（可看到实时日志）
bash ~/koubo-ai/start.sh
```

## 📱 使用方式

### 本机使用
```
在平板浏览器打开: http://localhost:8000/docs
```

### 局域网其他设备使用
```
1. 查看平板IP: bash ~/koubo-ai/status.sh
2. 其他设备浏览器打开: http://平板IP:8000/docs
```

### 管理面板
```bash
bash ~/koubo-ai/koubo.sh
```

## 🛠️ 管理命令速查

| 命令 | 功能 |
|------|------|
| `bash ~/koubo-ai/start.sh` | 前台启动服务 |
| `bash ~/koubo-ai/start-bg.sh` | 后台启动服务 |
| `bash ~/koubo-ai/stop.sh` | 停止服务 |
| `bash ~/koubo-ai/status.sh` | 查看状态 |
| `bash ~/koubo-ai/logs.sh` | 查看日志 |
| `bash ~/koubo-ai/koubo.sh` | 管理面板 |
| `nano ~/koubo-ai/.env` | 编辑配置 |

## 🚨 常见问题解决

### 1. Termux安装被阻止
```
症状：Android提示"此应用为旧版Android设计"
解决：点击"仍然安装" → "安装"
如果完全阻止：
  - 关闭"纯净模式"：设置 → 安全 → 纯净模式 → 关闭
  - 从F-Droid安装（推荐）
```

### 2. Termux后台被杀
```
症状：服务突然停止
解决：
  1. termux-wake-lock  # 防止休眠
  2. 设置 → 电池 → Termux → 不限制后台
  3. 最近任务 → 锁定Termux（下拉锁定）
  
  # MagicOS 10 额外设置:
  设置 → 电池 → 更多 → Termux → 关闭省电
  设置 → 应用 → Termux → 电池 → 无限制
```

### 3. pip安装超时
```
解决：使用国内镜像
proot-distro login ubuntu -- bash -c '
    pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
    pip install ...
'
```

### 4. 端口被占用
```
# 查看端口占用
proot-distro login ubuntu -- bash -c 'ss -tlnp | grep 8000'

# 更改端口
# 编辑 start.sh，将 --port 8000 改为 --port 8080
```

### 5. FFmpeg不可用
```
# 在Ubuntu子系统中安装
proot-distro login ubuntu -- apt install -y ffmpeg
```

### 6. Python包编译失败
```
# 安装编译工具
proot-distro login ubuntu -- bash -c '
    apt install -y build-essential python3-dev
'

# 单独安装失败的包
proot-distro login ubuntu -- pip install --no-cache-dir <package>
```

## 🔧 性能优化

### 平板资源有限时的优化
```bash
# 编辑配置文件
nano ~/koubo-ai/config/settings.yaml

# 调整以下参数：
system:
  max_workers: 1        # 减少并发工作数
  timeout: 600          # 增加超时时间
video:
  fps: 24               # 降低帧率
  resolution: "540x960" # 降低分辨率
  crf: 30               # 提高压缩率
```

### 存储空间优化
```bash
# 清理缓存
proot-distro login ubuntu -- bash -c '
    pip cache purge
    apt clean
'

# 删除虚拟环境中不必要的文件
proot-distro login ubuntu -- bash -c '
    rm -rf /root/koubo-ai/venv/share
    find /root/koubo-ai/venv -name "__pycache__" -exec rm -rf {} +
'
```

## 🔄 卸载

```bash
# 停止服务
bash ~/koubo-ai/stop.sh

# 删除项目文件
rm -rf ~/koubo-ai

# 卸载Ubuntu子系统
proot-distro remove ubuntu

# 完全清理（包括Termux）
# 在Android设置中清除Termux数据或卸载
```

## 📊 技术架构

```
┌─────────────────────────────────────────────┐
│              Android/MagicOS 平板            │
├─────────────────────────────────────────────┤
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │         Termux (终端模拟器)           │    │
│  │  ┌───────────────────────────────┐  │    │
│  │  │   proot-distro (Ubuntu 22.04) │  │    │
│  │  │  ┌─────────────────────────┐  │  │    │
│  │  │  │   Python 3 + FastAPI    │  │  │    │
│  │  │  │   FFmpeg + MoviePy      │  │  │    │
│  │  │  │   AI口播智能体 v2.0      │  │  │    │
│  │  │  └─────────────────────────┘  │  │    │
│  │  └───────────────────────────────┘  │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  浏览器 ←→ http://localhost:8000             │
│                                             │
└─────────────────────────────────────────────┘
```

---

**版本**: 2.0.0 | **更新**: 2026-05-09 | **支持**: Android 12+ / MagicOS 10