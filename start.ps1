# TikTok 视频生成工具 - 启动脚本
# Windows PowerShell

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  TikTok 视频生成工具 - 启动脚本" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# 检查Docker是否安装
Write-Host "[1/5] 检查 Docker 环境..." -ForegroundColor Yellow
if (!(Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Docker 未安装！请先安装 Docker Desktop" -ForegroundColor Red
    Write-Host "下载地址: https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
    exit 1
}
Write-Host "✅ Docker 已安装" -ForegroundColor Green

# 检查Docker是否运行
Write-Host "`n[2/5] 检查 Docker 运行状态..." -ForegroundColor Yellow
$dockerRunning = $false
try {
    docker ps *>$null
    if ($LASTEXITCODE -eq 0) {
        $dockerRunning = $true
    }
} catch {}

if (-not $dockerRunning) {
    Write-Host "⚠️  Docker Desktop 未运行" -ForegroundColor Yellow
    Write-Host "请启动 Docker Desktop 并等待其完全启动（图标变为绿色）" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "启动后请重新运行此脚本：" -ForegroundColor Cyan
    Write-Host "  .\start.ps1" -ForegroundColor White
    
    # 尝试启动 Docker Desktop
    Write-Host "`n是否尝试自动启动 Docker Desktop？(Y/N): " -ForegroundColor Yellow -NoNewline
    $response = Read-Host
    if ($response -eq 'Y' -or $response -eq 'y') {
        Write-Host "正在启动 Docker Desktop..." -ForegroundColor Yellow
        Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
        Write-Host "请等待 Docker Desktop 启动完成后重新运行此脚本" -ForegroundColor Yellow
    }
    exit 1
}
Write-Host "✅ Docker 正在运行" -ForegroundColor Green

# 检查.env文件
Write-Host "`n[3/5] 检查环境配置..." -ForegroundColor Yellow
if (!(Test-Path ".env")) {
    Write-Host "⚠️  未找到 .env 文件，正在创建..." -ForegroundColor Yellow
    Copy-Item "env.example" ".env"
    Write-Host "✅ 已创建 .env 文件" -ForegroundColor Green
    Write-Host ""
    Write-Host "⚠️  重要提示：" -ForegroundColor Red
    Write-Host "请编辑 .env 文件，配置以下API密钥才能使用AI功能：" -ForegroundColor Yellow
    Write-Host "  - SUPABASE_URL 和密钥" -ForegroundColor White
    Write-Host "  - OPENAI_API_KEY 或 Google Cloud 配置" -ForegroundColor White
    Write-Host "  - AWS S3 或阿里云 OSS 配置" -ForegroundColor White
    Write-Host ""
    Write-Host "详细配置指南请查看：QUICK_START.md" -ForegroundColor Cyan
    Write-Host ""
} else {
    Write-Host "✅ .env 文件已存在" -ForegroundColor Green
}

# 询问是否继续
Write-Host "`n[4/5] 准备启动服务..." -ForegroundColor Yellow
Write-Host "即将启动以下服务：" -ForegroundColor White
Write-Host "  - Redis (任务队列)" -ForegroundColor White
Write-Host "  - Backend (FastAPI)" -ForegroundColor White
Write-Host "  - Celery Worker (AI处理)" -ForegroundColor White
Write-Host "  - Frontend (React)" -ForegroundColor White
Write-Host ""
Write-Host "继续启动？(Y/N): " -ForegroundColor Yellow -NoNewline
$response = Read-Host
if ($response -ne 'Y' -and $response -ne 'y') {
    Write-Host "已取消启动" -ForegroundColor Yellow
    exit 0
}

# 启动服务
Write-Host "`n[5/5] 启动 Docker 服务..." -ForegroundColor Yellow
Write-Host "执行: docker-compose up -d" -ForegroundColor Gray
docker-compose up -d

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "=====================================" -ForegroundColor Green
    Write-Host "  ✅ 服务启动成功！" -ForegroundColor Green
    Write-Host "=====================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "🌐 访问地址：" -ForegroundColor Cyan
    Write-Host "  前端界面:  http://localhost:5173" -ForegroundColor White
    Write-Host "  API文档:   http://localhost:8000/docs" -ForegroundColor White
    Write-Host "  任务监控:  http://localhost:5555" -ForegroundColor White
    Write-Host ""
    Write-Host "📊 查看日志：" -ForegroundColor Cyan
    Write-Host "  docker-compose logs -f" -ForegroundColor White
    Write-Host ""
    Write-Host "🛑 停止服务：" -ForegroundColor Cyan
    Write-Host "  docker-compose down" -ForegroundColor White
    Write-Host ""
    Write-Host "📚 更多帮助请查看：" -ForegroundColor Cyan
    Write-Host "  - QUICK_START.md (快速启动指南)" -ForegroundColor White
    Write-Host "  - DEPLOYMENT_GUIDE.md (详细部署文档)" -ForegroundColor White
    Write-Host "  - DEPLOYMENT_STATUS.md (当前部署状态)" -ForegroundColor White
    Write-Host ""
    
    # 等待几秒让服务启动
    Write-Host "正在等待服务完全启动..." -ForegroundColor Yellow
    Start-Sleep -Seconds 5
    
    # 检查健康状态
    Write-Host "`n检查服务健康状态..." -ForegroundColor Yellow
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing -TimeoutSec 5
        if ($response.StatusCode -eq 200) {
            Write-Host "✅ 后端 API 健康" -ForegroundColor Green
        }
    } catch {
        Write-Host "⚠️  后端 API 尚未就绪，请稍等片刻" -ForegroundColor Yellow
    }
    
    Write-Host "`n💡 提示：首次启动可能需要几分钟下载Docker镜像" -ForegroundColor Cyan
    Write-Host "如果服务无法访问，请等待片刻后刷新页面" -ForegroundColor Cyan
    
} else {
    Write-Host ""
    Write-Host "❌ 服务启动失败！" -ForegroundColor Red
    Write-Host ""
    Write-Host "请检查：" -ForegroundColor Yellow
    Write-Host "  1. Docker Desktop 是否正常运行" -ForegroundColor White
    Write-Host "  2. 端口 5173, 8000, 5555, 6379 是否被占用" -ForegroundColor White
    Write-Host "  3. 查看错误日志: docker-compose logs" -ForegroundColor White
    Write-Host ""
    Write-Host "详细故障排查请查看: DEPLOYMENT_GUIDE.md" -ForegroundColor Cyan
}

Write-Host ""

