Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

$backendJob = Start-Job -ScriptBlock {
    cd C:\Docs\New_Cameron\server
    C:\Users\dubes\AppData\Local\Programs\Python\Python313\python.exe -c "import uvicorn; uvicorn.run('app:app', host='0.0.0.0', port=8000, reload=False)"
} -Name "Backend"

$frontendJob = Start-Job -ScriptBlock {
    cd C:\Docs\New_Cameron\dashboard
    npm run dev
} -Name "Frontend"

Write-Host "Backend Job ID: $($backendJob.Id)"
Write-Host "Frontend Job ID: $($frontendJob.Id)"

Start-Sleep -Seconds 5

Get-Job | Select-Object Name, State