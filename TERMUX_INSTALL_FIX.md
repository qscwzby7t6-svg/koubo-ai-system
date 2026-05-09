# Termux安装问题修复指南

## ❌ 你遇到的问题

**错误信息**：
```
bash: syntax error near unexpected token `;&'
```

**问题原因**：
从网页复制命令时，`&&` 被转义成了 `&amp;&amp;`，这是HTML实体编码问题。

---

## ✅ 正确的安装步骤

### 方法1：逐行执行（推荐，避免复制问题）

在Termux中**一行一行**输入以下命令：

```bash
pkg update -y
```

```bash
pkg install -y wget curl git
```

```bash
cd ~
```

```bash
wget -O install-termux.sh https://raw.githubusercontent.com/your-repo/koubo-ai/main/install-termux.sh
```

```bash
bash install-termux.sh
```

---

### 方法2：使用简化版一键命令

如果上面的方法太麻烦，可以直接复制下面这个**完整脚本内容**到Termux：

```bash
cat > install-koubo.sh << 'EOF'
#!/bin/bash
# AI口播智能体 - Termux简化安装
set -e

echo "开始安装AI口播智能体..."

# 更新软件源
echo "[1/4] 更新软件源..."
pkg update -y

# 安装必要工具
echo "[2/4] 安装必要工具..."
pkg install -y wget curl git

# 下载安装脚本
echo "[3/4] 下载安装脚本..."
if [ -f "install-termux.sh" ]; then
    rm install-termux.sh
fi
wget -O install-termux.sh https://raw.githubusercontent.com/your-repo/koubo-ai/main/install-termux.sh

# 执行安装
echo "[4/4] 开始安装..."
bash install-termux.sh

echo "安装完成！"
EOF

bash install-koubo.sh
```

**使用方法**：
1. 复制上面的所有内容（从 `cat` 开始到最后的 `EOF`）
2. 在Termux中粘贴
3. 按回车执行

---

## 🔍 常见问题排查

### 问题1：网络连接失败
**现象**：`wget` 下载失败，显示连接超时

**解决**：
```bash
# 检查网络
ping -c 3 baidu.com

# 如果网络正常，尝试使用国内镜像
pkg install -y termux-change-repo
termux-change-repo
# 选择清华/中科大镜像源
```

### 问题2：存储权限被拒绝
**现象**：`Permission denied` 或无法写入文件

**解决**：
```bash
# 授予Termux存储权限
termux-setup-storage
```

### 问题3：下载脚本后内容为空
**现象**：`install-termux.sh` 文件大小为0

**解决**：
```bash
# 手动下载
apt install -y curl
curl -o install-termux.sh https://raw.githubusercontent.com/your-repo/koubo-ai/main/install-termux.sh

# 检查文件
ls -la install-termux.sh
```

---

## 📱 针对平板用户的特别提示

### 1. 如何更方便地输入命令

由于平板键盘操作不便，建议：

**方法A：使用Termux内置的复制粘贴**
- 长按屏幕 → 选择"粘贴"
- 或者使用音量键 + V 粘贴

**方法B：使用蓝牙键盘**
- 连接蓝牙键盘后操作更方便

**方法C：使用语音输入**
- 部分平板支持语音转文字输入命令

### 2. 避免复制错误的技巧

**❌ 错误方式**：
- 从网页直接复制多行命令
- 从PDF/Word文档复制
- 从聊天软件复制（可能带格式）

**✅ 正确方式**：
- 使用纯文本编辑器（如Notepad）中转
- 逐行复制执行
- 使用本文档提供的单命令方式

---

## 🚀 快速开始（复制即用）

如果你不想看太多说明，直接复制执行下面的命令：

```bash
pkg update -y && pkg install -y wget && wget -O install-termux.sh https://raw.githubusercontent.com/your-repo/koubo-ai/main/install-termux.sh && bash install-termux.sh
```

**注意**：这行命令使用了 `&&` 连接，确保网络正常的情况下一次性执行完成。

---

## 📞 如果还是不行

如果以上方法都无法解决问题：

1. **截图错误信息**（像你这次做的很好）
2. **记录你的设备型号**（如：华为MatePad Pro, MagicOS 10）
3. **记录Termux版本**（输入 `termux-info` 查看）

然后将这些信息提供给技术支持。

---

## ✅ 安装成功标志

当你看到以下内容时，表示安装成功：

```
╔════════════════════════════════════════════════════════════╗
║                🎉 平板安装完成！                            ║
╚════════════════════════════════════════════════════════════╝

📱 访问地址: http://localhost:8000
📱 管理命令: ./koubo.sh [start|stop|status|logs]
```

---

**最后提醒**：Termux安装需要耐心，首次安装可能需要20-40分钟，请确保设备电量充足并连接Wi-Fi。