# Odin's Cameron Restart Script
Write-Host "♻️  Shutting down Cameron services..." -ForegroundColor Yellow

try {
    $port = $env:CAMERON_PORT
    if (-not $port) { $port = 8000 }
    $processId = (Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue).OwningProcess
    if ($processId) { Stop-Process -Id $processId -Force }
} catch {}

Write-Host "🕯️  Executing Startup Rituals..." -ForegroundColor Cyan
python start_cameron.py

Write-Host "🚀 Launching FastAPI Backend & Autonomous Heartbeat..." -ForegroundColor Green
# Launching with reload enabled for development efficiency
uvicorn server.app:app --host 0.0.0.0 --port $port --reload
