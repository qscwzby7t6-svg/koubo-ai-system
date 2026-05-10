# 智能体商业系统一键安装指南

## 🚀 5分钟快速部署

### 方案一：Docker部署（推荐）

```bash
# 1. 下载Docker镜像
docker pull your-repo/koubo-ai:latest

# 2. 运行容器
docker run -d \
  --name koubo-ai \
  -p 8000:8000 \
  -v $(pwd)/outputs:/app/outputs \
  -v $(pwd)/config:/app/config \
  -e OPENAI_API_KEY=your_openai_key \
  -e DEEPSEEK_API_KEY=your_deepseek_key \
  your-repo/koubo-ai:latest

# 3. 验证安装
curl http://localhost:8000/health
```

### 方案二：一键脚本安装

```bash
# 下载安装脚本
curl -fsSL https://raw.githubusercontent.com/your-repo/koubo-ai/main/setup.sh -o setup.sh

# 运行安装
chmod +x setup.sh
./setup.sh

# 配置环境变量
export OPENAI_API_KEY="your_openai_key"
export DEEPSEEK_API_KEY="your_deepseek_key"

# 启动系统
python main_commercial_hyperframes.py
```

### 方案三：手动安装

#### 1. 环境要求检查
```bash
# 检查Python版本
python --version  # 需要 Python 3.9+

# 检查Node.js版本
node --version    # 需要 Node.js 22+

# 检查FFmpeg
ffmpeg -version   # 需要 FFmpeg 4.0+
```

#### 2. 安装步骤
```bash
# 步骤1：克隆项目
git clone https://github.com/your-repo/koubo-ai.git
cd koubo-ai

# 步骤2：安装Python依赖
pip install -r requirements.txt

# 步骤3：安装Node.js依赖
cd hyperframes-integration
npm install
cd ..

# 步骤4：配置环境
cp .env.example .env
# 编辑 .env 文件，填入API密钥等配置

# 步骤5：运行测试
python test_full_system.py
```

---

## 🖥️ 不同系统安装指南

### Ubuntu/Debian
```bash
# 1. 安装系统依赖
sudo apt-get update
sudo apt-get install -y python3-pip nodejs ffmpeg git

# 2. 确保Node.js版本正确（需要22+）
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt-get install -y nodejs

# 3. 安装项目依赖
pip3 install -r requirements.txt
cd hyperframes-integration && npm install

# 4. 验证安装
node --version  # 应该显示 v22.x.x
python3 --version  # 应该显示 3.9+
```

### macOS
```bash
# 1. 安装Homebrew（如果未安装）
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2. 安装依赖
brew install python@3.11 node@22 ffmpeg git

# 3. 配置环境
echo 'export PATH="/opt/homebrew/opt/python@3.11/bin:$PATH"' >> ~/.zshrc
echo 'export PATH="/opt/homebrew/opt/node@22/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc

# 4. 安装项目依赖
pip install -r requirements.txt
cd hyperframes-integration && npm install
```

### Windows
```bash
# 1. 安装Python
# 下载Python 3.11+安装程序并勾选"Add to PATH"

# 2. 安装Node.js
# 下载Node.js 22+安装程序并安装

# 3. 安装FFmpeg
# 下载FFmpeg，解压并添加到PATH

# 4. 安装Git
# 下载Git并安装

# 5. 在PowerShell中运行
git clone https://github.com/your-repo/koubo-ai.git
cd koubo-ai
pip install -r requirements.txt
cd hyperframes-integration
npm install
cd ..

# 6. 配置环境变量
# 设置 OPENAI_API_KEY 和 DEEPSEEK_API_KEY
```

---

## ⚙️ 配置说明

### 必须配置的API密钥
```bash
# 在 .env 文件中配置
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
DOUYIN_COOKIE=your_douyin_cookie_here  # 可选，用于抖音解析
```

### 可选配置
```bash
# 性能优化配置
MAX_CONCURRENT_RENDERERS=4  # 并行渲染数
MEMORY_LIMIT_MB=4096        # 内存限制
FFMPEG_PATH=/usr/bin/ffmpeg # FFmpeg路径

# 网络代理（如果需要）
HTTP_PROXY=http://your-proxy:8080
HTTPS_PROXY=http://your-proxy:8080
```

---

## 🔍 安装验证

### 快速测试脚本
```bash
# 创建测试脚本 test_installation.py
cat > test_installation.py << 'EOF'
#!/usr/bin/env python3
import sys
import subprocess
import json

def check_command(cmd, name):
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {name}: 已安装")
            return True
        else:
            print(f"❌ {name}: 未安装")
            return False
    except:
        print(f"❌ {name}: 检查失败")
        return False

print("🔧 安装验证开始")
print("=" * 50)

# 检查Python
check_command("python --version", "Python 3.9+")

# 检查Node.js
if check_command("node --version", "Node.js 22+"):
    version_result = subprocess.run("node --version", shell=True, capture_output=True, text=True)
    version = version_result.stdout.strip()
    if "v22" in version or "v23" in version or "v24" in version:
        print(f"  版本: {version} ✅")
    else:
        print(f"  版本: {version} ❌ (需要22+)")

# 检查FFmpeg
check_command("ffmpeg -version | head -1", "FFmpeg")

# 检查npm
check_command("npm --version", "npm")

print("\n📦 检查Python包...")
try:
    import requests, numpy, moviepy, loguru
    print("✅ 核心Python包: 已安装")
except ImportError as e:
    print(f"❌ Python包缺失: {e}")

print("\n🎯 验证完成！")
EOF

# 运行测试
python test_installation.py
```

