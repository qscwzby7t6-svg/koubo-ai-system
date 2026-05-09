@echo off
REM =============================================================================
REM AI口播智能体 - Windows一键安装脚本
REM 版本: 2.1.0
REM 要求: Windows 10/11 (64位), 8GB内存以上
REM 
REM 更新日志：
REM v2.1.0 (2025-05-09)
REM   - 新增：输入长度保护，防止API 400错误
REM   - 新增：自动截断超长文本功能
REM   - 优化：LLM客户端错误处理更详细
REM   - 修复：解决"input length too long"问题
REM 
REM v2.0.0 (2025-05-08)
REM   - 初始商业版本发布
REM   - 支持DeepSeek/Baidu/HeyGen多API
REM   - 完整的商业系统功能
REM =============================================================================

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║               AI口播智能体 Windows安装程序                  ║
echo ║                 一键安装 - 开箱即用                         ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

REM 检查管理员权限
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [错误] 请使用管理员权限运行此脚本！
    echo 右键点击 install-windows.bat，选择"以管理员身份运行"
    pause
    exit /b 1
)

REM 设置颜色
if "%PROCESSOR_ARCHITECTURE%"=="AMD64" (
    powershell -Command "& {$Host.UI.RawUI.BackgroundColor='Black';$Host.UI.RawUI.ForegroundColor='Green';Clear-Host}"
)

echo [步骤1] 检查系统环境...
echo.

REM 检查Windows版本
ver | findstr /i "10.0 11.0" >nul
if %errorLevel% neq 0 (
    echo [警告] 建议使用Windows 10/11系统
    echo.
)

REM 检查内存
wmic OS get TotalVisibleMemorySize | findstr /v "TotalVisibleMemorySize" > temp_mem.txt
set /p totalmem=<temp_mem.txt
del temp_mem.txt
set /a memGB=%totalmem%/1048576

if %memGB% LSS 8 (
    echo [警告] 检测到内存: %memGB%GB (建议至少8GB)
) else (
    echo [信息] 系统内存: %memGB%GB
)

echo.
echo [步骤2] 检查Docker环境...
echo.

REM 检查Docker是否安装
where docker >nul 2>&1
if %errorLevel% equ 0 (
    docker --version
    echo [信息] Docker已安装
    goto :check_docker_running
) else (
    echo [信息] Docker未安装，准备安装Docker Desktop...
)

REM 询问是否安装Docker
echo.
set /p install_docker="是否安装Docker Desktop? (Y/N): "
if /i "%install_docker%" neq "Y" (
    echo [错误] Docker是必需组件，安装已取消
    pause
    exit /b 1
)

echo [信息] 正在下载Docker Desktop安装程序...
echo.

REM 下载Docker Desktop（需要网络）
powershell -Command "& {Invoke-WebRequest -Uri 'https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe' -OutFile 'DockerDesktopInstaller.exe'}"

if not exist "DockerDesktopInstaller.exe" (
    echo [错误] Docker下载失败，请手动下载：
    echo https://www.docker.com/products/docker-desktop/
    pause
    exit /b 1
)

echo [信息] 正在安装Docker Desktop...
echo 请按照Docker安装向导完成安装...
echo 安装完成后需要重启系统，请保存好您的工作。
echo.

start /wait DockerDesktopInstaller.exe

echo [信息] Docker Desktop安装完成！
echo 请重启系统后重新运行此安装脚本。
pause
exit /b 0

:check_docker_running
echo.
echo [步骤3] 检查Docker服务状态...

REM 检查Docker是否运行
docker info >nul 2>&1
if %errorLevel% neq 0 (
    echo [错误] Docker服务未运行
    echo 请确保Docker Desktop已启动
    echo.
    
    REM 尝试启动Docker
    echo [信息] 尝试启动Docker服务...
    start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    timeout /t 30 /nobreak >nul
    
    REM 再次检查
    docker info >nul 2>&1
    if %errorLevel% neq 0 (
        echo [错误] 无法启动Docker服务，请手动启动Docker Desktop
        pause
        exit /b 1
    )
)

echo [信息] Docker服务运行正常
echo.

echo [步骤4] 下载AI口播智能体项目...
echo.

REM 创建项目目录
set PROJECT_DIR=%USERPROFILE%\koubo-ai
if not exist "%PROJECT_DIR%" mkdir "%PROJECT_DIR%"
cd /d "%PROJECT_DIR%"

echo [信息] 项目目录: %PROJECT_DIR%
echo.

REM 下载部署文件
echo [信息] 正在下载项目文件...
powershell -Command "& {
    $url = 'https://github.com/your-repo/koubo-ai/archive/main.zip'
    $output = 'koubo-ai.zip'
    
    if (Test-Path $output) { Remove-Item $output }
    
    try {
        Invoke-WebRequest -Uri $url -OutFile $output
        Write-Host '[信息] 下载完成'
    } catch {
        Write-Host '[错误] 下载失败: ' $_.Exception.Message
        exit 1
    }
    
    # 解压
    Expand-Archive -Path $output -DestinationPath . -Force
    Remove-Item $output
}"

if %errorLevel% neq 0 (
    echo [错误] 文件下载失败，请检查网络连接
    pause
    exit /b 1
)

REM 进入项目目录
cd /d "%PROJECT_DIR%\koubo-ai-main"

echo.
echo [步骤5] 配置环境变量...
echo.

