$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

Write-Host "=== PolyVoice Studio Setup ===" -ForegroundColor Cyan

# 1. Clone upstream repositories
New-Item -ItemType Directory -Force -Path "repos" | Out-Null
if (-not (Test-Path "repos/chatterbox")) {
    git clone --depth 1 https://github.com/resemble-ai/chatterbox.git repos/chatterbox
}
if (-not (Test-Path "repos/chatterbox-multilingual-v3")) {
    git clone --depth 1 https://huggingface.co/spaces/ResembleAI/Chatterbox-Multilingual-TTS-V3 repos/chatterbox-multilingual-v3
}
if (-not (Test-Path "repos/voicebox")) {
    git clone --depth 1 https://github.com/jamiepine/voicebox.git repos/voicebox
}

# 2. Create Python 3.12 virtual environment
$VenvDir = "repos/voicebox/backend/venv"
$Py = "$VenvDir/Scripts/python.exe"
if (-not (Test-Path $Py)) {
    uv venv --python 3.12 --seed $VenvDir
}

# 3. Install Python dependencies
uv pip install --python $Py -r studio/backend/requirements-win.txt
uv pip install --python $Py --no-deps -e repos/chatterbox
uv pip install --python $Py --no-deps hume-tada omnivoice
uv pip install --python $Py "https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"
uv pip install --python $Py pywebview pyinstaller

# 4. Build PolyVoice Studio frontend
Push-Location "studio/frontend"
npm install
npm run build
Pop-Location

# 5. Build Voicebox Web UI
Push-Location "repos/voicebox"
npm install --workspaces=false --ignore-scripts
npm install --workspace=app --workspace=web --ignore-scripts
Push-Location "web"
npx vite build
Pop-Location
Copy-Item -Recurse -Force "web/dist" "frontend"
Pop-Location

# 6. Build Desktop .exe & Desktop Shortcut
$Icon = (Resolve-Path "studio/desktop/polyvoice.ico").Path
& "$VenvDir/Scripts/pyinstaller.exe" --noconfirm --onefile --windowed --icon "$Icon" --name "PolyVoice Studio" --distpath . --workpath studio/desktop/build --specpath studio/desktop --exclude-module torch --exclude-module torchaudio --exclude-module transformers --exclude-module scipy --exclude-module pandas --exclude-module gradio studio/desktop/desktop_app.py

Write-Host "Setup complete! Run start_studio.bat (Web) or PolyVoice Studio.exe (Desktop)." -ForegroundColor Green
