#!/usr/bin/env python3
"""
AI口播智能体 - 一键部署包创建脚本
将项目打包为完整的傻瓜式部署包
"""

import os
import sys
import shutil
import tarfile
import json
from pathlib import Path
from datetime import datetime

def create_package_structure():
    """创建部署包目录结构"""
    print("📦 创建部署包结构...")
    
    package_dir = Path("/workspace/koubo-ai-deploy")
    
    # 清理旧目录
    if package_dir.exists():
        shutil.rmtree(package_dir)
    
    # 创建目录结构
    directories = [
        package_dir,
        package_dir / "project",
        package_dir / "docs",
        package_dir / "scripts"
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"  ✅ 创建目录: {directory}")
    
    return package_dir

def copy_essential_files(package_dir):
    """复制必需的文件到部署包"""
    print("\n📄 复制必需文件...")
    
    source_dir = Path("/workspace/koubo-ai")
    
    # 核心配置文件
    essential_files = [
        # 配置文件
        ".env.example",
        "docker-compose.yml",
        "docker-compose.prod.yml",
        "Dockerfile",
        "nginx.conf",
        
        # 脚本文件
        "deploy.sh",
        "install.sh",
        
        # 文档
        "README_ONE_CLICK_DEPLOY.md",
        "API_USAGE_GUIDE.md",
        "FINAL_FIX_REPORT.md",
        "PRODUCTION_DEPLOYMENT_GUIDE.md",
        
        # 项目文件
        "main_commercial.py",
        "requirements.txt",
        "requirements-additional.txt",
        "runbook.md",
    ]
    
    # 复制文件
    for file_name in essential_files:
        source_file = source_dir / file_name
        if source_file.exists():
            shutil.copy2(source_file, package_dir / file_name)
            print(f"  ✅ 复制: {file_name}")
        else:
            print(f"  ⚠️  文件不存在: {file_name}")
    
    return package_dir

