"""Local & Neural TTS engines: Kokoro-82M, Meta MMS-TTS (Marathi/Hindi/English), Qwen3-TTS, Edge-TTS."""

from __future__ import annotations

import asyncio
import logging
import threading
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf

from .text_chunker import split_text_for_tts

logger = logging.getLogger(__name__)

KOKORO_VOICES = [
    {"id": "af_heart", "name": "Heart (US Female)", "lang": "en", "kokoro_lang": "a"},
    {"id": "af_bella", "name": "Bella (US Female)", "lang": "en", "kokoro_lang": "a"},
    {"id": "af_nova", "name": "Nova (US Female)", "lang": "en", "kokoro_lang": "a"},
    {"id": "af_sarah", "name": "Sarah (US Female)", "lang": "en", "kokoro_lang": "a"},
    {"id": "am_adam", "name": "Adam (US Male)", "lang": "en", "kokoro_lang": "a"},
    {"id": "am_michael", "name": "Michael (US Male)", "lang": "en", "kokoro_lang": "a"},
    {"id": "am_fenrir", "name": "Fenrir (US Male)", "lang": "en", "kokoro_lang": "a"},
    {"id": "bf_emma", "name": "Emma (UK Female)", "lang": "en", "kokoro_lang": "b"},
    {"id": "bm_george", "name": "George (UK Male)", "lang": "en", "kokoro_lang": "b"},
    {"id": "hf_alpha", "name": "Alpha (Hindi Female)", "lang": "hi", "kokoro_lang": "h"},
    {"id": "hf_beta", "name": "Beta (Hindi Female)", "lang": "hi", "kokoro_lang": "h"},
    {"id": "hm_omega", "name": "Omega (Hindi Male)", "lang": "hi", "kokoro_lang": "h"},
    {"id": "hm_psi", "name": "Psi (Hindi Male)", "lang": "hi", "kokoro_lang": "h"},
]

MMS_MODELS = {
    "mr": "facebook/mms-tts-mar",
    "hi": "facebook/mms-tts-hin",
    "en": "facebook/mms-tts-eng",
}

EDGE_VOICES = [
    # Marathi
    {"id": "mr-IN-AarohiNeural", "name": "Aarohi (Marathi Female)", "lang": "mr", "gender": "Female"},
    {"id": "mr-IN-ManoharNeural", "name": "Manohar (Marathi Male)", "lang": "mr", "gender": "Male"},
    # Hindi
    {"id": "hi-IN-SwaraNeural", "name": "Swara (Hindi Female)", "lang": "hi", "gender": "Female"},
    {"id": "hi-IN-MadhurNeural", "name": "Madhur (Hindi Male)", "lang": "hi", "gender": "Male"},
    # Indian English
    {"id": "en-IN-NeerjaExpressiveNeural", "name": "Neerja Expressive (Indian EN Female)", "lang": "en", "gender": "Female"},
    {"id": "en-IN-NeerjaNeural", "name": "Neerja (Indian EN Female)", "lang": "en", "gender": "Female"},
    {"id": "en-IN-PrabhatNeural", "name": "Prabhat (Indian EN Male)", "lang": "en", "gender": "Male"},
    # US / UK English
    {"id": "en-US-AvaMultilingualNeural", "name": "Ava Multilingual (US Female)", "lang": "en", "gender": "Female"},
    {"id": "en-US-AndrewMultilingualNeural", "name": "Andrew Multilingual (US Male)", "lang": "en", "gender": "Male"},
    {"id": "en-US-AriaNeural", "name": "Aria (US Female)", "lang": "en", "gender": "Female"},
    {"id": "en-US-GuyNeural", "name": "Guy (US Male)", "lang": "en", "gender": "Male"},
    {"id": "en-GB-SoniaNeural", "name": "Sonia (UK Female)", "lang": "en", "gender": "Female"},
    {"id": "en-GB-RyanNeural", "name": "Ryan (UK Male)", "lang": "en", "gender": "Male"},
]

