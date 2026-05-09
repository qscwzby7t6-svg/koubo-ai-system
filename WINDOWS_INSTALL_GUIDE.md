# AI口播智能体 - Windows系统安装指南

## 🪟 兼容性说明

### ✅ 支持的Windows版本
| Windows版本 | 兼容性 | 推荐方案 |
|-------------|--------|----------|
| **Windows 11** | ✅ 完全支持 | Docker Desktop + WSL2 |
| **Windows 10** | ✅ 完全支持 | Docker Desktop + WSL2 |
| **Windows 8.1** | ⚠️ 有限支持 | 虚拟机方案 |
| **Windows 7** | ❌ 不支持 | 建议升级系统 |

### ✅ 支持的Windows架构
- **x64 (64位)**: ✅ 完全支持
- **ARM64 (如Surface Pro X)**: ⚠️ 有限支持（需ARM兼容镜像）
- **x86 (32位)**: ❌ 不支持（Docker需要64位）

## 🚀 Windows安装方案对比

### 方案一：Docker Desktop + WSL2（**推荐**）
**最适合普通用户，性能最佳**

**优点**：
- ✅ 原生Linux环境
- ✅ 性能接近物理机
- ✅ 完整的Docker支持
- ✅ 易于管理

**要求**：
- Windows 10/11 专业版或更高版本
- 启用虚拟化（BIOS中开启VT-x/AMD-V）
- 至少8GB内存

### 方案二：Docker Desktop（传统模式）
**适合Windows家庭版用户**

**优点**：
- ✅ 支持Windows家庭版
- ✅ 无需WSL2
- ✅ 安装简单

**缺点**：
- ⚠️ 性能较差
- ⚠️ 文件系统兼容性问题
- ⚠️ 路径大小写敏感问题

### 方案三：虚拟机方案
**适合老版本Windows或特殊需求**

**优点**：
- ✅ 支持Windows 8.1等老版本
- ✅ 完全隔离的环境
- ✅ 可随时快照备份

**缺点**：
- ❌ 性能损失较大
- ❌ 配置复杂
- ❌ 资源占用高

### 方案四：云服务器 + 远程访问
**适合平板电脑和性能较弱的设备**

**优点**：
- ✅ 任何Windows版本都支持
- ✅ 不占用本地资源
- ✅ 随时随地访问
- ✅ 自动备份和监控

**缺点**：
- ⚠️ 需要云服务器（月费约$5-$20）
- ⚠️ 依赖网络连接

## 📱 平板电脑使用方案

### 平板类型分析：

| 平板类型 | 可否本地部署 | 推荐方案 |
|---------|-------------|----------|
| **iPad Pro (M1/M2)** | ❌ 无法安装Docker | ✅ 云服务 + Safari访问 |
| **iPad Air/Mini** | ❌ 无法安装Docker | ✅ 云服务 + Safari访问 |
| **Surface Pro (Windows)** | ✅ 同Windows方案 | ✅ Docker Desktop + WSL2 |
| **Surface Go** | ⚠️ 性能有限 | ✅ 云服务 + Edge访问 |
| **Android平板 (如Samsung Tab)** | ⚠️ 有限支持（需root） | ✅ 云服务 + Chrome访问 |
| **华为MatePad** | ❌ 鸿蒙系统不支持 | ✅ 云服务 + 浏览器访问 |
| **Chromebook** | ⚠️ 有限支持（Linux容器） | ✅ 云服务 + Chrome访问 |

### 平板最佳实践：**云服务方案**

对于所有平板电脑，最推荐使用云服务：

```bash
# 1. 在云服务器部署AI口播智能体
# （阿里云/腾讯云/AWS/DigitalOcean等）

# 2. 平板通过浏览器访问
# 地址：https://your-cloud-server.com

# 3. 享受完整功能，无需担心性能
```

## 🔧 Windows详细安装步骤

### 准备工作
1. **检查系统版本**：Win+R → 输入 `winver` → 查看版本号
2. **检查虚拟化**：任务管理器 → 性能 → CPU → 虚拟化是否"已启用"
3. **备份重要数据**：安装过程可能需要重启

### 安装方法一：一键安装脚本（推荐）

#### 使用批处理脚本
```powershell
# 1. 下载安装脚本
# 将 install-windows.bat 复制到Windows电脑

# 2. 右键点击 → 以管理员身份运行

# 3. 按照提示完成安装
```

#### 使用PowerShell脚本
```powershell
# 1. 下载安装脚本
# 将 install-windows.ps1 复制到Windows电脑

# 2. 右键点击 → 使用PowerShell运行
# 或：以管理员身份打开PowerShell，然后执行：
.\install-windows.ps1
```

### 安装方法二：手动安装步骤

#### 步骤1：安装Docker Desktop
```powershell
# 下载Docker Desktop
# 访问：https://www.docker.com/products/docker-desktop/

# 安装选项：
# ☑️ 启用WSL2（推荐）
# ☑️ 添加桌面快捷方式
# ☑️ 开机自动启动
```

