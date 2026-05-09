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
