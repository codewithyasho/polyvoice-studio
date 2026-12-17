# PolyVoice Studio — Complete Step-by-Step User Guide

Welcome to **PolyVoice Studio** — your all-in-one **Desktop, Web & Docker Multilingual Voice AI Studio** supporting **English**, **Hindi (`हिन्दी`)**, **Marathi (`मराठी`)**, and 20+ additional languages using both **100% Local AI models** and **Cloud AI APIs (Google Gemini & Groq)**.

---

## 1. Launching the Software

### Option A — Native Windows Desktop App (Easiest)
1. Double-click **`PolyVoice Studio`** on your Windows Desktop (or **`PolyVoice Studio.exe`** in the project folder).
2. Or double-click **`start_desktop.bat`**.
3. Wait 2–5 seconds while the app automatically starts the local backend (if not already running) and opens the desktop window. Closing the window shuts everything down cleanly.

### Option B — Web Browser App
1. Double-click **`start_studio.bat`**.
2. Your browser automatically opens **`http://127.0.0.1:7860`**.

### Option C — Docker (Cross-Platform)
```bash
cp .env.example .env   # Optional: add GEMINI_API_KEY / GROQ_API_KEY
docker compose up --build
```
Then open **`http://127.0.0.1:7860`**. Your generated audio, saved voices, and downloaded models persist across restarts via Docker volumes.

### Option D — Native Voicebox UI (Advanced)
- Inside PolyVoice Studio, open **API Keys & Voicebox** → click **Start Voicebox Server** → click **Open Voicebox Web UI** (or run **`start_voicebox.ps1`** and open **`http://127.0.0.1:17493`**).

### Installing on a Brand-New Windows PC
If you cloned this repo from GitHub for the first time:
```powershell
git clone https://github.com/codewithyasho/polyvoice-studio.git
cd polyvoice-studio
powershell -ExecutionPolicy Bypass -File setup.ps1
```
`setup.ps1` clones `chatterbox`, `chatterbox-multilingual-v3`, and `voicebox`, sets up Python 3.12, installs dependencies, builds the React frontend, and builds `PolyVoice Studio.exe`.

---

## 2. Setting Up Gemini & Groq API Keys (Optional)

All **local** engines work 100% without API keys. To enable **Gemini TTS / Audio AI** and **Groq Orpheus / Whisper Turbo**:

