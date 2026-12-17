$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Py = Join-Path $Root "repos\voicebox\backend\venv\Scripts\python.exe"

if (-not (Test-Path $Py)) {
    Write-Error "Python virtual environment not found at $Py"
    exit 1
}

Write-Host "Starting PolyVoice Studio on http://127.0.0.1:7860 ..." -ForegroundColor Cyan
Start-Process "http://127.0.0.1:7860"
Set-Location $Root
& $Py -m uvicorn studio.backend.main:app --host 127.0.0.1 --port 7860
