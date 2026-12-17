# Contributing to PolyVoice Studio

Thank you for helping improve PolyVoice Studio!

## Development Setup

1. Follow [README.md](README.md) and run `setup.ps1`.
2. Start the backend in reload mode:
   ```powershell
   $env:PYTHONPATH = "."
   repos\voicebox\backend\venv\Scripts\python.exe -m uvicorn studio.backend.main:app --reload --port 7860
   ```
3. Start the frontend dev server (proxies `/api` to `:7860`):
   ```powershell
   cd studio\frontend
   npm run dev
   ```

## Running Checks

- **Frontend TypeScript + Vite build:**
  ```powershell
  cd studio\frontend
  npm run build
  ```
- **Backend Security & Feature Tests:**
  ```powershell
  $env:PYTHONPATH = "."
  repos\voicebox\backend\venv\Scripts\python.exe studio\backend\tests\test_studio.py
  ```

## Pull Request Guidelines

- Never commit API keys, `.env`, `studio/data/`, `repos/`, `node_modules/`, or build artifacts.
- Keep security guards in `studio/backend/security.py` intact for any new file-upload or mutating endpoints.
