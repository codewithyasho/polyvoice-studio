"""Security, validation, and feature integration tests for PolyVoice Studio."""

from __future__ import annotations

from pathlib import Path
from fastapi.testclient import TestClient

from studio.backend.main import app

client = TestClient(app)


def test_security_origin_guard_blocks_external_post():
    r = client.post(
        "/api/settings",
        headers={"Origin": "https://evil.example"},
        json={"groq_api_key": "gsk_should_block"},
    )
    assert r.status_code == 403


def test_security_path_traversal_blocked():
    r = client.get("/api/files/outputs/..%2Fsettings.json")
    assert r.status_code in (400, 404)


def test_security_upload_extension_and_empty_rejected():
    r_ext = client.post(
        "/api/stt/transcribe",
        files={"file": ("malware.exe", b"MZ1234", "application/octet-stream")},
        data={"engine": "whisper-tiny"},
    )
    assert r_ext.status_code == 400

    r_empty = client.post(
        "/api/stt/transcribe",
        files={"file": ("empty.wav", b"", "audio/wav")},
        data={"engine": "whisper-tiny"},
    )
    assert r_empty.status_code == 400


def test_validation_bounds_enforced():
    r = client.post(
        "/api/tts/generate",
        json={"text": "hello", "engine": "kokoro", "speed": 50.0},
    )
    assert r.status_code == 422


def test_unknown_api_route_returns_404_json():
    r = client.get("/api/nonexistent_route_xyz")
    assert r.status_code == 404
    assert r.json()["detail"] == "API route not found"


def test_prompt_to_speech_direct_marathi():
    r = client.post(
        "/api/prompt-to-speech",
        json={
            "prompt": "नमस्कार, ही प्रॉम्प्ट टू स्पीच चाचणी आहे.",
            "script_provider": "direct",
            "tts_engine": "mms-tts",
            "language": "mr",
            "generate_audio": True,
        },
    )
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["script"] == "नमस्कार, ही प्रॉम्प्ट टू स्पीच चाचणी आहे."
    assert data["audio"] is not None
    assert data["audio"]["duration"] > 0.5


def test_voice_conversion_chatterbox_vc():
    sample = next(Path("studio/data/outputs").glob("tts_*.wav"))
    voices = client.get("/api/voices").json()["voices"]
    target_id = voices[0]["id"] if voices else None
    with open(sample, "rb") as f:
        data = {"target_voice_id": target_id} if target_id else {}
        r = client.post(
            "/api/voice-conversion",
            files={"source_file": (sample.name, f, "audio/wav")},
            data=data,
        )
    assert r.status_code == 200, r.text
    out = r.json()
    assert out["engine"] == "chatterbox-vc"
    assert out["duration"] > 0.5


if __name__ == "__main__":
    test_security_origin_guard_blocks_external_post()
    test_security_path_traversal_blocked()
    test_security_upload_extension_and_empty_rejected()
    test_validation_bounds_enforced()
    test_unknown_api_route_returns_404_json()
    test_prompt_to_speech_direct_marathi()
    test_voice_conversion_chatterbox_vc()
    print("ALL SECURITY & FEATURE TESTS PASSED!")
