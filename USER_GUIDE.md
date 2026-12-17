# PolyVoice Studio — Complete User Guide

Welcome to **PolyVoice Studio** — your all-in-one **Desktop + Web AI Voice Production Suite** supporting **English, Hindi (`हिन्दी`), Marathi (`मराठी`)**, and 20+ additional languages using both **100% Local AI models** and **Cloud AI APIs (Google Gemini & Groq)**.

---

## 1. How to Launch the Software

You can use **PolyVoice Studio** as a **Desktop App** or in your **Web Browser**:

### Option A — Native Desktop App (Recommended)
1. Double-click **`PolyVoice Studio.exe`** in this folder (or double-click the **`PolyVoice Studio`** icon on your Windows Desktop).
2. Or double-click **`start_desktop.bat`**.
3. The app automatically starts the local AI backend (if not already running) and opens the native desktop window. When you close the window, it cleans up automatically.

### Option B — Web App (Browser)
1. Double-click **`start_studio.bat`**.
2. Your browser opens **`http://127.0.0.1:7860`**.

### Option C — Native Voicebox Studio (Advanced)
- Inside PolyVoice Studio, go to **API Keys & Voicebox** → **Start Voicebox Server** → **Open Voicebox Web UI**, or double-click **`start_voicebox.ps1`** to open **`http://127.0.0.1:17493`**.

---

## 2. Quick Setup for Groq & Gemini Cloud Features (Optional)

All **local** engines work without any API keys. To unlock **Gemini TTS / Audio AI** and **Groq Orpheus / Whisper Turbo**:

1. Open **API Keys & Voicebox** from the left sidebar.
2. Paste your keys:
   - **Google Gemini API Key** (from Google AI Studio: `AIza...`)
   - **Groq API Key** (from Groq Console: `gsk_...`)
   - *(Optional)* **HuggingFace Token** (`hf_...`) for faster downloads or gated models.
3. Click **Save Keys** (stored locally on your computer in `studio/data/settings.json`).
4. Click **Test Groq & Gemini Keys** to verify both show **Connected!**.

---

## 3. Which Engine Should I Pick? (English, Hindi & Marathi Cheat Sheet)

| Language | Best Instant / Studio Quality | Best 100% Offline Local (CPU) | Best Voice Cloning / Style Control |
| :--- | :--- | :--- | :--- |
| **Marathi (`mr`)** | **Edge Neural TTS** (`Aarohi` Female / `Manohar` Male) or **Gemini 2.5 Flash/Pro TTS** | **Meta MMS-TTS** (`facebook/mms-tts-mar`, ~80 MB, fast on CPU) | **Gemini 2.5 Flash/Pro TTS** (supports natural style prompts in Marathi!) |
| **Hindi (`hi`)** | **Edge Neural TTS** (`Swara` / `Madhur`) or **Gemini 2.5 Flash/Pro TTS** | **Meta MMS-TTS** (`facebook/mms-tts-hin`) or **Kokoro-82M** (`hf_alpha`, `hm_omega`) | **Chatterbox Multilingual V3 / V2** (clone any voice into Hindi!) |
| **English (`en`)** | **Kokoro-82M**, **Edge Neural TTS**, **Gemini TTS**, or **Groq Orpheus** | **Kokoro-82M** (fastest CPU) or **Chatterbox V2/V3/Turbo** | **Chatterbox V3/Turbo** (cloning + `[laugh]`, `[sigh]`) or **Qwen3 VoiceDesign** |

> **Tip:** On a CPU-only PC, **Edge Neural TTS**, **Meta MMS-TTS**, **Kokoro-82M**, **Gemini TTS**, and **Groq Orpheus** run in **1–5 seconds**. Larger local neural models (**Chatterbox V2/V3/Turbo**, **Qwen3-TTS**) run locally on CPU and take **~15–60 seconds** per sentence (plus a one-time weight download on first click).

---

## 4. Feature-by-Feature Guide (All 8 Studio Tabs)

### 1) Text to Speech (`Volume2` icon)
Generate speech in any language with built-in or cloned voices:
1. Use the quick language buttons (**English**, **हिन्दी Hindi**, **मराठी Marathi**) to switch language & load a sample phrase.
2. Choose your **TTS Engine** and **Speaker / Voice** (or select a **Cloned Voice Profile** for Chatterbox engines).
3. *(Optional)* For **Chatterbox Turbo**, click inline emotion tags (`[laugh]`, `[chuckle]`, `[sigh]`, `[gasp]`, `[clear throat]`) to insert them into your script.
4. *(Optional)* For **Gemini TTS** or **Qwen3-TTS**, write a **Voice Style / Acting Direction Prompt** (e.g., *"Speak warmly like a cheerful Marathi news anchor"*).
5. Tune **Speed**, **Pitch**, **Studio FX Preset** (Podcast, Radio, Denoise, Reverb), **Format** (`WAV`, `MP3`, `FLAC`), and **-14 LUFS** broadcast normalization.
6. Click **Generate Speech**. The top audio player starts ready to play and download via **Save**.

### 2) Prompt to Speech (`Sparkles` icon)
Turn a short idea into a spoken script + audio automatically:
1. Pick **Script AI Writer**:
   - **Gemini 2.5 Flash** or **Groq Llama 3.3 70B** (writes the script for you from your prompt), or
   - **Direct** (uses your prompt text directly without rewriting).
2. Select **Target Language** (`Marathi`, `Hindi`, or `English`), **Voice Synthesis Engine**, and **Tone**.
3. Toggle **Two-Speaker Podcast / Dialogue Mode** if using **Gemini 2.5 Flash/Pro TTS** to generate an automatic two-person conversation between Speaker 1 and Speaker 2.
4. Enter your idea (e.g., *"Write a 20-second Marathi welcome message for a YouTube tech channel"*) and click **Generate Script & Speech**.

