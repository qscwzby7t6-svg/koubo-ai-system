# AI口播智能体 - 一键傻瓜式部署方案

## 🎯 方案概述

本方案提供**真正的一键安装、开箱即用**体验，满足条件的电脑只需执行一个命令即可完成全部部署。系统默认使用 `yourapikey` 作为API密钥占位符，用户安装后只需替换为自己的真实密钥即可使用。

## 📦 部署包文件清单

```
AI口播智能体一键部署包/
├── install.sh                    # 主安装脚本（一键执行）
├── deploy.sh                     # 管理脚本（启动/停止/状态等）
├── docker-compose.yml            # Docker编排配置
├── docker-compose.prod.yml       # 生产环境配置
├── Dockerfile                    # Docker镜像定义
├── .env.example                  # 环境变量模板
├── nginx.conf                    # Nginx配置文件
├── README_ONE_CLICK_DEPLOY.md    # 本文档
└── 项目文件/
    ├── src/                      # 源代码
    ├── frontend/                 # 前端界面
    ├── config/                   # 配置文件
    └── ...                       # 其他项目文件
```

## 🚀 快速开始

### 方式一：直接安装（推荐）
```bash
# 下载安装脚本
curl -O https://raw.githubusercontent.com/your-repo/koubo-ai/main/install.sh

# 赋予执行权限
chmod +x install.sh

# 一键安装
sudo bash install.sh
```

### 方式二：完整包部署
```bash
# 1. 下载部署包
wget https://github.com/your-repo/koubo-ai/releases/latest/koubo-ai-deploy.tar.gz

# 2. 解压
tar -zxvf koubo-ai-deploy.tar.gz
cd koubo-ai-deploy

# 3. 安装
sudo bash install.sh
```

## 💻 系统要求

### 最低配置
- **操作系统**: Ubuntu 18.04+, Debian 10+, CentOS 7+
- **CPU**: 2核心或以上
- **内存**: 2GB或以上
- **磁盘空间**: 5GB可用空间
- **网络**: 能访问互联网

### 推荐配置
- **操作系统**: Ubuntu 22.04 LTS
- **CPU**: 4核心或以上
- **内存**: 4GB或以上
- **磁盘空间**: 20GB可用空间
- **网络**: 稳定的互联网连接

## 📋 安装过程

### 步骤概览
1. ✅ 检查系统环境
2. ✅ 自动安装Docker和Docker Compose
3. ✅ 准备项目文件
4. ✅ 配置环境变量（默认使用yourapikey）
5. ✅ 构建Docker镜像
6. ✅ 启动服务
7. ✅ 创建快捷命令
8. ✅ 验证安装结果

### 详细流程
```bash
# 安装过程示例
[步骤] 1. 检查系统环境...
[信息] 操作系统: Ubuntu 22.04
[信息] 系统内存: 4096MB
[成功] 系统检查完成

[步骤] 2. 安装Docker环境...
[信息] Docker已安装: 24.0.7
[信息] Docker Compose已安装: 2.23.0
[成功] Docker环境就绪

[步骤] 3. 准备项目文件...
[信息] 创建项目目录: /opt/koubo-ai
[成功] 项目目录结构创建完成

[步骤] 4. 配置环境变量...
[信息] 环境变量已配置为默认值
[提示] 请编辑 .env 文件，将'yourapikey'替换为您的实际API密钥

[步骤] 5. 构建Docker镜像...
[信息] 开始构建AI口播智能体镜像...
[成功] Docker镜像构建成功

[步骤] 6. 启动AI口播智能体服务...
[信息] 正在启动服务...
[成功] 服务启动成功
[信息] 等待服务启动完成...
[成功] API服务运行正常

[步骤] 7. 创建系统快捷命令...
[信息] 已创建管理命令: koubo-ai
[提示] 使用命令: koubo-ai [dev|prod|start|stop|restart|status|logs]

[步骤] 8. 安装完成验证...
🎉 安装成功！
```

## ⚙️ 配置说明

### 1. API密钥配置
安装完成后，编辑配置文件：
```bash
nano /opt/koubo-ai/.env
```

将以下内容的 `yourapikey` 替换为您的真实API密钥：
```bash
# LLM API密钥
DEEPSEEK_API_KEY=yourapikey

# 百度语音合成API密钥
BAIDU_API_KEY=yourapikey
BAIDU_SECRET_KEY=yourapikey

# 数字人API密钥
HEYGEN_API_KEY=yourapikey
```

