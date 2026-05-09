# AI口播智能体 - 平板电脑部署完整指南

## 🎯 目标
将你在workbuddy云上开发完成的AI口播智能体商业系统，部署到本地平板电脑（Android 16 / MagicOS 10）上运行使用。

---

## 📱 准备工作清单

### 1. 平板电脑要求
- **系统**: Android 12+/Android 16/MagicOS 10
- **存储**: 至少4GB可用空间
- **内存**: 建议4GB以上
- **网络**: Wi-Fi连接（首次安装需要网络）

### 2. 需要准备的文件
- 项目文件（从workbuddy获取）
- API密钥（DeepSeek、百度智能云等）
- 安装脚本

---

## 🔄 整体部署流程

```mermaid
graph TD
    A[workbuddy云端项目] --> B[下载项目文件];
    B --> C[传输到平板电脑];
    C --> D[安装Termux];
    D --> E[运行安装脚本];
    E --> F[配置API密钥];
    F --> G[启动服务];
    G --> H[🎉 本地使用];
```

---

## 📥 第一步：从workbuddy获取项目文件

你有多种方式将项目文件从workbuddy传输到平板电脑：

### 方法1：直接下载压缩包（最简单）
```bash
# 在workbuddy中打包项目
cd /workspace
tar -czf koubo-ai-tablet.tar.gz koubo-ai/
```

然后通过以下方式传输到平板：
- **微信/QQ**: 发送到平板
- **云盘**: 上传到百度网盘/阿里云盘
- **邮件**: 发送到平板邮箱

### 方法2：使用GitHub/Gitee（推荐）
```bash
# 在workbuddy中创建Git仓库
cd /workspace/koubo-ai
git init
git add .
git commit -m "部署到平板版本"
# 推送到GitHub或Gitee
```

### 方法3：文件管理器直接复制
如果平板支持OTG或网络共享：
- 通过USB数据线连接
- 通过局域网共享文件夹

---

## 📲 第二步：在平板上安装Termux

### 1. 安装Termux
**重要**: 必须从 **F-Droid** 安装Termux，不要从Google Play！

**F-Droid下载地址**: 
```
https://f-droid.org/packages/com.termux/
```

**安装步骤**：
1. 在平板浏览器中打开上面的链接
2. 下载Termux APK文件
3. 安装APK（可能需要允许"未知来源"应用安装）

### 2. 首次配置Termux
打开Termux，执行以下命令：

```bash
# 授予存储权限
termux-setup-storage

# 选择"允许"访问存储
# 这会创建 ~/storage 目录，用于访问平板文件
```

---

## 📂 第三步：将项目文件放到Termux

### 方法A：从存储卡复制（推荐）
```bash
# 在Termux中执行：
cd ~

# 查看存储目录
ls -la storage/

# 假设你把项目文件放在Download目录
cp -r storage/downloads/koubo-ai ./

# 或者如果是压缩包
tar -xzf storage/downloads/koubo-ai-tablet.tar.gz
```

### 方法B：使用wget下载
```bash
# 如果你上传到了GitHub
cd ~
git clone https://github.com/你的用户名/koubo-ai.git

# 或者使用wget
wget -O koubo-ai.tar.gz https://你的下载链接
tar -xzf koubo-ai.tar.gz
```

### 方法C：使用本地Web服务器
```bash
# 1. 在电脑上启动Python HTTP服务器
cd /workspace
python -m http.server 8000

# 2. 在平板Termux中下载
cd ~
wget http://电脑IP:8000/koubo-ai-tablet.tar.gz
tar -xzf koubo-ai-tablet.tar.gz
```

---

## 🚀 第四步：运行一键安装脚本

### 重要：检查你获取的文件
```bash
cd ~/koubo-ai
ls -la
```

你应该看到以下关键文件：
- ✅ `install-termux.sh` - 平板安装脚本
- ✅ `main_commercial.py` - 主程序
- ✅ `.env.example` - 环境变量模板
- ✅ `requirements.txt` - Python依赖

### 执行安装
```bash
# 确保有执行权限
chmod +x install-termux.sh

# 开始安装
bash install-termux.sh
```

**安装过程会**：
1. 配置Termux环境
2. 安装Ubuntu子系统（proot-distro）
3. 部署项目文件
4. 安装Python依赖
5. 创建管理脚本

**预计时间**: 20-40分钟（取决于网络和性能）

---

## ⚙️ 第五步：配置API密钥

安装完成后，需要配置你的API密钥：

```bash
# 进入项目目录
cd ~/koubo-ai

# 编辑环境配置文件
nano .env
```

**将以下yourapikey替换为你的真实密钥**：
```bash
# DeepSeek API密钥
DEEPSEEK_API_KEY=sk-your-actual-deepseek-key

# 百度智能云语音合成
BAIDU_API_KEY=your-baidu-api-key
BAIDU_SECRET_KEY=your-baidu-secret-key

# 可选：HeyGen数字人
HEYGEN_API_KEY=your-heygen-api-key
```

**保存退出**: `Ctrl+O` → 回车 → `Ctrl+X`

---

## ▶️ 第六步：启动和使用系统

### 启动服务
```bash
# 方法1：使用管理脚本
./koubo.sh start

# 方法2：直接启动
proot-distro login ubuntu -- bash -c "cd /root/koubo-ai && python main_commercial.py api"
```