### 3) Voice Cloning (`Mic` icon)
Clone any voice from a 5–15 second audio sample:
1. Give your voice a **Voice Profile Name** and pick its primary language.
2. Click **Record Voice Sample** (speaks directly into your mic) or **Upload Audio Clip** (`.wav`, `.mp3`, `.m4a`, `.ogg`, `.flac`).
   - *Best results:* Clear speech in a quiet room, 5–12 seconds long, no background music.
3. Click **Save Voice Profile**.
4. Click **Use in TTS** on any saved voice card to jump straight to **Text to Speech** with **Chatterbox** pre-selected.

### 4) Voice Conversion (`RefreshCw` icon)
Transform a recording so it sounds like another person while keeping your exact pacing and emotion:
1. Record or upload **Source Speech Audio**.
2. Pick a **Target Voice from Library** (or upload a custom target clip).
3. Click **Convert Voice** (`ChatterboxVC` runs locally).

### 5) Speech to Text (`FileAudio` icon)
Transcribe, timestamp, translate, or summarize audio & video files:
1. Pick an **STT Engine**:
   - **Local Offline:** `Whisper Tiny / Base / Small / Medium / Large-v3-Turbo` (supports English, Hindi, **Marathi**!) or `Parakeet TDT 0.6B v3` (fast English/EU ONNX).
   - **Cloud:** `Groq Whisper Large-v3-Turbo` / `Large-v3` (ultra-fast) or `Gemini 2.5 Flash Audio` (supports **Verbatim Transcribe**, **Transcribe + Translate**, and **Transcribe + Summarize**).
2. Pick **Spoken Language** (`Auto Detect`, `en`, `hi`, `mr`).
3. Record from your mic or upload any audio/video file (`.wav`, `.mp3`, `.mp4`, `.mkv`, `.m4a`, `.webm`, etc.).
4. Click **Transcribe**, then copy text or export **`.SRT`** / **`.VTT`** subtitles.

### 6) Multi-Speaker Story (`Layers` icon)
Create multi-language podcasts, dialogues, and stories:
1. Add as many **Dialogue Lines** as you want.
2. Each line can use a **different speaker, language, and engine** (for example: Line 1 in Marathi via `edge-tts`, Line 2 in Hindi via `edge-tts`, Line 3 in English via `kokoro`).
3. Adjust **Gap between lines** (`ms`) and click **Render Multi-Speaker Track** to stitch and master everything into one audio file.

### 7) Audio FX & Master (`Sliders` icon)
Post-process any audio recording or generated clip:
- Adjust **Speed** (`0.5x–1.8x`) and **Pitch** (`-8` to `+8` semitones).
- Apply studio presets: **Warm Podcast Studio**, **Radio Broadcast Punch**, **Denoise & Clarity**, **Studio Room Reverb**, or **Vintage Telephone**.
- Enable **Normalize Broadcast Loudness (-14 LUFS)** and **Trim Leading/Trailing Silence**, and export as `WAV`, `MP3`, or `FLAC`.

### 8) Recent Outputs Drawer (Right Sidebar)
Every generated voice, converted clip, mastered track, and story is saved in `studio/data/outputs/` and listed under **Recent Outputs**:
- Click **Play** to load it into the top player, **Download** to save it, or **Trash** to delete it.

---

## 5. Folder Structure & Where Your Data Lives

```text
local_voice_TTS/
├── PolyVoice Studio.exe       <- Double-click Desktop App executable
├── start_desktop.bat          <- Alternative Desktop App launcher
├── start_studio.bat           <- Web App launcher (http://127.0.0.1:7860)
├── start_voicebox.ps1         <- Native Voicebox launcher (http://127.0.0.1:17493)
├── USER_GUIDE.md              <- This guide
├── repos/
│   ├── chatterbox/            <- Resemble AI Chatterbox (V2, V3, Turbo, VC)
│   ├── chatterbox-multilingual-v3/
│   └── voicebox/              <- Jamie Pine Voicebox (backend + Web UI)
└── studio/
    ├── backend/               <- FastAPI server & all AI engine wrappers
    ├── desktop/               <- Desktop window app & custom icon
    ├── frontend/              <- React + Tailwind UI (built in dist/)
    └── data/
        ├── outputs/           <- Generated WAV/MP3/FLAC audio files
        ├── voices/            <- Your saved cloned voice samples
        ├── history.json       <- Output history index
        ├── voices.json        <- Saved voice profiles index
        └── settings.json      <- Saved local API keys (never shared)
```

---

## 6. Troubleshooting

- **Microphone recording doesn't start in browser:** Make sure you open `http://127.0.0.1:7860` (or `http://localhost:7860`) and allow Microphone permission when prompted. In the Desktop App, microphone access on `127.0.0.1:7860` works automatically.
- **First-time HuggingFace model download feels slow:** Models like Chatterbox V3 (~2.1 GB) or Whisper Large download once into `C:\Users\<you>\.cache\huggingface\` and `HF_HUB_DISABLE_XET=1` is already enabled to avoid stalled connections. Subsequent runs load from disk offline.
- **`Gemini` or `Groq` says "API key is not configured":** Go to **API Keys & Voicebox**, paste the key, click **Save Keys**, and click **Test Groq & Gemini Keys**.
- **Port `7860` already in use:** If PolyVoice Studio is already running in the background, simply open `http://127.0.0.1:7860` or launch the Desktop App (it detects and connects to the running server automatically).