REM 检查环境文件
if not exist ".env" (
    if exist ".env.example" (
        copy ".env.example" ".env"
        echo [信息] 已创建配置文件 .env
    ) else (
        REM 创建默认环境文件
        echo # AI口播智能体 - Windows环境配置 > .env
        echo DEEPSEEK_API_KEY=yourapikey >> .env
        echo BAIDU_API_KEY=yourapikey >> .env
        echo BAIDU_SECRET_KEY=yourapikey >> .env
        echo HEYGEN_API_KEY=yourapikey >> .env
        echo LOG_LEVEL=INFO >> .env
        echo [信息] 已创建默认配置文件
    )
)

echo [提示] 请编辑 %PROJECT_DIR%\koubo-ai-main\.env 文件
echo       将 yourapikey 替换为您的真实API密钥
echo.

echo [步骤6] 构建Docker镜像...
echo.

REM 检查Dockerfile
if not exist "Dockerfile" (
    echo [错误] Dockerfile不存在
    pause
    exit /b 1
)

echo [信息] 开始构建镜像，这可能需要几分钟...
docker build -t koubo-ai:latest .

if %errorLevel% neq 0 (
    echo [错误] 镜像构建失败
    echo 请检查网络连接和Docker环境
    pause
    exit /b 1
)

echo [信息] Docker镜像构建成功！
echo.

echo [步骤7] 启动服务...
echo.

REM 检查docker-compose文件
if not exist "docker-compose.yml" (
    echo [错误] docker-compose.yml不存在
    pause
    exit /b 1
)

echo [信息] 正在启动AI口播智能体服务...
docker-compose down 2>nul
docker-compose up -d

if %errorLevel% neq 0 (
    echo [错误] 服务启动失败
    echo 请查看错误信息并重试
    pause
    exit /b 1
)

echo [信息] 等待服务启动...
timeout /t 30 /nobreak >nul

echo.
echo [步骤8] 验证安装...
echo.

REM 检查服务健康
echo [信息] 检查API服务状态...
powershell -Command "& {
    try {
        $response = Invoke-WebRequest -Uri 'http://localhost:8000/health' -TimeoutSec 5
        $data = $response.Content | ConvertFrom-Json
        Write-Host '[成功] API服务健康:' $data.status
        Write-Host '[信息] 版本:' $data.version
    } catch {
        Write-Host '[警告] API服务启动较慢，请稍后访问'
    }
}"

echo.
echo [步骤9] 创建快捷方式...
echo.

REM 创建启动脚本
echo @echo off > "%USERPROFILE%\Desktop\启动AI口播.bat"
echo cd /d "%PROJECT_DIR%\koubo-ai-main" >> "%USERPROFILE%\Desktop\启动AI口播.bat"
echo docker-compose up -d >> "%USERPROFILE%\Desktop\启动AI口播.bat"
echo echo AI口播智能体已启动！ >> "%USERPROFILE%\Desktop\启动AI口播.bat"
echo echo 访问: http://localhost:3000 >> "%USERPROFILE%\Desktop\启动AI口播.bat"
echo pause >> "%USERPROFILE%\Desktop\启动AI口播.bat"

REM 创建停止脚本
echo @echo off > "%USERPROFILE%\Desktop\停止AI口播.bat"
echo cd /d "%PROJECT_DIR%\koubo-ai-main" >> "%USERPROFILE%\Desktop\停止AI口播.bat"
echo docker-compose down >> "%USERPROFILE%\Desktop\停止AI口播.bat"
echo echo AI口播智能体已停止 >> "%USERPROFILE%\Desktop\停止AI口播.bat"
echo pause >> "%USERPROFILE%\Desktop\停止AI口播.bat"

REM 创建查看日志脚本
echo @echo off > "%USERPROFILE%\Desktop\查看AI口播日志.bat"
echo cd /d "%PROJECT_DIR%\koubo-ai-main" >> "%USERPROFILE%\Desktop\查看AI口播日志.bat"
echo docker-compose logs -f >> "%USERPROFILE%\Desktop\查看AI口播日志.bat"

echo [信息] 已在桌面创建快捷方式：
echo       启动AI口播.bat
echo       停止AI口播.bat
echo       查看AI口播日志.bat
echo.

echo [步骤10] 安装完成！
echo.

echo ╔════════════════════════════════════════════════════════════╗
echo ║                    安装完成！🎉                            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

echo 📱 访问地址:
echo     Web界面:    http://localhost:3000
echo     API文档:    http://localhost:8000/docs
echo     健康检查:   http://localhost:8000/health
echo.

echo 🔑 默认账户:
echo     用户名: admin
echo     密码: admin123
echo.

echo ⚙️  配置说明:
echo     1. 编辑文件: %PROJECT_DIR%\koubo-ai-main\.env
echo     2. 将 yourapikey 替换为您的真实API密钥
echo     3. 重启服务: 运行"停止AI口播.bat"再运行"启动AI口播.bat"
echo.

echo 🛠️  管理方式:
echo     启动服务: 双击"启动AI口播.bat"
echo     停止服务: 双击"停止AI口播.bat"
echo     查看日志: 双击"查看AI口播日志.bat"
echo.

echo 📞 技术支持:
echo     查看日志: 运行"查看AI口播日志.bat"
echo     重启服务: 停止后重新启动
echo     完全卸载: 删除目录 %PROJECT_DIR%
echo.

echo [提示] 按任意键打开Web界面...
pause >nul

REM 打开浏览器
start http://localhost:3000

echo.
echo [信息] 浏览器已打开，请开始使用AI口播智能体！
echo.

pause
exit /b 0