#### 步骤2：配置WSL2（如果使用）
```powershell
# 在PowerShell中执行
wsl --install

# 设置默认版本为WSL2
wsl --set-default-version 2

# 安装Ubuntu发行版
wsl --install -d Ubuntu-22.04
```

#### 步骤3：下载项目文件
```powershell
# 在WSL中操作
wsl  # 进入WSL环境

# 下载并安装
curl -O https://example.com/install.sh
sudo bash install.sh
```

#### 步骤4：配置环境变量
```powershell
# 在Windows中编辑配置文件
# 位置：%USERPROFILE%\koubo-ai\.env

# 将 yourapikey 替换为真实密钥：
DEEPSEEK_API_KEY=sk-your-real-key-here
BAIDU_API_KEY=your-baidu-api-key
BAIDU_SECRET_KEY=your-baidu-secret-key
```

#### 步骤5：启动服务
```powershell
# 在WSL中启动
wsl
cd ~/koubo-ai
docker-compose up -d
```

## 💻 Windows专用配置优化

### 性能优化配置
```yaml
# 编辑 docker-compose.yml
services:
  api:
    deploy:
      resources:
        limits:
          cpus: '2'      # 限制CPU使用
          memory: 4G     # 限制内存使用
    volumes:
      # Windows路径映射
      - C:/Users/你的用户名/koubo-ai/outputs:/app/outputs
      - C:/Users/你的用户名/koubo-ai/logs:/app/logs
```

### 网络优化配置
```powershell
# 配置Docker网络模式
# 在Docker Desktop设置中：
# Settings → Resources → Network
# 修改 DNS server: 8.8.8.8
# 启用 HTTP proxy（如需要）
```

### 文件系统优化
```powershell
# 启用WSL2文件系统性能优化
# 创建或编辑 %USERPROFILE%\.wslconfig
[wsl2]
memory=4GB          # 限制WSL2内存使用
processors=2        # 限制CPU核心数
localhostForwarding=true
```

## 📱 平板电脑专用方案

### 方案A：云端部署 + 平板访问（最佳）
```bash
# 1. 购买云服务器（推荐配置）：
#    CPU: 2核心
#    内存: 4GB
#    硬盘: 50GB SSD
#    系统: Ubuntu 22.04
#    价格: 约$5-10/月

# 2. 在云服务器上安装
ssh root@your-server-ip
curl -O https://example.com/install.sh
sudo bash install.sh

# 3. 平板访问
#    浏览器打开: http://your-server-ip:3000
#    或配置域名: https://koubo.your-domain.com
```

### 方案B：Windows平板本地安装
```powershell
# Surface Pro等Windows平板
# 1. 确保连接电源
# 2. 连接稳定Wi-Fi
# 3. 关闭省电模式
# 4. 使用 install-windows.ps1 安装
# 5. 建议使用Docker Desktop + WSL2模式
```

### 方案C：远程桌面连接
```powershell
# 在家用电脑安装，平板远程访问
# 1. 在家用电脑安装AI口播智能体
# 2. 启用Windows远程桌面
# 3. 平板安装Microsoft Remote Desktop
# 4. 远程连接家用电脑使用
```

## 🚨 Windows常见问题解决

### 问题1：虚拟化未启用
**症状**：Docker启动失败，提示"WSL2需要更新内核"

**解决**：
```powershell
# 方法A：BIOS启用虚拟化
# 1. 重启电脑，进入BIOS（通常按F2/Del键）
# 2. 找到Virtualization/VT-x/AMD-V选项
# 3. 设置为Enabled
# 4. 保存并重启

# 方法B：使用PowerShell命令
Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V -All
```

### 问题2：WSL2安装失败
**症状**：wsl --install 失败

**解决**：
```powershell
# 手动安装WSL2
dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart
dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart

# 下载WSL2内核更新包
# https://aka.ms/wsl2kernel

# 设置WSL2为默认
wsl --set-default-version 2
```

### 问题3：端口冲突
**症状**：8000或3000端口被占用

**解决**：
```powershell
# 查看端口占用
netstat -ano | findstr :8000

# 修改docker-compose.yml端口
ports:
  - "8080:8000"   # 改为其他端口
  - "3001:3000"   # 改为其他端口
```

### 问题4：文件权限问题
**症状**：Docker容器无法写入文件

**解决**：
```powershell
# 方法A：在WSL中操作文件
wsl
sudo chmod -R 755 /mnt/c/Users/你的用户名/koubo-ai

# 方法B：使用Docker Desktop的文件共享设置
# Docker Desktop → Settings → Resources → File Sharing
# 添加项目目录到共享列表
```

### 问题5：性能缓慢
**症状**：服务响应慢，CPU占用高

**解决**：
```powershell
# 1. 限制资源使用
# 编辑 docker-compose.yml，限制CPU和内存

# 2. 使用SSD硬盘
# 确保项目目录在SSD上

# 3. 关闭不必要的Windows服务
# 减少后台程序占用
```

## 📊 Windows性能优化建议

### 硬件要求
| 组件 | 最低要求 | 推荐配置 |
|------|----------|----------|
| **CPU** | 4核心 | 8核心或以上 |
| **内存** | 8GB | 16GB或以上 |
| **硬盘** | SSD 100GB | SSD 256GB或以上 |
| **网络** | 10Mbps宽带 | 50Mbps或以上 |

