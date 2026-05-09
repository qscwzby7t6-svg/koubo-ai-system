# =============================================================================
# AI口播智能体 - Windows PowerShell安装脚本
# 版本: 2.1.0
# 要求: Windows 10/11 (64位), PowerShell 5.1+
# 
# 更新日志：
# v2.1.0 (2025-05-09)
#   - 新增：输入长度保护，防止API 400错误
#   - 新增：自动截断超长文本功能
#   - 优化：LLM客户端错误处理更详细
#   - 修复：解决"input length too long"问题
# 
# v2.0.0 (2025-05-08)
#   - 初始商业版本发布
#   - 支持DeepSeek/Baidu/HeyGen多API
#   - 完整的商业系统功能
# =============================================================================

# 设置执行策略
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force

# 颜色定义
$host.UI.RawUI.ForegroundColor = "Green"
Clear-Host

# 显示标题
Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════════╗"
Write-Host "║               AI口播智能体 Windows安装程序                  ║"
Write-Host "║                  PowerShell版本                            ║"
Write-Host "╚════════════════════════════════════════════════════════════╝"
Write-Host ""

# 检查管理员权限
function Check-Admin {
    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

if (-not (Check-Admin)) {
    Write-Host "[错误] 请使用管理员权限运行此脚本！" -ForegroundColor Red
    Write-Host "右键点击 install-windows.ps1，选择'以管理员身份运行'"
    Write-Host "或者：Start-Process PowerShell -Verb RunAs -ArgumentList '-File', 'install-windows.ps1'"
    Read-Host "按回车退出"
    exit 1
}

# 日志函数
function Log-Info { Write-Host "[信息] $($args[0])" -ForegroundColor Cyan }
function Log-Success { Write-Host "[成功] $($args[0])" -ForegroundColor Green }
function Log-Warning { Write-Host "[警告] $($args[0])" -ForegroundColor Yellow }
function Log-Error { Write-Host "[错误] $($args[0])" -ForegroundColor Red }
function Log-Step { Write-Host "[步骤] $($args[0])" -ForegroundColor Magenta }

# 步骤1：检查系统环境
Log-Step "1. 检查系统环境..."

$osInfo = Get-CimInstance Win32_OperatingSystem
$osName = $osInfo.Caption
$osVersion = $osInfo.Version
$totalMemory = [math]::Round($osInfo.TotalVisibleMemorySize / 1MB, 1)

Log-Info "操作系统: $osName ($osVersion)"
Log-Info "系统内存: ${totalMemory}GB"

if ($totalMemory -lt 8) {
    Log-Warning "内存低于8GB，建议升级内存以获得更好体验"
}

# 步骤2：检查并安装Docker
Log-Step "2. 检查并安装Docker..."

$dockerInstalled = $false
try {
    $dockerVersion = docker --version 2>$null
    if ($dockerVersion) {
        Log-Success "Docker已安装: $dockerVersion"
        $dockerInstalled = $true
    }
} catch {
    $dockerInstalled = $false
}

if (-not $dockerInstalled) {
    Log-Info "Docker未安装，开始安装Docker Desktop..."
    
    $installDocker = Read-Host "是否安装Docker Desktop? (Y/N)"
    if ($installDocker -notmatch "^[Yy]") {
        Log-Error "Docker是必需组件，安装已取消"
        Read-Host "按回车退出"
        exit 1
    }
    
    # 下载Docker Desktop
    $dockerUrl = "https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe"
    $dockerInstaller = "$env:TEMP\DockerDesktopInstaller.exe"
    
    Log-Info "正在下载Docker Desktop..."
    try {
        Invoke-WebRequest -Uri $dockerUrl -OutFile $dockerInstaller -UseBasicParsing
    } catch {
        Log-Error "下载失败: $_"
        Log-Info "请手动下载: https://www.docker.com/products/docker-desktop/"
        Read-Host "按回车退出"
        exit 1
    }
    
    Log-Info "正在安装Docker Desktop..."
    Log-Info "请按照安装向导完成安装，安装后需要重启系统"
    
    Start-Process -FilePath $dockerInstaller -Wait
    
    Log-Success "Docker Desktop安装完成！"
    Log-Info "请重启系统后重新运行此安装脚本"
    Read-Host "按回车退出"
    exit 0
}

# 步骤3：检查Docker服务状态
Log-Step "3. 检查Docker服务状态..."

try {
    docker info 2>$null >$null
    Log-Success "Docker服务运行正常"
} catch {
    Log-Error "Docker服务未运行"
    Log-Info "尝试启动Docker Desktop..."
    
    $dockerPath = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    if (Test-Path $dockerPath) {
        Start-Process -FilePath $dockerPath
        Start-Sleep -Seconds 30
        
        # 再次检查
        try {
            docker info 2>$null >$null
            Log-Success "Docker服务已启动"
        } catch {
            Log-Error "无法启动Docker服务，请手动启动Docker Desktop"
            Read-Host "按回车退出"
            exit 1
        }
    } else {
        Log-Error "找不到Docker Desktop，请检查安装"
        Read-Host "按回车退出"
        exit 1
    }
}

# 步骤4：准备项目目录
Log-Step "4. 准备项目目录..."

$projectDir = "$env:USERPROFILE\koubo-ai"
if (-not (Test-Path $projectDir)) {
    New-Item -ItemType Directory -Path $projectDir -Force | Out-Null
    Log-Info "创建项目目录: $projectDir"
} else {
    Log-Warning "项目目录已存在: $projectDir"
    $overwrite = Read-Host "是否覆盖现有目录? (Y/N)"
    if ($overwrite -match "^[Yy]") {
        Remove-Item -Path $projectDir -Recurse -Force -ErrorAction SilentlyContinue
        New-Item -ItemType Directory -Path $projectDir -Force | Out-Null
        Log-Info "已覆盖项目目录"
    }
}

Set-Location $projectDir

# 步骤5：下载项目文件
Log-Step "5. 下载AI口播智能体项目..."

Log-Info "正在从GitHub下载项目..."
$repoUrl = "https://github.com/your-repo/koubo-ai/archive/main.zip"
$zipFile = "$projectDir\koubo-ai.zip"

try {
    Invoke-WebRequest -Uri $repoUrl -OutFile $zipFile -UseBasicParsing
    Log-Success "下载完成"
} catch {
    Log-Error "下载失败: $_"
    Log-Info "请检查网络连接"
    Read-Host "按回车退出"
    exit 1
}

# 解压文件
Log-Info "正在解压文件..."
try {
    Expand-Archive -Path $zipFile -DestinationPath $projectDir -Force
    Remove-Item -Path $zipFile -Force
    Log-Success "解压完成"
} catch {
    Log-Error "解压失败: $_"
    Read-Host "按回车退出"
    exit 1
}

# 进入项目目录
$projectSubDir = "$projectDir\koubo-ai-main"
if (Test-Path $projectSubDir) {
    Set-Location $projectSubDir
} else {
    Log-Error "项目目录结构不正确"
    Read-Host "按回车退出"
    exit 1
}

# 步骤6：配置环境变量
Log-Step "6. 配置环境变量..."

$envFile = ".env"
$envExample = ".env.example"

if (-not (Test-Path $envFile)) {
    if (Test-Path $envExample) {
        Copy-Item -Path $envExample -Destination $envFile
        Log-Info "已从示例文件创建配置文件"
    } else {
        # 创建默认配置文件
        @"
# AI口播智能体 - Windows环境配置
# 安装后请将 yourapikey 替换为您的真实API密钥

# ========== 必需API密钥 ==========
DEEPSEEK_API_KEY=yourapikey
BAIDU_API_KEY=yourapikey
BAIDU_SECRET_KEY=yourapikey
HEYGEN_API_KEY=yourapikey

# ========== 可选配置 ==========
LOG_LEVEL=INFO
MAX_WORKERS=2
REQUEST_TIMEOUT=30
"@ | Out-File -FilePath $envFile -Encoding UTF8
        Log-Info "已创建默认配置文件"
    }
}

Log-Info "配置文件位置: $(Resolve-Path $envFile)"
Log-Info "请将文件中的 yourapikey 替换为您的真实API密钥"
Write-Host ""

# 步骤7：构建Docker镜像
Log-Step "7. 构建Docker镜像..."

if (-not (Test-Path "Dockerfile")) {
    Log-Error "Dockerfile不存在"
    Read-Host "按回车退出"
    exit 1
}

Log-Info "开始构建镜像，这可能需要几分钟..."
try {
    docker build -t koubo-ai:latest .
    Log-Success "镜像构建成功"
} catch {
    Log-Error "镜像构建失败: $_"
    Log-Info "请检查网络连接和Docker环境"
    Read-Host "按回车退出"
    exit 1
}

# 步骤8：启动服务
Log-Step "8. 启动AI口播智能体服务..."

if (-not (Test-Path "docker-compose.yml")) {
    Log-Error "docker-compose.yml不存在"
    Read-Host "按回车退出"
    exit 1
}

Log-Info "正在启动服务..."
try {
    docker-compose down 2>$null
    docker-compose up -d
    Log-Success "服务启动成功"
} catch {
    Log-Error "服务启动失败: $_"
    Read-Host "按回车退出"
    exit 1
}

Log-Info "等待服务启动..."
Start-Sleep -Seconds 30

# 步骤9：验证安装
Log-Step "9. 验证安装..."

Log-Info "检查API服务状态..."
try {
    $healthResponse = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing -TimeoutSec 10
    $healthData = $healthResponse.Content | ConvertFrom-Json
    Log-Success "API服务健康: $($healthData.status)"
    Log-Info "版本: $($healthData.version)"
} catch {
    Log-Warning "API服务启动较慢，请稍后访问"
}

# 检查Web界面
Log-Info "检查Web界面..."
try {
    $webResponse = Invoke-WebRequest -Uri "http://localhost:3000" -UseBasicParsing -TimeoutSec 5
    Log-Success "Web界面可访问"
} catch {
    Log-Warning "Web界面启动中，请稍后访问"
}

# 步骤10：创建快捷方式
Log-Step "10. 创建快捷方式..."

$desktop = [Environment]::GetFolderPath("Desktop")

# 创建启动脚本
@"
@echo off
cd /d "$projectSubDir"
docker-compose up -d
echo AI口播智能体已启动！
echo 访问: http://localhost:3000
pause
"@ | Out-File -FilePath "$desktop\启动AI口播.bat" -Encoding ASCII

# 创建停止脚本
@"
@echo off
cd /d "$projectSubDir"
docker-compose down
echo AI口播智能体已停止
pause
"@ | Out-File -FilePath "$desktop\停止AI口播.bat" -Encoding ASCII

# 创建日志查看脚本
@"
@echo off
cd /d "$projectSubDir"
docker-compose logs -f
"@ | Out-File -FilePath "$desktop\查看AI口播日志.bat" -Encoding ASCII

Log-Info "已在桌面创建快捷方式："
Log-Info "  • 启动AI口播.bat"
Log-Info "  • 停止AI口播.bat"  
Log-Info "  • 查看AI口播日志.bat"

# 步骤11：安装完成
Log-Step "11. 安装完成！"

Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════════╗"
Write-Host "║                    安装完成！🎉                            ║"
Write-Host "╚════════════════════════════════════════════════════════════╝"
Write-Host ""

Write-Host "📱 访问地址:" -ForegroundColor Cyan
Write-Host "  Web界面:    http://localhost:3000"
Write-Host "  API文档:    http://localhost:8000/docs"
Write-Host "  健康检查:   http://localhost:8000/health"
Write-Host ""

Write-Host "🔑 默认账户:" -ForegroundColor Cyan
Write-Host "  用户名: admin"
Write-Host "  密码: admin123"
Write-Host ""

Write-Host "⚙️  配置说明:" -ForegroundColor Yellow
Write-Host "  1. 编辑文件: $projectSubDir\.env"
Write-Host "  2. 将 yourapikey 替换为您的真实API密钥"
Write-Host "  3. 重启服务: 运行'停止AI口播.bat'再运行'启动AI口播.bat'"
Write-Host ""

Write-Host "🛠️  管理方式:" -ForegroundColor Green
Write-Host "  启动服务: 双击'启动AI口播.bat'"
Write-Host "  停止服务: 双击'停止AI口播.bat'"
Write-Host "  查看日志: 双击'查看AI口播日志.bat'"
Write-Host ""

Write-Host "📞 技术支持:" -ForegroundColor Magenta
Write-Host "  查看日志: 运行'查看AI口播日志.bat'"
Write-Host "  重启服务: 停止后重新启动"
Write-Host "  完全卸载: 删除目录 $projectDir"
Write-Host ""

Write-Host "⚠️  输入长度保护:" -ForegroundColor Yellow
Write-Host "  v2.1.0新增：系统已内置输入长度保护功能"
Write-Host "  自动处理超长文本，防止API 400错误"
Write-Host "  建议：单次输入控制在8000字符以内"
Write-Host "  超长文本会自动分段或截断处理"
Write-Host ""

# 询问是否打开浏览器
$openBrowser = Read-Host "是否现在打开Web界面? (Y/N)"
if ($openBrowser -match "^[Yy]") {
    Start-Process "http://localhost:3000"
    Log-Info "浏览器已打开，请开始使用AI口播智能体！"
}

Write-Host ""
Log-Success "安装完成！现在可以开始使用AI口播智能体了。"
Write-Host "按回车键退出..."
Read-Host