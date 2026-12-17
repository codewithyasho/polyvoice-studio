$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendDir = Join-Path $Root "repos\voicebox"
$Py = Join-Path $BackendDir "backend\venv\Scripts\python.exe"

Write-Host "Starting Native Voicebox Server on http://127.0.0.1:17493 ..." -ForegroundColor Cyan
Start-Process "http://127.0.0.1:17493"
Set-Location $BackendDir
& $Py -m uvicorn backend.main:app --host 127.0.0.1 --port 17493