1. **Get your keys:**
   - **Gemini API Key:** Sign in at [Google AI Studio](https://aistudio.google.com/apikey) → **Create API Key** (starts with `AIza...`).
   - **Groq API Key:** Sign in at [Groq Console](https://console.groq.com/keys) → **Create API Key** (starts with `gsk_...`).
2. **Save in PolyVoice Studio:**
   - Open the **API Keys & Voicebox** tab in the left sidebar.
   - Paste your **Google Gemini API Key** and **Groq API Key** (and optionally your HuggingFace token `hf_...`).
   - Click **Save Keys** (keys stay stored locally on your machine in `studio/data/settings.json`).
   - Click **Test Groq & Gemini Keys** and confirm both show **Connected!**.

---

## 3. Which Engine Should I Choose? (English, Hindi & Marathi)

| Language | Best Instant / Studio Quality | Best 100% Offline Local (CPU) | Best Voice Cloning / Style Control |
| :--- | :--- | :--- | :--- |
| **Marathi (`mr`)** | **Edge Neural TTS** (`Aarohi` Female / `Manohar` Male) or **Gemini 2.5 Flash/Pro TTS** | **Meta MMS-TTS** (`facebook/mms-tts-mar`, ~80 MB, fast on CPU) | **Gemini 2.5 Flash/Pro TTS** (supports natural style prompts in Marathi) |
| **Hindi (`hi`)** | **Edge Neural TTS** (`Swara` / `Madhur`) or **Gemini 2.5 Flash/Pro TTS** | **Meta MMS-TTS** (`facebook/mms-tts-hin`) or **Kokoro-82M** (`hf_alpha`, `hm_omega`) | **Chatterbox Multilingual V3 / V2** (clone any voice into Hindi) |
| **English (`en`)** | **Kokoro-82M**, **Edge Neural TTS**, **Gemini TTS**, or **Groq Orpheus** | **Kokoro-82M** (fastest CPU) or **Chatterbox V2/V3/Turbo** | **Chatterbox V3/Turbo** (cloning + `[laugh]`, `[sigh]`) or **Qwen3 VoiceDesign** |

> **Speed note on CPU-only PCs:** **Edge Neural TTS**, **Meta MMS-TTS**, **Kokoro-82M**, **Gemini TTS**, and **Groq Orpheus** finish in **1–5 seconds**. Larger local neural models (**Chatterbox V2/V3/Turbo**, **Qwen3-TTS**) run locally on CPU in **~15–60 seconds** per sentence (and download weights once on first click).

---

## 4. Step-by-Step Walkthroughs (Common Workflows)

### Recipe 1: Generate a Marathi or Hindi Voiceover in 10 Seconds
1. Open **Text to Speech** (first tab).
2. Click the **`मराठी Marathi`** (or **`हिन्दी Hindi`** / **`English`**) quick pill at the top.
3. Under **TTS Engine**:
   - Pick **Edge Neural TTS** for instant studio quality (`Aarohi` or `Manohar` for Marathi; `Swara` or `Madhur` for Hindi), **or**
   - Pick **Meta MMS-TTS** for 100% offline synthesis with zero internet.
4. Type or paste your Devanagari or English text.
5. Click **Generate Speech**.
6. Press **Play** in the top bar or click **Save** to download your `.wav` / `.mp3` / `.flac` file.

### Recipe 2: Clone Your Own Voice & Speak in English or Hindi
1. Go to the **Voice Cloning** tab.
2. Enter a **Voice Profile Name** (e.g., `My Voice`) and choose the language.
3. Click **Record Voice Sample** and speak clearly for 5–12 seconds (or click **Upload Audio Clip**).
4. Click **Save Voice Profile**.
5. Click **Use in TTS** on your saved card — this switches to **Text to Speech** with **Chatterbox** selected.
6. Choose your saved profile under **Cloned Voice Profile**, select **English** or **Hindi**, enter your text, and click **Generate Speech**.

### Recipe 3: Convert an Audio or Video File into Text & Subtitles (`.SRT` / `.VTT`)
1. Go to the **Speech to Text** tab.
2. Pick an **STT Engine**:
   - **Local Offline:** `Local Whisper Base` or `Small` (great for Marathi, Hindi & English) or `Parakeet TDT 0.6B v3` (fast English).
   - **Cloud:** `Groq Whisper Large-v3-Turbo` (fastest) or `Gemini 2.5 Flash Audio` (can transcribe, translate, or summarize).
3. Select **Spoken Language** (`Auto Detect`, `mr`, `hi`, or `en`).
4. Click **Record Microphone** or **Upload Audio / Video** (`.mp3`, `.wav`, `.mp4`, `.mkv`, `.m4a`, `.webm`).
5. Click **Transcribe**, then click **Copy Text**, **Export .SRT**, or **Export .VTT**.

### Recipe 4: Generate a Speech from Just a Prompt (Prompt-to-Speech)
1. Go to the **Prompt to Speech** tab.
2. Choose **Script AI Writer** (`Gemini 2.5 Flash` or `Groq Llama 3.3 70B`).
3. Choose **Target Language** (`Marathi`, `Hindi`, or `English`) and **Voice Synthesis Engine**.
4. *(Optional)* Check **Two-Speaker Podcast / Dialogue Mode** with **Gemini 2.5 Flash TTS** to create an automatic conversation between two voices.
5. Describe your topic (e.g., *"Create a friendly 20-second Marathi intro for a tech podcast"*).
6. Click **Generate Script & Speech** — it writes the script and speaks it automatically.

### Recipe 5: Create a Multilingual Multi-Speaker Podcast
1. Go to the **Multi-Speaker Story** tab.
2. Edit or add dialogue lines with **Add Dialogue Line**.
3. Set each line's **Speaker**, **Engine**, **Language**, and **Voice** independently (e.g., Line 1 in Marathi, Line 2 in Hindi, Line 3 in English).
4. Set the pause **Gap between lines** (default `350 ms`) and click **Render Multi-Speaker Track**.

---

## 5. Reference for Every Tab

1. **Text to Speech:** All 12 local & cloud TTS engines, inline Chatterbox Turbo tags (`[laugh]`, `[chuckle]`, `[sigh]`, `[gasp]`), Gemini/Qwen acting prompts, speed/pitch sliders, studio EQ presets, and `-14 LUFS` mastering.
2. **Prompt to Speech:** AI script writer + immediate speech synthesis (single or 2-speaker).
3. **Voice Cloning:** Mic recorder + file uploader to build reusable voice profiles.
4. **Voice Conversion:** Transform source speech into another speaker's voice locally (`ChatterboxVC`).
5. **Speech to Text:** Local Whisper/Parakeet + Cloud Groq/Gemini transcription, translation, summary, timestamps, and `.SRT`/`.VTT` export.
6. **Multi-Speaker Story:** Multi-line, multi-language dialogue builder stitched with FFmpeg.
7. **Audio FX & Master:** Speed (`0.5x–1.8x`), pitch (`-8` to `+8` semitones), silence trim, studio EQ presets (`Warm Podcast`, `Radio Broadcast`, `Denoise & Clarity`, `Studio Room Reverb`, `Telephone`), and `-14 LUFS` broadcast loudness normalization.
8. **API Keys & Voicebox:** Configure/test Gemini, Groq, and HuggingFace keys, and start/stop/open the native Voicebox server (`127.0.0.1:17493`).
9. **Recent Outputs (Right Sidebar):** Play, download, or delete any previously generated clip stored in `studio/data/outputs/`.

---

## 6. Folder Structure & Data Locations

```text
local_voice_TTS/
├── PolyVoice Studio.exe       <- Double-click Desktop App executable
├── start_desktop.bat          <- Desktop App launcher
├── start_studio.bat           <- Web App launcher (http://127.0.0.1:7860)
├── start_voicebox.ps1         <- Native Voicebox launcher (http://127.0.0.1:17493)
├── Dockerfile                 <- Multi-stage container build
├── docker-compose.yml         <- Docker Compose service definition
├── setup.ps1                  <- Fresh-machine automated installer
├── USER_GUIDE.md              <- This step-by-step guide
├── repos/                     <- Upstream Chatterbox & Voicebox clones
└── studio/
    ├── backend/               <- FastAPI server, security guards & AI engines
    ├── desktop/               <- Desktop window wrapper & icon
    ├── frontend/              <- React + Tailwind UI
    └── data/
        ├── outputs/           <- Generated WAV/MP3/FLAC audio files
        ├── voices/            <- Saved cloned voice samples
        ├── history.json       <- Output history index
        ├── voices.json        <- Voice profiles index
        └── settings.json      <- Local API keys (never pushed to Git)
```

---

## 7. Troubleshooting

- **Microphone doesn't record in browser:** Open `http://127.0.0.1:7860` (or `http://localhost:7860`) and click **Allow** when the browser asks for microphone access. In the Desktop App, mic permission is granted automatically.
- **First-time HuggingFace model download is large:** Models like Chatterbox (`~2.1 GB`) or Whisper download once to `C:\Users\<you>\.cache\huggingface\` and run offline afterward. (`HF_HUB_DISABLE_XET=1` is enabled by default for reliable HTTPS downloads.)
- **"API key is not configured" error:** Go to **API Keys & Voicebox**, paste your Gemini/Groq key, click **Save Keys**, and click **Test Groq & Gemini Keys**.
- **Port `7860` already in use:** PolyVoice Studio is already running — simply open `http://127.0.0.1:7860` in your browser or launch the Desktop App (it connects to the running server automatically).
