# Odin's Cameron Restart Script
Write-Host "♻️  Shutting down Cameron services..." -ForegroundColor Yellow

try {
    $pid8000 = (Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue).OwningProcess
    if ($pid8000) { Stop-Process -Id $pid8000 -Force }
} catch {}

Write-Host "🕯️  Executing Startup Rituals..." -ForegroundColor Cyan
python start_cameron.py

Write-Host "🚀 Launching FastAPI Backend & Autonomous Heartbeat..." -ForegroundColor Green
# Launching with reload enabled for development efficiency
uvicorn server.app:app --host 0.0.0.0 --port 8000 --reload