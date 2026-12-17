# PolyVoice Studio

[![CI / CD Checks](https://github.com/codewithyasho/polyvoice-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/codewithyasho/polyvoice-studio/actions/workflows/ci.yml)
[![PR Automated Review](https://github.com/codewithyasho/polyvoice-studio/actions/workflows/pr-review.yml/badge.svg)](https://github.com/codewithyasho/polyvoice-studio/actions/workflows/pr-review.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-indigo.svg)](LICENSE)

A unified **Desktop, Web & Docker Multilingual Voice AI Studio** built on top of **Resemble AI Chatterbox (V2, V3, Turbo, VC)**, **Voicebox**, **Meta MMS-TTS**, **Kokoro-82M**, **Qwen3-TTS**, **Faster-Whisper**, **Parakeet TDT v3**, **Edge Neural TTS**, **Google Gemini**, and **Groq** — with first-class support for **English**, **Hindi (`हिन्दी`)**, and **Marathi (`मराठी`)**.

---

## Key Features

- **Multilingual Text-to-Speech (12 Engines):**
  - **100% Offline Local:** Meta MMS-TTS (`facebook/mms-tts-mar` Marathi, `facebook/mms-tts-hin` Hindi, `facebook/mms-tts-eng` English), Kokoro-82M, Chatterbox Multilingual V3/V2/Turbo/English, Qwen3-TTS (`VoiceDesign` & `CustomVoice`).
  - **Free Online Neural:** `edge-tts` (`mr-IN-AarohiNeural`, `mr-IN-ManoharNeural`, `hi-IN-SwaraNeural`, `hi-IN-MadhurNeural`, `en-IN-*`, `en-US-*`).
  - **Cloud APIs:** Google Gemini (`gemini-2.5-flash-preview-tts`, `gemini-2.5-pro-preview-tts` with style prompts & 2-speaker mode) and Groq (`canopylabs/orpheus-v1-english`).
- **Prompt-to-Speech & AI Script Director:** Generate spoken scripts in Marathi, Hindi, or English from a short prompt via Gemini 2.5 Flash or Groq Llama 3.3 70B and synthesize audio in one click.
- **Zero-Shot Voice Cloning:** Record from microphone or upload a 5–15s reference clip to build a local voice library and clone voices with Chatterbox.
- **Voice-to-Voice Conversion:** Transform source speech into a target voice locally using `ChatterboxVC`.
- **Speech-to-Text (STT):** Local `faster-whisper` (`tiny` to `large-v3-turbo`), `Parakeet TDT 0.6B v3` (`onnx-asr`), Groq Whisper (`whisper-large-v3-turbo` / `large-v3`), and Gemini 2.5 Flash Audio (transcribe, translate, summarize) with `.SRT` / `.VTT` subtitle export.
- **Multi-Speaker Story & Podcast Stitcher:** Combine Marathi, Hindi, and English lines across different voices/engines with silence padding and `-14 LUFS` mastering.
- **Audio FX & Broadcast Mastering:** FFmpeg-powered speed, pitch, studio EQ presets, silence trimming, and `-14 LUFS` normalization (`WAV`/`MP3`/`FLAC`).
- **Dual Mode (Web App + Native Windows Desktop App):** Run in browser (`http://127.0.0.1:7860`) or as a native Edge WebView2 desktop window (`PolyVoice Studio.exe`), plus integrated Voicebox server control (`http://127.0.0.1:17493`).

---

## Quick Start (Windows)

### Prerequisites
- **Python 3.12**
- **Node.js 20+**
- **Git**, **uv**, and **FFmpeg**

### 1. Clone & Run Setup
```powershell
git clone https://github.com/codewithyasho/polyvoice-studio.git
cd polyvoice-studio
powershell -ExecutionPolicy Bypass -File setup.ps1
```

`setup.ps1` clones the upstream repositories (`chatterbox`, `chatterbox-multilingual-v3`, `voicebox`) into `repos/`, creates a Python 3.12 virtual environment, installs dependencies, builds both React frontends, and optionally builds `PolyVoice Studio.exe`.

### 2. Launch
- **Desktop App:** Double-click `PolyVoice Studio.exe` or `start_desktop.bat`
- **Web App:** Double-click `start_studio.bat` and open `http://127.0.0.1:7860`
- **Native Voicebox UI:** Run `start_voicebox.ps1` and open `http://127.0.0.1:17493`

### 3. Or Run with Docker
```bash
cp .env.example .env   # optional: add GEMINI_API_KEY / GROQ_API_KEY
docker compose up --build
```
Then open `http://127.0.0.1:7860`. Generated outputs, saved voices, and HuggingFace model cache persist across restarts via Docker volumes.

See [USER_GUIDE.md](USER_GUIDE.md) for a full walkthrough of every tab and engine.

---

## CI/CD & Pull Request Automation

- **[`.github/workflows/ci.yml`](.github/workflows/ci.yml):** Runs frontend TypeScript typecheck + Vite production build, backend Ruff lint + bytecode compile + API security/validation tests (`test_security_api.py`), and `docker compose config` + Docker frontend stage build.
- **[`.github/workflows/pr-review.yml`](.github/workflows/pr-review.yml):** Runs PR diff hygiene checks (blocks accidental commits of `settings.json`, `.env`, `.exe`, or API key patterns), PR description checks, and dependency vulnerability review.
- **[`.github/dependabot.yml`](.github/dependabot.yml) & [`.github/CODEOWNERS`](.github/CODEOWNERS):** Weekly dependency updates and automatic reviewer assignment (`@codewithyasho`).

---

## Security & Architecture

- **Localhost Origin Guard & Strict CORS:** Mutating requests (`POST`/`DELETE`) from untrusted external browser origins are rejected (`403 Forbidden`).
- **Validated Uploads & Path Safety:** Streaming upload size cap (`100 MB`), extension allowlists, and path-traversal protection on `/api/files/{folder}/{filename}`.
- **Secret Redaction:** API keys (`GROQ_API_KEY`, `GEMINI_API_KEY`, `HF_TOKEN`) are masked in API responses and redacted from server logs.

```text
studio/
├── backend/
│   ├── main.py                  # FastAPI server + SPA serving
│   ├── config.py                # Persistent settings & local storage
│   ├── security.py              # Origin guard, upload validation, log redaction
│   ├── engines/
│   │   ├── chatterbox_engine.py # Chatterbox V2/V3/Turbo/English/VC
│   │   ├── local_tts_engine.py  # MMS-TTS (MR/HI/EN), Kokoro, Qwen3, Edge-TTS
│   │   ├── stt_engine.py        # Faster-Whisper & Parakeet v3
│   │   ├── cloud_engine.py      # Gemini & Groq TTS/STT/Script Director
│   │   ├── audio_studio.py      # FFmpeg mastering & multi-track stitching
│   │   └── voicebox_bridge.py   # Voicebox server lifecycle bridge
│   └── tests/test_studio.py     # Security & integration tests
├── desktop/
│   └── desktop_app.py           # Native Edge WebView2 desktop wrapper
└── frontend/                    # React + TypeScript + Vite + Tailwind CSS v4
```

---

## Credits & Upstream Projects

- [resemble-ai/chatterbox](https://github.com/resemble-ai/chatterbox) & [Chatterbox-Multilingual-TTS-V3](https://huggingface.co/spaces/ResembleAI/Chatterbox-Multilingual-TTS-V3)
- [jamiepine/voicebox](https://github.com/jamiepine/voicebox) ([docs.voicebox.sh](https://docs.voicebox.sh/))
- [Meta MMS-TTS](https://huggingface.co/facebook/mms-tts-mar), [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), [faster-whisper](https://github.com/SYSTRAN/faster-whisper), [onnx-asr](https://github.com/istupakov/onnx-asr), [edge-tts](https://github.com/rany2/edge-tts)

## License

MIT — see [LICENSE](LICENSE).