def copy_project_structure(package_dir):
    """复制项目源代码结构"""
    print("\n📁 复制项目结构...")
    
    source_dir = Path("/workspace/koubo-ai")
    dest_dir = package_dir / "project"
    
    # 复制src目录
    src_source = source_dir / "src"
    if src_source.exists():
        shutil.copytree(src_source, dest_dir / "src", 
                       ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        print(f"  ✅ 复制源代码: src/")
    
    # 复制frontend目录
    frontend_source = source_dir / "frontend"
    if frontend_source.exists():
        shutil.copytree(frontend_source, dest_dir / "frontend")
        print(f"  ✅ 复制前端: frontend/")
    
    # 复制config目录
    config_source = source_dir / "config"
    if config_source.exists():
        shutil.copytree(config_source, dest_dir / "config")
        print(f"  ✅ 复制配置: config/")
    
    # 复制测试脚本
    test_files = [
        "test_system_comprehensive.py",
        "issue_fix.py",
        "fix_remaining_issues.py",
    ]
    
    for test_file in test_files:
        source_file = source_dir / test_file
        if source_file.exists():
            shutil.copy2(source_file, dest_dir / test_file)
            print(f"  ✅ 复制测试脚本: {test_file}")
    
    return package_dir

def create_simplified_env():
    """创建简化的环境变量文件"""
    print("\n⚙️  创建简化环境配置...")
    
    env_content = """# AI口播智能体 - 一键部署环境配置
# 安装后请将 yourapikey 替换为您的真实API密钥

# ========== 必需API密钥 ==========
# DeepSeek API密钥 - 用于文案优化和语义仿写
DEEPSEEK_API_KEY=yourapikey

# 百度智能云TTS - 用于语音合成
BAIDU_API_KEY=yourapikey
BAIDU_SECRET_KEY=yourapikey

# HeyGen API密钥 - 用于数字人视频生成（可选）
HEYGEN_API_KEY=yourapikey

# ========== 可选API密钥 ==========
# Fish Audio - 备用语音合成
FISH_AUDIO_API_KEY=

# OpenAI - 备用LLM和TTS
OPENAI_API_KEY=
OPENAI_TTS_API_KEY=

# ========== 系统配置 ==========
# 日志级别: DEBUG, INFO, WARNING, ERROR
LOG_LEVEL=INFO

# 工作进程数
MAX_WORKERS=2

# 请求超时（秒）
REQUEST_TIMEOUT=30

# ========== 发布平台配置（可选） ==========
# 抖音
DOUYIN_ACCESS_TOKEN=
DOUYIN_APP_KEY=

# B站
BILIBILI_ACCESS_TOKEN=

# ========== 代理设置（可选） ==========
# HTTP_PROXY=http://your-proxy:port
# HTTPS_PROXY=http://your-proxy:port
"""
    
    package_dir = Path("/workspace/koubo-ai-deploy")
    env_file = package_dir / ".env.simple"
    
    with open(env_file, "w", encoding="utf-8") as f:
        f.write(env_content)
    
    print(f"  ✅ 创建简化环境文件: .env.simple")
    
    return env_file

def create_quick_start_guide(package_dir):
    """创建快速启动指南"""
    print("\n📚 创建快速启动指南...")
    
    quick_start_content = """# AI口播智能体 - 快速启动指南

## 🚀 最快安装方式

### 方法一：在线安装（推荐）
```bash
# 下载安装脚本
curl -O https://example.com/koubo-ai/install.sh

# 执行安装
chmod +x install.sh
sudo bash install.sh
```

### 方法二：本地安装
```bash
# 解压部署包
tar -zxvf koubo-ai-deploy.tar.gz
cd koubo-ai-deploy

# 执行安装
sudo bash install.sh
```

## ⚡ 3分钟快速配置

### 1. 安装完成后
系统将安装在 `/opt/koubo-ai` 目录

### 2. 配置API密钥
```bash
# 编辑配置文件
nano /opt/koubo-ai/.env

# 将以下内容中的 yourapikey 替换为您的真实密钥：
# DEEPSEEK_API_KEY=yourapikey
# BAIDU_API_KEY=yourapikey
# BAIDU_SECRET_KEY=yourapikey
```

### 3. 重启服务使配置生效
```bash
cd /opt/koubo-ai
docker-compose restart
```

### 4. 验证安装
```bash
# 检查服务状态
curl http://localhost:8000/health

# 预期输出：
# {"status":"healthy","version":"2.0.0",...}
```

## 🎯 立即使用

### 访问Web界面
打开浏览器访问：http://localhost:3000
- **用户名**: admin
- **密码**: admin123

### 通过API使用
```bash
# 获取认证令牌
curl -X POST http://localhost:8000/api/v1/auth/login \\
  -H "Content-Type: application/json" \\
  -d '{"username":"admin","password":"admin123"}'

# 创建第一个任务
curl -X POST http://localhost:8000/api/v1/extract \\
  -H "Content-Type: application/json" \\
  -d '{
    "url": "https://www.douyin.com/video/your-video-id",
    "style": "casual"
  }'
```

## 🛠️ 常用命令

```bash
# 启动服务
koubo-start

# 停止服务
koubo-stop

# 查看状态
koubo-status

# 查看日志
koubo-logs

# 备份数据
koubo-ai backup

# 重启服务
koubo-ai restart
```

## 📞 遇到问题？

### 1. 服务无法启动
```bash
# 查看错误日志
koubo-logs

# 重新安装
cd /opt/koubo-ai
./uninstall.sh
cd /opt
bash koubo-ai-deploy/install.sh
```

### 2. API密钥错误
1. 确认已正确配置 `.env` 文件
2. 确认API密钥有足够的额度
3. 重启服务：`koubo-ai restart`

### 3. 端口冲突
修改 `/opt/koubo-ai/docker-compose.yml` 中的端口号：
```yaml
ports:
  - "8080:8000"  # 改为其他端口
```

## 📈 下一步

1. ✅ 安装系统
2. ✅ 配置API密钥
3. ✅ 测试基本功能
4. 🎯 开始创建您的第一个AI口播视频！
5. 📊 探索高级功能和优化设置

---

**安装时间**: 约5-10分钟  
**配置时间**: 约2-3分钟  
**总时间**: 10分钟内可开始使用

> **提示**: 完整文档请查看 `README_ONE_CLICK_DEPLOY.md`
"""

    quick_start_file = package_dir / "QUICK_START.md"
    with open(quick_start_file, "w", encoding="utf-8") as f:
        f.write(quick_start_content)
    
    print(f"  ✅ 创建快速启动指南: QUICK_START.md")
    
    return quick_start_file

def create_verification_script(package_dir):
    """创建系统验证脚本"""
    print("\n🧪 创建验证脚本...")
    
    script_content = """#!/bin/bash
# AI口播智能体 - 系统验证脚本
# 安装后运行此脚本验证系统状态

set -e

echo "🔍 AI口播智能体 - 系统验证"
echo "========================================"

# 检查目录
echo ""
echo "📁 检查目录结构..."
if [ -d "/opt/koubo-ai" ]; then
    echo "✅ 安装目录存在: /opt/koubo-ai"
else
    echo "❌ 安装目录不存在"
    exit 1
fi

# 检查Docker服务
echo ""
echo "🐳 检查Docker服务..."
if command -v docker &> /dev/null; then
    echo "✅ Docker已安装"
else
    echo "❌ Docker未安装"
    exit 1
fi

# 检查容器状态
echo ""
echo "📦 检查容器状态..."
cd /opt/koubo-ai
if docker-compose ps | grep -q "Up"; then
    echo "✅ 容器正在运行"
else
    echo "⚠️  容器未运行，尝试启动..."
    docker-compose up -d
    sleep 10
fi

# 检查API健康
echo ""
echo "🌐 检查API健康..."
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ API服务正常"
    
    # 获取详细健康信息
    HEALTH_INFO=$(curl -s http://localhost:8000/health)
    echo "📊 健康状态: $(echo $HEALTH_INFO | python3 -c "import sys, json; data=json.load(sys.stdin); print(data.get('status', 'unknown'))")"
else
    echo "❌ API服务异常"
    echo "查看日志: docker-compose logs api"
    exit 1
fi

# 检查环境配置
echo ""
echo "⚙️  检查环境配置..."
ENV_FILE="/opt/koubo-ai/.env"
if [ -f "$ENV_FILE" ]; then
    echo "✅ 环境文件存在"
    
    # 检查是否还是默认密钥
    if grep -q "yourapikey" "$ENV_FILE"; then
        echo "⚠️  警告: 检测到默认API密钥(yourapikey)"
        echo "请编辑 $ENV_FILE 替换为您的真实密钥"
    else
        echo "✅ API密钥已配置"
    fi
else
    echo "❌ 环境文件不存在"
    exit 1
fi

# 检查前端服务
echo ""
echo "🎨 检查前端服务..."
if curl -s http://localhost:3000 > /dev/null; then
    echo "✅ 前端服务正常"
else
    echo "⚠️  前端服务未响应（可能未启用）"
fi

# 测试用户认证
echo ""
echo "🔐 测试用户认证..."
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}')
  
if echo "$LOGIN_RESPONSE" | grep -q "token"; then
    echo "✅ 用户认证正常"
    TOKEN=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data.get('token', ''))")
    echo "🔑 获取到Token: ${TOKEN:0:20}..."
else
    echo "❌ 用户认证失败"
    echo "响应: $LOGIN_RESPONSE"
fi

echo ""
echo "========================================"
echo "🎉 系统验证完成！"
echo ""
echo "📋 访问地址:"
echo "  Web界面: http://localhost:3000"
echo "  API文档: http://localhost:8000/docs"
echo "  健康检查: http://localhost:8000/health"
echo ""
echo "🔑 默认账户:"
echo "  用户名: admin"
echo "  密码: admin123"
echo ""
echo "📞 如有问题，请查看日志:"
echo "  cd /opt/koubo-ai && docker-compose logs -f"
"""

    script_file = package_dir / "verify_installation.sh"
    with open(script_file, "w", encoding="utf-8") as f:
        f.write(script_content)
    
    # 设置执行权限
    os.chmod(script_file, 0o755)
    
    print(f"  ✅ 创建验证脚本: verify_installation.sh")
    
    return script_file

def create_package_info(package_dir):
    """创建包信息文件"""
    print("\n📋 创建包信息...")
    
    package_info = {
        "package_name": "koubo-ai-one-click-deploy",
        "version": "2.0.0",
        "description": "AI口播智能体 - 一键傻瓜式部署包",
        "created_at": datetime.now().isoformat(),
        "system_requirements": {
            "os": ["Ubuntu 18.04+", "Debian 10+", "CentOS 7+"],
            "cpu": "2 cores minimum",
            "memory": "2GB minimum",
            "disk_space": "5GB minimum",
            "docker": "required"
        },
        "included_files": [
            "install.sh - 主安装脚本",
            "deploy.sh - 管理脚本",
            "docker-compose.yml - 服务编排",
            "Dockerfile - 容器定义",
            ".env.simple - 环境配置模板",
            "README_ONE_CLICK_DEPLOY.md - 完整文档",
            "QUICK_START.md - 快速指南",
            "verify_installation.sh - 验证脚本",
            "project/ - 项目源代码",
            "docs/ - 文档目录"
        ],
        "default_credentials": {
            "web_interface": {
                "url": "http://localhost:3000",
                "username": "admin",
                "password": "admin123"
            },
            "api": {
                "base_url": "http://localhost:8000",
                "docs_url": "http://localhost:8000/docs",
                "health_check": "http://localhost:8000/health"
            }
        },
        "api_keys_required": [
            {
                "service": "DeepSeek",
                "purpose": "文案优化和语义仿写",
                "required": True,
                "placeholder": "yourapikey"
            },
            {
                "service": "百度智能云",
                "purpose": "语音合成(TTS)",
                "required": True,
                "placeholder": "yourapikey"
            },
            {
                "service": "HeyGen",
                "purpose": "数字人视频生成",
                "required": False,
                "placeholder": "yourapikey"
            }
        ],
        "installation_steps": [
            "1. 运行 install.sh 安装脚本",
            "2. 编辑 /opt/koubo-ai/.env 配置API密钥",
            "3. 重启服务: docker-compose restart",
            "4. 访问 http://localhost:3000 开始使用"
        ],
        "support": {
            "documentation": "README_ONE_CLICK_DEPLOY.md",
            "quick_start": "QUICK_START.md",
            "verification": "verify_installation.sh",
            "uninstall": "/opt/koubo-ai/uninstall.sh"
        }
    }
    
    info_file = package_dir / "PACKAGE_INFO.json"
    with open(info_file, "w", encoding="utf-8") as f:
        json.dump(package_info, f, indent=2, ensure_ascii=False)
    
    print(f"  ✅ 创建包信息文件: PACKAGE_INFO.json")
    
    return info_file

def create_tarball(package_dir):
    """创建压缩包"""
    print("\n🗜️  创建部署包压缩文件...")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    tarball_name = f"koubo-ai-one-click-deploy-{timestamp}.tar.gz"
    tarball_path = Path("/workspace") / tarball_name
    
    # 创建tar.gz压缩包
    with tarfile.open(tarball_path, "w:gz") as tar:
        tar.add(package_dir, arcname="koubo-ai-deploy")
    
    # 获取文件大小
    file_size = tarball_path.stat().st_size / (1024 * 1024)  # MB
    
    print(f"  ✅ 创建压缩包: {tarball_name}")
    print(f"  📊 文件大小: {file_size:.2f} MB")
    
    return tarball_path

def create_installer_readme():
    """创建安装器README"""
    print("\n📖 创建安装器说明...")
    
    readme_content = """# AI口播智能体 - 一键部署包

## 🎯 这是什么？

这是一个**真正的一键安装、开箱即用**的AI口播智能体部署包。您不需要懂Docker、不需要懂Python、不需要懂任何复杂配置，只需要：

1. ✅ 下载这个包
2. ✅ 运行一个命令
3. ✅ 系统自动安装并运行

## 📦 包内包含什么？

```
koubo-ai-deploy/
├── install.sh                    # 🚀 主安装脚本（运行这个！）
├── deploy.sh                     # 🛠️  管理脚本
├── docker-compose.yml            # 🐳 Docker编排配置
├── Dockerfile                    # 📦 容器定义
├── .env.simple                   # ⚙️  环境配置模板
├── README_ONE_CLICK_DEPLOY.md    # 📚 完整文档（本文件）
├── QUICK_START.md                # ⚡ 3分钟快速指南
├── verify_installation.sh        # ✅ 验证脚本
├── PACKAGE_INFO.json            # 📋 包信息
└── project/                      # 💻 项目源代码
    ├── src/                     # 🐍 Python后端
    ├── frontend/                # 🎨 Vue前端
    └── config/                  # ⚙️  配置文件
```

## 🚀 如何安装？

### 最简单的方式（一条命令）：
```bash
# 下载并安装
curl -sL https://example.com/install.sh | sudo bash
```

### 本地安装（三步）：
```bash
# 1. 解压
tar -zxvf koubo-ai-deploy.tar.gz

# 2. 进入目录
cd koubo-ai-deploy

# 3. 安装
sudo bash install.sh
```

## ⏱️ 安装需要多久？

- **网络良好**: 5-10分钟
- **首次安装**: 包含下载Docker和依赖
- **后续启动**: 几秒钟

## 💻 系统要求

- **任何现代Linux系统** (Ubuntu, Debian, CentOS等)
- **2GB内存** (推荐4GB)
- **5GB磁盘空间**
- **能访问互联网** (下载依赖和API调用)

## 🔧 安装后做什么？

1. **配置API密钥** (必须)
   ```bash
   nano /opt/koubo-ai/.env
   # 将 yourapikey 替换为您的真实密钥
   ```

2. **重启服务**
   ```bash
   cd /opt/koubo-ai
   docker-compose restart
   ```

3. **开始使用**
   - 打开浏览器: http://localhost:3000
   - 用户名: admin
   - 密码: admin123

## 🛠️ 管理命令

安装后可以使用这些简单命令：

```bash
# 启动服务
koubo-start

# 停止服务  
koubo-stop

# 查看状态
koubo-status

# 查看日志
koubo-logs
```

## ❓ 常见问题

### Q: 安装失败怎么办？
A: 运行验证脚本查看问题：
```bash
./verify_installation.sh
```

### Q: 如何卸载？
A: 使用卸载脚本：
```bash
cd /opt/koubo-ai
./uninstall.sh
```

### Q: 端口冲突怎么办？
A: 修改 `/opt/koubo-ai/docker-compose.yml` 中的端口号。

## 📞 需要帮助？

1. 查看完整文档: `README_ONE_CLICK_DEPLOY.md`
2. 运行验证脚本: `./verify_installation.sh`
3. 查看日志: `koubo-logs`

## 🎉 开始吧！

这个包已经为开箱即用优化到极致。下载、解压、运行 `install.sh`，10分钟内您就能拥有一个功能完整的AI口播智能体系统。

**无需专业知识，无需复杂配置，真正的傻瓜式部署！**

---

**版本**: 2.0.0  
**发布日期**: 2026-05-09  
**设计理念**: 最简单、最稳定、最易用  
**承诺**: 真正的开箱即用体验
"""

    readme_file = Path("/workspace/koubo-ai-deploy") / "README.md"
    with open(readme_file, "w", encoding="utf-8") as f:
        f.write(readme_content)
    
    print(f"  ✅ 创建安装器README: README.md")
    
    return readme_file

def main():
    """主函数"""
    print("=" * 60)
    print("🤖 AI口播智能体 - 一键部署包创建工具")
    print("=" * 60)
    
    try:
        # 创建部署包
        package_dir = create_package_structure()
        copy_essential_files(package_dir)
        copy_project_structure(package_dir)
        
        # 创建辅助文件
        create_simplified_env()
        create_quick_start_guide(package_dir)
        create_verification_script(package_dir)
        create_package_info(package_dir)
        create_installer_readme()
        
        # 创建压缩包
        tarball_path = create_tarball(package_dir)
        
        print("\n" + "=" * 60)
        print("🎉 部署包创建完成！")
        print("=" * 60)
        
        # 显示总结信息
        print("\n📦 生成的部署包:")
        print(f"  文件: {tarball_path.name}")
        print(f"  大小: {tarball_path.stat().st_size / (1024*1024):.2f} MB")
        print(f"  位置: {tarball_path}")
        
        print("\n📁 包内包含:")
        print("  ✅ install.sh - 主安装脚本")
        print("  ✅ deploy.sh - 管理脚本")
        print("  ✅ docker-compose.yml - 服务编排")
        print("  ✅ .env.simple - 环境配置模板")
        print("  ✅ README*.md - 完整文档")
        print("  ✅ verify_installation.sh - 验证脚本")
        print("  ✅ project/ - 完整项目代码")
        
        print("\n🚀 使用方式:")
        print("  1. tar -zxvf koubo-ai-one-click-deploy-*.tar.gz")
        print("  2. cd koubo-ai-deploy")
        print("  3. sudo bash install.sh")
        
        print("\n⚙️  安装后配置:")
        print("  1. 编辑 /opt/koubo-ai/.env 替换API密钥")
        print("  2. docker-compose restart")
        print("  3. 访问 http://localhost:3000")
        
        print("\n📞 支持文档:")
        print("  📚 README_ONE_CLICK_DEPLOY.md - 完整指南")
        print("  ⚡ QUICK_START.md - 快速开始")
        print("  ✅ verify_installation.sh - 系统验证")
        
        print("\n" + "=" * 60)
        print("✅ 傻瓜式部署包创建完成！")
        print("=" * 60)
        
        return 0
        
    except Exception as e:
        print(f"\n❌ 创建部署包时出错: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())