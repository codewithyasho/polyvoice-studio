"""Local Speech-to-Text (STT) engines: Faster-Whisper & Parakeet TDT v3 (ONNX)."""

from __future__ import annotations

import logging
import subprocess
import threading
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


def _fmt_srt_time(seconds: float) -> str:
    ms = max(0, int(round(seconds * 1000)))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _fmt_vtt_time(seconds: float) -> str:
    ms = max(0, int(round(seconds * 1000)))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def segments_to_srt(segments: list[dict[str, Any]]) -> str:
    lines = []
    for idx, seg in enumerate(segments, start=1):
        lines.append(
            f"{idx}\n{_fmt_srt_time(seg['start'])} --> {_fmt_srt_time(seg['end'])}\n{seg['text'].strip()}\n"
        )
    return "\n".join(lines)


def segments_to_vtt(segments: list[dict[str, Any]]) -> str:
    lines = ["WEBVTT\n"]
    for seg in segments:
        lines.append(
            f"{_fmt_vtt_time(seg['start'])} --> {_fmt_vtt_time(seg['end'])}\n{seg['text'].strip()}\n"
        )
    return "\n".join(lines)


def ensure_16k_wav(input_path: Path, output_path: Path) -> Path:
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(input_path),
        "-ac",
        "1",
        "-ar",
        "16000",
        "-c:a",
        "pcm_s16le",
        str(output_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg conversion failed: {res.stderr[-500:]}")
    return output_path


class LocalSTTManager:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._whisper_models: dict[str, Any] = {}
        self._parakeet_model: Any = None

    def transcribe_whisper(
        self,
        audio_path: Path,
        model_size: str = "base",
        language: str | None = None,
        task: str = "transcribe",
        word_timestamps: bool = False,
    ) -> dict[str, Any]:
        from faster_whisper import WhisperModel

        wav_path = audio_path.with_suffix(".16k.wav")
        ensure_16k_wav(audio_path, wav_path)

        try:
            with self._lock:
                if model_size not in self._whisper_models:
                    # Keep only 1 resident model to preserve RAM
                    self._whisper_models.clear()
                    logger.info("Loading faster-whisper '%s' (CPU int8)...", model_size)
                    self._whisper_models[model_size] = WhisperModel(
                        model_size,
                        device="cpu",
                        compute_type="int8",
                    )
                model = self._whisper_models[model_size]

            import soundfile as sf

            audio_np, _sr = sf.read(str(wav_path), dtype="float32")
            if audio_np.ndim > 1:
                audio_np = audio_np.mean(axis=1)

            lang_arg = None if not language or language == "auto" else language
            segments_iter, info = model.transcribe(
                audio_np,
                language=lang_arg,
                task=task,
                beam_size=5,
                vad_filter=True,
                word_timestamps=word_timestamps,
            )

            segments: list[dict[str, Any]] = []
            text_parts: list[str] = []
            for seg in segments_iter:
                seg_dict: dict[str, Any] = {
                    "start": round(float(seg.start), 3),
                    "end": round(float(seg.end), 3),
                    "text": seg.text.strip(),
                }
                if word_timestamps and seg.words:
                    seg_dict["words"] = [
                        {
                            "word": w.word,
                            "start": round(float(w.start), 3),
                            "end": round(float(w.end), 3),
                        }
                        for w in seg.words
                    ]
                segments.append(seg_dict)
                text_parts.append(seg.text.strip())

            full_text = " ".join(p for p in text_parts if p).strip()
            return {
                "text": full_text,
                "language": getattr(info, "language", lang_arg or "unknown"),
                "language_probability": round(float(getattr(info, "language_probability", 0.0)), 3),
                "duration": round(float(getattr(info, "duration", 0.0)), 2),
                "segments": segments,
                "srt": segments_to_srt(segments),
                "vtt": segments_to_vtt(segments),
                "engine": f"faster-whisper-{model_size}",
            }
        finally:
            wav_path.unlink(missing_ok=True)

    def transcribe_parakeet(self, audio_path: Path) -> dict[str, Any]:
        import onnx_asr

        wav_path = audio_path.with_suffix(".16k.wav")
        ensure_16k_wav(audio_path, wav_path)

        try:
            with self._lock:
                if self._parakeet_model is None:
                    logger.info("Loading Parakeet TDT 0.6B v3 (ONNX int8)...")
                    self._parakeet_model = onnx_asr.load_model("nemo-parakeet-tdt-0.6b-v3").with_timestamps()
                model = self._parakeet_model

            res = model.recognize(str(wav_path))
            if isinstance(res, str):
                text = res.strip()
                segments = [{"start": 0.0, "end": 0.0, "text": text}] if text else []
            else:
                text = getattr(res, "text", str(res)).strip()
                tokens = getattr(res, "tokens", None) or []
                timestamps = getattr(res, "timestamps", None) or []
                segments = []
                if text:
                    start_t = float(timestamps[0]) if timestamps else 0.0
                    end_t = float(timestamps[-1]) if timestamps else 0.0
                    segments.append({"start": round(start_t, 3), "end": round(end_t, 3), "text": text})
                if tokens and timestamps and len(tokens) == len(timestamps):
                    segments[0]["words"] = [
                        {"word": str(tok), "start": round(float(ts), 3), "end": round(float(ts), 3)}
                        for tok, ts in zip(tokens, timestamps)
                    ]

            return {
                "text": text,
                "language": "auto-eu",
                "duration": segments[0]["end"] if segments else 0.0,
                "segments": segments,
                "srt": segments_to_srt(segments),
                "vtt": segments_to_vtt(segments),
                "engine": "parakeet-tdt-0.6b-v3",
            }
        finally:
            wav_path.unlink(missing_ok=True)


local_stt_manager = LocalSTTManager()
