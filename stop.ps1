# TikTok 视频生成工具 - 停止脚本
# Windows PowerShell

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  停止 TikTok 视频生成工具" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "正在停止所有服务..." -ForegroundColor Yellow
docker-compose down

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ 所有服务已停止" -ForegroundColor Green
    Write-Host ""
    Write-Host "要重新启动，请运行：" -ForegroundColor Cyan
    Write-Host "  .\start.ps1" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host ""
    Write-Host "❌ 停止服务时出错" -ForegroundColor Red
    Write-Host ""
}

