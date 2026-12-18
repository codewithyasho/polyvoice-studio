"""Chatterbox TTS, Multilingual V2/V3, Turbo, and Voice Conversion engine wrapper."""

from __future__ import annotations

import logging
import sys
import threading
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf

from ..config import CHATTERBOX_SRC_DIR
from .text_chunker import split_text_for_tts

logger = logging.getLogger(__name__)

# Ensure local cloned resemble-ai/chatterbox is importable
if CHATTERBOX_SRC_DIR.exists() and str(CHATTERBOX_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(CHATTERBOX_SRC_DIR))

CHATTERBOX_LANGUAGES = {
    "en": "English",
    "hi": "Hindi (हिन्दी)",
    "ar": "Arabic",
    "da": "Danish",
    "de": "German",
    "el": "Greek",
    "es": "Spanish",
    "fi": "Finnish",
    "fr": "French",
    "he": "Hebrew",
    "it": "Italian",
    "ja": "Japanese",
    "ko": "Korean",
    "ms": "Malay",
    "nl": "Dutch",
    "no": "Norwegian",
    "pl": "Polish",
    "pt": "Portuguese",
    "ru": "Russian",
    "sv": "Swedish",
    "sw": "Swahili",
    "tr": "Turkish",
    "zh": "Chinese",
}

TURBO_TAGS = [
    "[clear throat]",
    "[sigh]",
    "[shush]",
    "[cough]",
    "[groan]",
    "[sniff]",
    "[gasp]",
    "[chuckle]",
    "[laugh]",
]