### 软件优化
```powershell
# 1. 关闭Windows Defender实时保护（仅Docker构建时）
# 设置 → 更新与安全 → Windows安全中心 → 病毒与威胁防护 → 管理设置 → 关闭实时保护

# 2. 调整Docker资源分配
# Docker Desktop → Settings → Resources
# CPU: 分配4-6核心
# Memory: 分配6-8GB
# Swap: 2GB

# 3. 使用性能模式
# 电源选项 → 高性能模式
```

## 📁 Windows文件结构

### 安装后目录
```
C:\Users\[用户名]\koubo-ai\          # 主项目目录
├── docker-compose.yml              # 服务编排配置
├── Dockerfile                      # 容器定义
├── .env                            # 环境配置（需修改）
├── logs\                           # 系统日志
│   ├── api.log                    # API服务日志
│   └── error.log                  # 错误日志
├── outputs\                        # 输出文件
│   ├── videos\                    # 生成的视频
│   ├── audios\                    # 音频文件
│   └── scripts\                   # 文案文件
└── project\                        # 项目源代码
    ├── src\                       # Python后端
    ├── frontend\                  # Vue前端
    └── config\                    # 配置文件
```

### WSL2中的对应目录
```
# 在WSL中访问Windows文件
/mnt/c/Users/[用户名]/koubo-ai/

# 建议在WSL中直接操作
/home/[wsl用户名]/koubo-ai/
```

## 🔄 Windows与平板协同方案

### 方案1：开发在Windows，使用在平板
```bash
# Windows电脑：安装完整开发环境
# 平板电脑：通过浏览器访问 http://windows-ip:3000

# 优点：
# - Windows处理AI计算
# - 平板只负责交互界面
# - 性能最佳分配
```

### 方案2：云服务器作为中介
```bash
# Windows电脑：上传素材和配置
# 云服务器：运行AI口播智能体
# 平板电脑：访问云服务器界面

# 优点：
# - 随时随地访问
# - 多设备协同
# - 自动备份数据
```

### 方案3：同步工作流
```bash
# Windows：视频处理和导出
# 云存储：同步项目文件（如OneDrive）
# 平板：审核和发布

# 优点：
# - 分工明确
# - 充分利用各设备优势
# - 数据实时同步
```

## 🎯 Windows安装检查清单

### 安装前检查
- [ ] Windows 10/11 64位系统
- [ ] 至少8GB可用内存
- [ ] 至少20GB可用磁盘空间
- [ ] 稳定的网络连接
- [ ] 管理员权限

### 安装过程
- [ ] 安装Docker Desktop
- [ ] 配置WSL2（推荐）
- [ ] 下载项目文件
- [ ] 配置API密钥
- [ ] 构建Docker镜像
- [ ] 启动服务

### 安装后验证
- [ ] 访问 http://localhost:8000/health
- [ ] 访问 http://localhost:3000
- [ ] 测试用户登录（admin/admin123）
- [ ] 创建第一个任务测试

## 📞 Windows技术支持

### 获取帮助
```powershell
# 1. 查看Docker日志
docker-compose logs

# 2. 检查服务状态
docker-compose ps

# 3. 验证网络连接
curl http://localhost:8000/health

# 4. 重启服务
docker-compose restart
```

### 常用命令
```powershell
# Windows PowerShell中
./启动AI口播.bat      # 启动服务
./停止AI口播.bat      # 停止服务
./查看AI口播日志.bat   # 查看日志

# 或使用docker命令
docker-compose up -d   # 启动
docker-compose down    # 停止
docker-compose logs -f # 查看日志
```

### 紧急恢复
```powershell
# 完全重新安装
# 1. 停止服务
docker-compose down

# 2. 删除容器和镜像
docker system prune -a

# 3. 重新运行安装脚本
.\install-windows.ps1
```

## 🎉 开始使用

### Windows用户最佳实践
1. **使用WSL2模式**：性能最好，兼容性最佳
2. **配置API密钥**：编辑 `.env` 文件替换yourapikey
3. **创建桌面快捷方式**：方便日常管理
4. **定期备份数据**：特别是outputs目录

### 平板用户最佳实践
1. **使用云服务器方案**：不依赖平板性能
2. **配置域名访问**：便于记忆和分享
3. **启用HTTPS**：确保数据传输安全
4. **设置自动备份**：云端数据安全有保障

---

**总结**：
✅ **Windows可以安装**：通过Docker Desktop + WSL2方案  
✅ **平板可以使用**：推荐云服务器 + 浏览器访问方案  
✅ **性能有保障**：根据设备选择合适方案  
✅ **操作简单**：提供一键安装脚本和详细指南  

**选择建议**：
- **高性能Windows电脑**：本地安装，享受最佳性能
- **普通Windows电脑**：本地安装，适当限制资源
- **平板电脑**：云服务器方案，随时随地访问
- **多设备协同**：云服务器作为中心，所有设备访问

现在您可以根据设备情况选择最合适的安装方案，开始使用AI口播智能体！