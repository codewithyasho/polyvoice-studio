$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Exe = Join-Path $Root "PolyVoice Studio.exe"
$Py = Join-Path $Root "repos\voicebox\backend\venv\Scripts\python.exe"
$AppScript = Join-Path $Root "studio\desktop\desktop_app.py"

if (Test-Path $Exe) {
    Write-Host "Launching PolyVoice Studio.exe..." -ForegroundColor Cyan
    Start-Process -FilePath $Exe -WorkingDirectory $Root
} else {
    Write-Host "Launching PolyVoice Studio Desktop App..." -ForegroundColor Cyan
    Start-Process -FilePath $Py -ArgumentList "`"$AppScript`"" -WorkingDirectory $Root -WindowStyle Hidden
}