### 完整系统测试
```bash
# 运行完整测试
python test_full_system.py

# 如果测试通过，您将看到类似输出：
# ✅ 系统初始化成功
# ✅ 技能系统正常
# ✅ 模板创建成功
```

---

## 🚨 故障排除

### 常见问题解决

#### 问题1: Node.js版本过低
```bash
# 使用nvm管理Node.js版本
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
source ~/.bashrc
nvm install 22
nvm use 22

# 验证
node --version  # 应该显示 v22.x.x
```

#### 问题2: Python包安装失败
```bash
# 升级pip
pip install --upgrade pip

# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或使用conda
conda create -n koubo-ai python=3.11
conda activate koubo-ai
pip install -r requirements.txt
```

#### 问题3: npm安装失败
```bash
# 清理npm缓存
cd hyperframes-integration
rm -rf node_modules package-lock.json
npm cache clean --force

# 使用淘宝镜像
npm config set registry https://registry.npmmirror.com
npm install

# 或使用pnpm
npm install -g pnpm
pnpm install
```

#### 问题4: FFmpeg缺失
```bash
# Ubuntu
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg

# Windows
# 1. 下载FFmpeg: https://ffmpeg.org/download.html
# 2. 解压到 C:\ffmpeg
# 3. 添加到PATH: C:\ffmpeg\bin
```

---

## 📊 性能优化建议

### 硬件建议
- **CPU**: 4核以上（推荐8核）
- **内存**: 8GB以上（推荐16GB）
- **存储**: SSD硬盘，至少50GB可用空间
- **GPU**: NVIDIA GPU (可选，用于加速渲染)

### 软件优化
```bash
# 调整系统限制（Linux）
sudo sysctl -w fs.file-max=100000
sudo sysctl -w vm.max_map_count=262144

# 调整Node.js内存限制
export NODE_OPTIONS="--max-old-space-size=4096"

# 启用缓存
export CACHE_ENABLED=true
export CACHE_TTL=3600
```

---

## 🐳 Docker高级配置

### 使用Docker Compose
```yaml
# docker-compose.yml
version: '3.8'
services:
  koubo-ai:
    image: your-repo/koubo-ai:latest
    container_name: koubo-ai
    ports:
      - "8000:8000"
    volumes:
      - ./outputs:/app/outputs
      - ./config:/app/config
      - ./logs:/app/logs
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - DEEPSEEK_API_KEY=${DEEPSEEK_API_KEY}
      - NODE_OPTIONS=--max-old-space-size=4096
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
```

### 构建自定义镜像
```dockerfile
# 自定义Dockerfile
FROM node:22-alpine AS hyperframes-builder
WORKDIR /app/hyperframes
COPY hyperframes-integration/ .
RUN npm ci --only=production

FROM python:3.11-slim
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# 复制HyperFrames
COPY --from=hyperframes-builder /app/hyperframes /app/hyperframes

# 复制Python项目
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# 设置环境变量
ENV HYPERFRAMES_PATH=/app/hyperframes
ENV PYTHONPATH=/app

# 启动命令
CMD ["python", "main_commercial_hyperframes.py"]
```

---

## 🔄 更新和维护

### 更新系统
```bash
# 方法1: Git更新
git pull origin main
pip install -r requirements.txt
cd hyperframes-integration && npm install

# 方法2: Docker更新
docker-compose pull
docker-compose up -d

# 方法3: 重新安装
./setup.sh --update
```

### 备份配置
```bash
# 备份重要文件
BACKUP_DIR="backup_$(date +%Y%m%d_%H%M%S)"
mkdir $BACKUP_DIR
cp -r config $BACKUP_DIR/
cp .env $BACKUP_DIR/
cp -r outputs/logs $BACKUP_DIR/

# 创建压缩包
tar -czf $BACKUP_DIR.tar.gz $BACKUP_DIR
```

---

## 📞 获取帮助

### 在线资源
- **GitHub Issues**: https://github.com/your-repo/koubo-ai/issues
- **文档网站**: https://docs.koubo-ai.com
- **社区论坛**: https://community.koubo-ai.com
- **Discord频道**: https://discord.gg/koubo-ai

### 紧急联系方式
```bash
# 查看当前日志
tail -f outputs/hyperframes/logs/system_*.log

# 运行诊断工具
python -m src.diagnostics.system_check

# 重置系统（谨慎使用）
./setup.sh --reset
```

---

## 🎯 下一步

### 完成安装后
1. **运行测试**: `python test_full_system.py`
2. **查看文档**: 阅读 `OPERATION_MANUAL.md`
3. **尝试示例**: 运行 `python examples/douyin_workflow.py`
4. **配置API密钥**: 编辑 `.env` 文件
5. **启动服务**: `python main_commercial_hyperframes.py`

### 生产部署检查清单
- [ ] 配置了所有必要的API密钥
- [ ] 设置了合适的系统限制
- [ ] 配置了日志和监控
- [ ] 设置了定期备份
- [ ] 测试了完整工作流程
- [ ] 验证了性能表现

---

**安装完成！现在您可以开始使用智能体商业系统了。🎉**

如果有任何问题，请查看故障排除部分或联系技术支持。