### 2. 必需API密钥
| 服务 | 用途 | 获取地址 | 是否必需 |
|------|------|----------|----------|
| **DeepSeek** | 文案优化和语义仿写 | [deepseek.com](https://platform.deepseek.com) | ✅ 必需 |
| **百度智能云** | 语音合成(TTS) | [cloud.baidu.com](https://cloud.baidu.com/product/speech) | ✅ 必需 |
| **HeyGen** | 数字人视频生成 | [heygen.com](https://www.heygen.com) | ⚠️ 可选 |

### 3. 系统端口
- **API服务**: 8000端口
- **前端界面**: 3000端口（开发）或80端口（生产）
- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health

## 🛠️ 使用指南

### 管理命令
安装完成后，可以使用以下命令管理服务：

```bash
# 启动服务
koubo-start
# 或
cd /opt/koubo-ai && docker-compose up -d

# 停止服务
koubo-stop
# 或
cd /opt/koubo-ai && docker-compose down

# 查看状态
koubo-status
# 或
cd /opt/koubo-ai && docker-compose ps

# 查看日志
koubo-logs
# 或
cd /opt/koubo-ai && docker-compose logs -f

# 完整管理脚本
koubo-ai dev      # 开发模式
koubo-ai prod     # 生产模式
koubo-ai start    # 启动服务
koubo-ai stop     # 停止服务
koubo-ai restart  # 重启服务
koubo-ai status   # 查看状态
koubo-ai logs     # 查看日志
koubo-ai backup   # 备份数据
koubo-ai restore  # 恢复数据
```

### 访问系统
1. **API服务**: http://localhost:8000
2. **API文档**: http://localhost:8000/docs
3. **前端界面**: http://localhost:3000
4. **健康检查**: http://localhost:8000/health

### 默认账户
- **用户名**: admin
- **密码**: admin123

## 🔧 故障排除

### 常见问题

#### 1. 安装失败 - Docker未安装
```bash
# 手动安装Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo systemctl start docker
sudo systemctl enable docker
```

#### 2. 端口冲突
如果8000或3000端口被占用，修改docker-compose.yml：
```yaml
# 修改端口映射
ports:
  - "8080:8000"   # 将外部8080映射到内部8000
```

#### 3. 内存不足
```bash
# 增加Docker内存限制
sudo nano /etc/docker/daemon.json
# 添加：
{
  "default-shm-size": "1g"
}
sudo systemctl restart docker
```

#### 4. API服务无法访问
```bash
# 检查服务状态
koubo-status

# 查看日志
koubo-logs

# 重启服务
koubo-restart
```

#### 5. 忘记管理命令
```bash
# 查看所有可用命令
ls -la /usr/local/bin/koubo-*

# 手动执行
cd /opt/koubo-ai
./deploy.sh help
```

## 📁 文件结构说明

### 安装后的目录结构
```
/opt/koubo-ai/
├── .env                     # 环境变量配置（需修改）
├── deploy.sh               # 管理脚本
├── docker-compose.yml      # Docker编排
├── docker-compose.prod.yml # 生产配置
├── Dockerfile             # Docker镜像定义
├── nginx.conf             # Nginx配置
├── uninstall.sh           # 卸载脚本
├── logs/                  # 系统日志
│   ├── api.log           # API服务日志
│   └── error.log         # 错误日志
├── outputs/               # 输出文件
│   ├── videos/           # 生成的视频
│   ├── audios/           # 音频文件
│   └── scripts/          # 文案文件
├── assets/                # 素材库
│   ├── bgm/              # 背景音乐
│   └── templates/        # 视频模板
├── data/                  # 数据存储
├── config/                # 配置文件
│   └── settings.yaml     # 系统配置
└── backups/               # 备份目录
```

### 重要文件说明
- **`.env`**: 核心配置文件，包含所有API密钥
- **`deploy.sh`**: 完整的管理脚本，支持多种操作模式
- **`docker-compose.yml`**: 服务编排定义，控制所有容器
- **`uninstall.sh`**: 安全卸载脚本，清理所有安装内容

## 🔄 更新与维护

### 更新系统
```bash
cd /opt/koubo-ai
koubo-ai update
# 或
docker-compose pull
docker-compose up -d --force-recreate
```

### 备份数据
```bash
# 自动备份
koubo-ai backup
# 或手动备份
cd /opt/koubo-ai
tar -czf backup-$(date +%Y%m%d).tar.gz outputs/ data/ config/
```

### 恢复数据
```bash
# 从最新备份恢复
koubo-ai restore
# 或手动恢复
cd /opt/koubo-ai
tar -xzf backup-20250101.tar.gz
```

### 卸载系统
```bash
# 安全卸载（保留数据）
cd /opt/koubo-ai
./uninstall.sh

# 完全卸载（删除所有数据）
cd /opt/koubo-ai
docker-compose down -v
rm -rf /opt/koubo-ai
```

## 🌐 生产环境部署

### 生产模式
```bash
# 切换到生产模式
cd /opt/koubo-ai
koubo-ai prod

# 或使用生产配置
docker-compose -f docker-compose.prod.yml up -d
```

### 生产环境建议
1. **配置SSL证书**：启用HTTPS加密
2. **设置域名**：使用域名代替IP地址
3. **启用防火墙**：限制不必要的端口访问
4. **定期备份**：设置自动备份任务
5. **监控告警**：配置服务监控

### 启用HTTPS
```bash
# 1. 申请SSL证书（Let's Encrypt）
sudo apt install certbot python3-certbot-nginx
sudo certbot certonly --nginx -d your-domain.com

# 2. 配置Nginx SSL
# 修改 nginx.conf 中的SSL配置
```

## 📈 性能优化

### 资源配置
根据服务器配置调整 `docker-compose.yml`：

```yaml
services:
  api:
    deploy:
      resources:
        limits:
          cpus: '4'      # CPU核心数
          memory: 8G     # 内存限制
        reservations:
          cpus: '1'
          memory: 2G
```

### 数据库优化（可选）
```bash
# 启用PostgreSQL数据库
# 修改 docker-compose.yml 中的数据库配置
```

### 缓存优化（可选）
```bash
# 启用Redis缓存
# 修改 docker-compose.yml 中的Redis配置
```

## 🛡️ 安全建议

### 1. 修改默认密码
```bash
# 修改默认管理员密码
# 编辑源代码中的认证配置
```

### 2. 配置防火墙
```bash
# 只开放必要端口
sudo ufw allow 22/tcp      # SSH
sudo ufw allow 80/tcp      # HTTP
sudo ufw allow 443/tcp     # HTTPS
sudo ufw enable
```

### 3. 定期更新
```bash
# 更新系统和依赖
sudo apt update && sudo apt upgrade -y
cd /opt/koubo-ai && koubo-ai update
```

### 4. 访问控制
- 使用Nginx配置IP白名单
- 启用API访问令牌
- 配置请求速率限制

## 📚 学习资源

### 官方文档
- **API文档**: http://localhost:8000/docs
- **管理指南**: 本文档
- **故障排除**: 见故障排除章节

### 视频教程
- 安装演示视频
- 使用教程视频
- 故障排除视频

### 社区支持
- GitHub Issues: 问题反馈
- Discord频道: 实时交流
- 技术博客: 最佳实践

## 🎉 开始使用

### 第一步：测试安装
```bash
# 测试API健康
curl http://localhost:8000/health

# 测试用户登录
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

### 第二步：配置API密钥
编辑 `/opt/koubo-ai/.env` 文件，替换所有 `yourapikey` 为您的真实API密钥。

### 第三步：创建第一个任务
```bash
# 通过API创建任务
curl -X POST http://localhost:8000/api/v1/extract \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.douyin.com/video/your-video-id",
    "style": "casual",
    "auto_rewrite": true
  }'
```

### 第四步：访问Web界面
打开浏览器访问：http://localhost:3000
使用 admin/admin123 登录，开始使用完整的AI口播智能体功能。

## 📞 技术支持

### 获取帮助
- **查看日志**: `koubo-logs`
- **系统状态**: `koubo-status`
- **重启服务**: `koubo-restart`

### 问题反馈
1. 查看日志文件：`/opt/koubo-ai/logs/`
2. 复制错误信息
3. 提交GitHub Issue

### 紧急恢复
```bash
# 完全重新安装
cd /opt/koubo-ai
./uninstall.sh
cd /
rm -rf /opt/koubo-ai
# 然后重新运行安装脚本
```

---

**最后更新**: 2026-05-09  
**版本**: 一键部署方案 v2.0.0  
**设计理念**: 最简单、最稳定、最易用  
**承诺**: 真正的开箱即用体验

> **提示**: 安装过程中遇到任何问题，请参考本文档的故障排除章节，或通过GitHub Issues寻求帮助。