### 检查状态
```bash
# 查看服务状态
./koubo.sh status

# 查看日志
./koubo.sh logs
```

### 访问系统
在平板浏览器中打开：
```
http://localhost:8000
```

或者使用API接口：
```
http://localhost:8000/docs
```

---

## 🔧 常用管理命令

安装完成后，会创建管理脚本 `koubo.sh`：

| 命令 | 功能 | 说明 |
|------|------|------|
| `./koubo.sh start` | 启动服务 | 启动API服务 |
| `./koubo.sh stop` | 停止服务 | 停止所有服务 |
| `./koubo.sh restart` | 重启服务 | 重新启动 |
| `./koubo.sh status` | 查看状态 | 检查服务运行状态 |
| `./koubo.sh logs` | 查看日志 | 实时查看服务日志 |
| `./koubo.sh update` | 更新项目 | 从Git更新代码 |

---

## 🚨 故障排除

### 问题1：安装过程中网络失败
**解决方案**：
```bash
# 更换国内镜像源
termux-change-repo
# 选择清华或中科大镜像
```

### 问题2：存储权限不足
**解决方案**：
1. 平板设置 → 应用 → Termux → 权限 → 打开"存储"权限
2. 重新执行 `termux-setup-storage`

### 问题3：Python依赖安装失败
**解决方案**：
```bash
# 手动安装核心依赖
proot-distro login ubuntu -- bash -c "
    cd /root/koubo-ai
    pip install --no-cache-dir fastapi uvicorn openai requests
"
```

### 问题4：端口8000被占用
**解决方案**：
```bash
# 修改端口配置
nano ~/koubo-ai/.env
# 添加：PORT=8080

# 重启服务
./koubo.sh restart
```

---

## 📊 平板优化建议

### 1. 性能优化
```bash
# 减少内存占用（在 .env 中添加）
MAX_WORKERS=1
LOG_LEVEL=WARNING
```

### 2. 省电设置
- 关闭平板"电池优化"对Termux的限制
- 允许Termux后台运行
- 连接充电器时进行长时间任务

### 3. 存储管理
```bash
# 清理缓存
./koubo.sh cleanup

# 备份数据
./koubo.sh backup
```

---

## 🔄 更新和维护

### 从workbuddy同步更新
```bash
# 如果你使用Git
cd ~/koubo-ai
git pull origin main

# 重新安装依赖
proot-distro login ubuntu -- bash -c "
    cd /root/koubo-ai
    pip install -r requirements.txt
"
```

### 备份数据
```bash
# 备份项目数据
tar -czf koubo-backup-$(date +%Y%m%d).tar.gz \
    ~/koubo-ai/outputs \
    ~/koubo-ai/data \
    ~/koubo-ai/config
```

---

## 🎯 验证安装成功

完成所有步骤后，检查以下内容：

### 1. 服务运行状态
```bash
curl http://localhost:8000/health
```
应该返回：
```json
{"status": "healthy", "version": "2.0.0"}
```

### 2. Web界面访问
打开平板浏览器访问：
- Web界面: `http://localhost:8000`
- API文档: `http://localhost:8000/docs`

### 3. 功能测试
```bash
# 测试简单的任务创建
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"测试任务","type":"extract"}'
```

---

## 📞 技术支持

### 获取帮助的步骤
1. **收集信息**：
   ```bash
   ./koubo.sh info
   ```

2. **查看日志**：
   ```bash
   ./koubo.sh logs > error.log
   ```

3. **提供以下信息**：
   - 平板型号和系统版本
   - Termux版本（`termux-info`）
   - 错误日志内容
   - 安装步骤截图

### 在线资源
- [Termux官方Wiki](https://wiki.termux.com/)
- [proot-distro文档](https://github.com/termux/proot-distro)
- [AI口播智能体GitHub](https://github.com/your-repo/koubo-ai)

---

## ✅ 最终检查清单

### 安装前
- [ ] 平板满足系统要求（Android 12+/4GB存储）
- [ ] 已从workbuddy获取项目文件
- [ ] 有可用的API密钥

### 安装中
- [ ] Termux已从F-Droid安装
- [ ] Termux存储权限已授予
- [ ] 项目文件已放到Termux目录
- [ ] `install-termux.sh`成功运行完成

### 安装后
- [ ] API密钥已配置（`.env`文件）
- [ ] 服务正常启动（`./koubo.sh status`）
- [ ] 可以访问Web界面（`http://localhost:8000`）
- [ ] 功能测试通过

---

## 🎉 恭喜！部署完成

你的AI口播智能体商业系统现在已经在平板电脑上成功运行！

### 你现在可以：
1. **本地使用**: 无需网络即可运行AI口播任务
2. **移动办公**: 随时随地进行内容创作
3. **演示展示**: 向客户展示实际产品
4. **离线测试**: 在没有网络的环境下使用

### 重要提醒：
- **首次使用**可能需要下载模型文件，请连接Wi-Fi
- **电池续航**：长时间运行建议连接充电器
- **数据安全**：定期备份重要数据

---

**开始你的本地AI口播之旅吧！如有任何问题，请参考本文档的故障排除部分。**