QWEN_CUSTOM_SPEAKERS = [
    {"id": "Vivian", "name": "Vivian (Warm Female)", "lang": "en"},
    {"id": "Serena", "name": "Serena (Clear Female)", "lang": "en"},
    {"id": "Ryan", "name": "Ryan (Natural Male)", "lang": "en"},
    {"id": "Aiden", "name": "Aiden (Energetic Male)", "lang": "en"},
    {"id": "Uncle_Fu", "name": "Uncle Fu (Deep Male)", "lang": "zh"},
    {"id": "Dylan", "name": "Dylan (Beijing Male)", "lang": "zh"},
    {"id": "Eric", "name": "Eric (Sichuan Male)", "lang": "zh"},
    {"id": "Ono_Anna", "name": "Ono Anna (Japanese Female)", "lang": "ja"},
    {"id": "Sohee", "name": "Sohee (Korean Female)", "lang": "ko"},
]


class LocalTTSManager:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._kokoro_pipelines: dict[str, Any] = {}
        self._mms_cache: dict[str, tuple[Any, Any]] = {}
        self._qwen_vd_model: Any = None
        self._qwen_cv_model: Any = None

    # --- Kokoro-82M (fast local CPU) ---
    def synthesize_kokoro(
        self,
        text: str,
        output_path: Path,
        voice: str = "af_heart",
        speed: float = 1.0,
    ) -> dict[str, Any]:
        from kokoro import KPipeline

        voice_meta = next((v for v in KOKORO_VOICES if v["id"] == voice), KOKORO_VOICES[0])
        lang_code = voice_meta["kokoro_lang"]

        with self._lock:
            if lang_code not in self._kokoro_pipelines:
                logger.info("Loading Kokoro KPipeline (lang=%s)...", lang_code)
                self._kokoro_pipelines[lang_code] = KPipeline(lang_code=lang_code, repo_id="hexgrad/Kokoro-82M")
            pipeline = self._kokoro_pipelines[lang_code]

        chunks: list[np.ndarray] = []
        for _gs, _ps, audio in pipeline(text, voice=voice, speed=speed):
            if audio is not None and len(audio) > 0:
                chunks.append(np.asarray(audio, dtype=np.float32))

        if not chunks:
            raise RuntimeError("Kokoro produced empty audio output.")

        full_audio = np.concatenate(chunks)
        sr = 24000
        output_path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(output_path), full_audio, sr)
        return {"path": str(output_path), "sample_rate": sr, "duration": float(len(full_audio) / sr)}

    # --- Meta MMS-TTS (100% offline local Marathi, Hindi, English VITS) ---
    def synthesize_mms(
        self,
        text: str,
        output_path: Path,
        language: str = "mr",
    ) -> dict[str, Any]:
        import torch
        from transformers import AutoModelForTextToWaveform, AutoTokenizer

        repo_id = MMS_MODELS.get(language, MMS_MODELS["mr"])
        with self._lock:
            if repo_id not in self._mms_cache:
                logger.info("Loading MMS-TTS model %s...", repo_id)
                tok = AutoTokenizer.from_pretrained(repo_id)
                mdl = AutoModelForTextToWaveform.from_pretrained(repo_id)
                mdl.eval()
                self._mms_cache[repo_id] = (tok, mdl)
            tok, mdl = self._mms_cache[repo_id]

        chunks = split_text_for_tts(text, max_chars=240)
        if not chunks:
            raise ValueError("Input text is empty.")

        sr = int(mdl.config.sampling_rate)
        audio_segments: list[np.ndarray] = []
        with torch.inference_mode():
            for chunk_text, pause_ms in chunks:
                inputs = tok(chunk_text, return_tensors="pt")
                if inputs["input_ids"].shape[1] == 0:
                    continue
                out = mdl(**inputs).waveform
                seg = out.squeeze().cpu().numpy().astype(np.float32).reshape(-1)
                if len(seg) > 0:
                    audio_segments.append(seg)
                    if pause_ms > 0:
                        audio_segments.append(np.zeros(int(sr * pause_ms / 1000), dtype=np.float32))

        if not audio_segments:
            raise RuntimeError("MMS-TTS produced empty audio (check that text contains characters for the selected language).")
        audio = np.concatenate(audio_segments)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(output_path), audio, sr)
        return {"path": str(output_path), "sample_rate": sr, "duration": float(len(audio) / sr)}

    # --- Qwen3-TTS VoiceDesign (Prompt-to-Speech) & CustomVoice ---
    def synthesize_qwen_voice_design(
        self,
        text: str,
        voice_description: str,
        output_path: Path,
        language: str = "en",
    ) -> dict[str, Any]:
        import torch
        from qwen_tts import Qwen3TTSModel

        lang_map = {
            "en": "English",
            "zh": "Chinese",
            "ja": "Japanese",
            "ko": "Korean",
            "de": "German",
            "fr": "French",
            "ru": "Russian",
            "pt": "Portuguese",
            "es": "Spanish",
            "it": "Italian",
        }
        qwen_lang = lang_map.get(language, "Auto")

        with self._lock:
            if self._qwen_vd_model is None:
                logger.info("Loading Qwen3-TTS VoiceDesign 1.7B on CPU...")
                self._qwen_vd_model = Qwen3TTSModel.from_pretrained(
                    "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",
                    torch_dtype=torch.float32,
                    low_cpu_mem_usage=False,
                )
            model = self._qwen_vd_model

        with torch.inference_mode():
            wavs, sr = model.generate_voice_design(
                text=text,
                language=qwen_lang,
                instruct=voice_description or "A clear, natural studio voice.",
            )
        audio = np.asarray(wavs[0], dtype=np.float32)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(output_path), audio, int(sr))
        return {"path": str(output_path), "sample_rate": int(sr), "duration": float(len(audio) / int(sr))}

    def synthesize_qwen_custom(
        self,
        text: str,
        output_path: Path,
        speaker: str = "Vivian",
        language: str = "en",
        instruct: str | None = None,
    ) -> dict[str, Any]:
        import torch
        from qwen_tts import Qwen3TTSModel

        lang_map = {"en": "English", "zh": "Chinese", "ja": "Japanese", "ko": "Korean"}
        qwen_lang = lang_map.get(language, "Auto")

        with self._lock:
            if self._qwen_cv_model is None:
                logger.info("Loading Qwen3-TTS CustomVoice 0.6B on CPU...")
                self._qwen_cv_model = Qwen3TTSModel.from_pretrained(
                    "Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice",
                    torch_dtype=torch.float32,
                    low_cpu_mem_usage=False,
                )
            model = self._qwen_cv_model

        with torch.inference_mode():
            kwargs: dict[str, Any] = {
                "text": text,
                "language": qwen_lang,
                "speaker": speaker,
            }
            if instruct:
                kwargs["instruct"] = instruct
            wavs, sr = model.generate_custom_voice(**kwargs)
        audio = np.asarray(wavs[0], dtype=np.float32)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(output_path), audio, int(sr))
        return {"path": str(output_path), "sample_rate": int(sr), "duration": float(len(audio) / int(sr))}

    # --- Microsoft Edge Neural TTS (Free studio-quality Marathi, Hindi, English) ---
    async def synthesize_edge(
        self,
        text: str,
        output_path: Path,
        voice: str = "mr-IN-AarohiNeural",
        rate: str = "+0%",
        pitch: str = "+0Hz",
    ) -> dict[str, Any]:
        import edge_tts
        from .audio_studio import convert_audio_file, probe_duration

        output_path.parent.mkdir(parents=True, exist_ok=True)
        mp3_tmp = output_path.with_suffix(".edge_tmp.mp3")
        communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
        await communicate.save(str(mp3_tmp))

        if output_path.suffix.lower() != ".mp3":
            await asyncio.to_thread(convert_audio_file, mp3_tmp, output_path)
            mp3_tmp.unlink(missing_ok=True)
        else:
            mp3_tmp.replace(output_path)

        dur = await asyncio.to_thread(probe_duration, output_path)
        return {"path": str(output_path), "sample_rate": 24000, "duration": dur}


local_tts_manager = LocalTTSManager()