class ChatterboxManager:
    """Lazy-loading manager for Chatterbox models (Multilingual V3/V2, English, Turbo, VC)."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._models: dict[str, Any] = {}

    def _device(self) -> str:
        import torch

        return "cuda" if torch.cuda.is_available() else "cpu"

    def _patch_f32_if_cpu(self, model: Any, device: str) -> None:
        if device != "cpu":
            return
        # Ensure all submodules run cleanly in float32 on CPU
        for attr in ("t3", "s3gen", "ve"):
            sub = getattr(model, attr, None)
            if sub is not None and hasattr(sub, "float"):
                sub.float()

    def _load_with_cpu_map(self, loader_fn):
        import torch

        device = self._device()
        if device == "cpu":
            orig_load = torch.load

            def _cpu_load(*args, **kwargs):
                kwargs.setdefault("map_location", "cpu")
                return orig_load(*args, **kwargs)

            torch.load = _cpu_load
            try:
                model = loader_fn(device)
            finally:
                torch.load = orig_load
        else:
            model = loader_fn(device)

        # Ensure eager attention for t3 transformer on CPU compatibility
        t3 = getattr(model, "t3", None)
        tfmr = getattr(t3, "tfmr", None) if t3 is not None else None
        if tfmr is not None and hasattr(tfmr, "config") and hasattr(tfmr.config, "_attn_implementation"):
            tfmr.config._attn_implementation = "eager"
            for layer in getattr(tfmr, "layers", []):
                if hasattr(layer, "self_attn"):
                    layer.self_attn._attn_implementation = "eager"

        self._patch_f32_if_cpu(model, device)
        return model

    def get_model(self, variant: str) -> Any:
        with self._lock:
            if variant in self._models:
                return self._models[variant]

            # Unload other Chatterbox models to keep RAM comfortable on 24GB CPU systems
            if len(self._models) >= 1:
                self._models.clear()

            logger.info("Loading Chatterbox variant: %s", variant)
            if variant == "multilingual-v3":
                from chatterbox.mtl_tts import ChatterboxMultilingualTTS

                model = self._load_with_cpu_map(
                    lambda dev: ChatterboxMultilingualTTS.from_pretrained(device=dev, t3_model="v3")
                )
            elif variant == "multilingual-v2":
                from chatterbox.mtl_tts import ChatterboxMultilingualTTS

                model = self._load_with_cpu_map(
                    lambda dev: ChatterboxMultilingualTTS.from_pretrained(device=dev, t3_model="v2")
                )
            elif variant == "english":
                from chatterbox.tts import ChatterboxTTS

                model = self._load_with_cpu_map(lambda dev: ChatterboxTTS.from_pretrained(device=dev))
            elif variant == "turbo":
                from chatterbox.tts_turbo import ChatterboxTurboTTS

                model = self._load_with_cpu_map(lambda dev: ChatterboxTurboTTS.from_pretrained(device=dev))
            elif variant == "vc":
                from chatterbox.models.s3gen import S3Gen
                from chatterbox.vc import ChatterboxVC
                from huggingface_hub import hf_hub_download

                def _load_vc(dev: str):
                    try:
                        s3_pt = hf_hub_download("ResembleAI/chatterbox", "s3gen.pt", local_files_only=True)
                        conds_pt = hf_hub_download("ResembleAI/chatterbox", "conds.pt", local_files_only=True)
                        import torch as _torch

                        map_loc = _torch.device("cpu") if dev in ("cpu", "mps") else None
                        states = _torch.load(conds_pt, map_location=map_loc)
                        s3gen = S3Gen()
                        s3gen.load_state_dict(_torch.load(s3_pt, map_location=map_loc, weights_only=True))
                        s3gen.to(dev).eval()
                        return ChatterboxVC(s3gen, dev, ref_dict=states.get("gen"))
                    except Exception:
                        return ChatterboxVC.from_pretrained(device=dev)

                model = self._load_with_cpu_map(_load_vc)
            else:
                raise ValueError(f"Unknown Chatterbox variant: {variant}")

            self._models[variant] = model
            return model

    def loaded_variants(self) -> list[str]:
        return list(self._models.keys())

    def unload_all(self) -> None:
        with self._lock:
            self._models.clear()

    def synthesize(
        self,
        text: str,
        output_path: Path,
        variant: str = "multilingual-v3",
        language: str = "en",
        audio_prompt_path: str | None = None,
        exaggeration: float = 0.5,
        cfg_weight: float = 0.5,
        temperature: float = 0.8,
        repetition_penalty: float = 1.4,
        seed: int | None = None,
    ) -> dict[str, Any]:
        import random
        import torch

        if seed is not None and seed > 0:
            torch.manual_seed(seed)
            random.seed(seed)
            np.random.seed(seed)

        # Chatterbox Multilingual supports 23 languages; if user asks for Marathi ('mr'),
        # Devanagari Hindi tokenizer ('hi') can attempt phonetic reading, though we warn in UI
        # and recommend MMS-TTS/Edge/Gemini for native Marathi.
        effective_lang = language
        if variant.startswith("multilingual") and language not in CHATTERBOX_LANGUAGES:
            effective_lang = "hi" if language == "mr" else "en"

        chunks = split_text_for_tts(text, max_chars=210)
        if not chunks:
            raise ValueError("Input text is empty.")

        with self._lock:
            model = self.get_model(variant)
            sr = int(getattr(model, "sr", 24000))

            # Condition voice once for multi-chunk synthesis so every sentence keeps the same voice
            prompt_for_chunk = audio_prompt_path
            if len(chunks) > 1 and audio_prompt_path and hasattr(model, "prepare_conditionals"):
                model.prepare_conditionals(audio_prompt_path, exaggeration=exaggeration)
                prompt_for_chunk = None

            audio_segments: list[np.ndarray] = []
            with torch.inference_mode():
                for idx, (chunk_text, pause_ms) in enumerate(chunks):
                    logger.info("[Chatterbox %s] Chunk %d/%d (%d chars)", variant, idx + 1, len(chunks), len(chunk_text))
                    if variant.startswith("multilingual"):
                        kwargs: dict[str, Any] = {
                            "language_id": effective_lang,
                            "exaggeration": exaggeration,
                            "cfg_weight": cfg_weight,
                            "temperature": temperature,
                            "repetition_penalty": repetition_penalty,
                        }
                        if prompt_for_chunk:
                            kwargs["audio_prompt_path"] = prompt_for_chunk
                        wav = model.generate(chunk_text, **kwargs)
                    elif variant == "turbo":
                        kwargs = {
                            "temperature": temperature,
                            "repetition_penalty": repetition_penalty,
                        }
                        if prompt_for_chunk:
                            kwargs["audio_prompt_path"] = prompt_for_chunk
                        wav = model.generate(chunk_text, **kwargs)
                    else:
                        kwargs = {
                            "exaggeration": exaggeration,
                            "cfg_weight": cfg_weight,
                            "temperature": temperature,
                            "repetition_penalty": repetition_penalty,
                        }
                        if prompt_for_chunk:
                            kwargs["audio_prompt_path"] = prompt_for_chunk
                        wav = model.generate(chunk_text, **kwargs)

                    seg = wav.squeeze().detach().cpu().numpy().astype(np.float32).reshape(-1)
                    if len(seg) > 0:
                        audio_segments.append(seg)
                        if pause_ms > 0:
                            audio_segments.append(np.zeros(int(sr * pause_ms / 1000), dtype=np.float32))

            if not audio_segments:
                raise RuntimeError("Chatterbox produced empty audio output.")
            audio = np.concatenate(audio_segments)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(output_path), audio, sr)
        return {
            "path": str(output_path),
            "sample_rate": sr,
            "duration": float(len(audio) / sr),
            "effective_language": effective_lang,
        }

    def convert_voice(
        self,
        source_audio_path: str,
        target_voice_path: str | None,
        output_path: Path,
    ) -> dict[str, Any]:
        import torch

        with self._lock:
            model = self.get_model("vc")
            with torch.inference_mode():
                wav = model.generate(
                    audio=source_audio_path,
                    target_voice_path=target_voice_path,
                )
            audio = wav.squeeze().detach().cpu().numpy().astype(np.float32)
            sr = int(getattr(model, "sr", 24000))
        output_path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(output_path), audio, sr)
        return {
            "path": str(output_path),
            "sample_rate": sr,
            "duration": float(len(audio) / sr),
        }


chatterbox_manager = ChatterboxManager()
