"""Genuine Indian English Female Text-to-Speech synthesis using edge-tts."""

import asyncio
import hashlib
import os
import re
from typing import Optional

import edge_tts

INDIAN_TTS_PROVIDER = "edge-tts"
INDIAN_TTS_LOCALE = "en-IN"
INDIAN_TTS_VOICE_ID = "en-IN-NeerjaExpressiveNeural"
INDIAN_TTS_RATE = "-12%"
INDIAN_TTS_PITCH = "+0Hz"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_TTS_CACHE_DIR = os.path.join(BASE_DIR, "database", "tts_cache")


class TTSError(RuntimeError):
    """Raised when the Indian English TTS provider cannot synthesize audio."""


def format_text_for_indian_speech(text: str) -> str:
    """Normalize technical notation so en-IN neural TTS pronounces terms clearly."""
    cleaned = str(text or "")
    cleaned = re.sub(r"\bCOGNIFY\b", "Cognify", cleaned)
    cleaned = cleaned.replace("**kwargs", "double star kwargs")
    cleaned = cleaned.replace("*args", "star args")
    cleaned = re.sub(r"O\(n\^2\)", "O of n squared", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"O\(log n\)", "O of log n", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"O\(1\)", "O of 1", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"O\(n\)", "O of n", cleaned, flags=re.IGNORECASE)
    cleaned = cleaned.replace("(==)", "double equals")
    cleaned = cleaned.replace("CI/CD", "C I C D")
    cleaned = cleaned.replace("A/B test", "A B test")
    cleaned = re.sub(r"\bROW_NUMBER\b", "row number", cleaned)
    cleaned = re.sub(r"\bDENSE_RANK\b", "dense rank", cleaned)
    cleaned = re.sub(r"\s*—\s*", ", ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def get_tts_cache_path(
    text: str,
    cache_dir: str = DEFAULT_TTS_CACHE_DIR,
    voice_id: str = INDIAN_TTS_VOICE_ID,
    rate: str = INDIAN_TTS_RATE,
) -> str:
    """Return a deterministic MP3 cache path for the exact voice, rate, and text."""
    payload = f"{INDIAN_TTS_PROVIDER}|{INDIAN_TTS_LOCALE}|{voice_id}|{rate}|{text}"
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]
    return os.path.join(cache_dir, f"{digest}.mp3")


async def _stream_edge_tts(
    spoken_text: str,
    voice_id: str = INDIAN_TTS_VOICE_ID,
    rate: str = INDIAN_TTS_RATE,
    pitch: str = INDIAN_TTS_PITCH,
) -> bytes:
    communicator = edge_tts.Communicate(
        spoken_text,
        voice=voice_id,
        rate=rate,
        pitch=pitch,
    )
    buffer = bytearray()
    async for chunk in communicator.stream():
        if chunk.get("type") == "audio" and chunk.get("data"):
            buffer.extend(chunk["data"])
    return bytes(buffer)


def synthesize_indian_speech(
    text: str,
    cache_dir: Optional[str] = DEFAULT_TTS_CACHE_DIR,
    use_cache: bool = True,
) -> bytes:
    """
    Synthesize natural Indian English female speech (en-IN-NeerjaExpressiveNeural).

    Raises TTSError on failure rather than falling back silently to a non-Indian voice.
    """
    spoken_text = format_text_for_indian_speech(text)
    if not spoken_text:
        raise TTSError("Cannot synthesize empty text.")

    cache_path = None
    if use_cache and cache_dir:
        os.makedirs(cache_dir, exist_ok=True)
        cache_path = get_tts_cache_path(spoken_text, cache_dir=cache_dir)
        if os.path.isfile(cache_path) and os.path.getsize(cache_path) > 0:
            with open(cache_path, "rb") as fh:
                return fh.read()

    try:
        audio_bytes = asyncio.run(_stream_edge_tts(spoken_text))
    except Exception as exc:
        raise TTSError(f"Indian English TTS generation failed: {exc}") from exc

    if not audio_bytes:
        raise TTSError("Indian English TTS returned empty audio.")

    if cache_path:
        try:
            with open(cache_path, "wb") as fh:
                fh.write(audio_bytes)
        except OSError:
            pass

    return audio_bytes
