"""Google AI Studio Gemini 2.5 Pro Text-to-Speech Provider (google-genai SDK)."""

import io
import os
import re
import subprocess
import time
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

from google import genai
from google.genai import types

from backend.app.config import settings
from backend.app.core.ffmpeg_utils import get_ffmpeg_binary
from backend.app.core.logging import logger
from backend.app.providers.base import BaseProvider


class GeminiTTSProvider(BaseProvider):
    """Natural Telugu-English voiceover synthesis via Google AI Studio Gemini 2.5 Pro/Flash TTS."""

    DEFAULT_MODEL = "gemini-2.5-pro-preview-tts"
    FALLBACK_MODEL = "gemini-2.5-flash-preview-tts"
    DEFAULT_VOICE = "Charon"  # Clear, warm male educator voice (also supports Kore, Puck, Zephyr, Aoede)
    _pro_exhausted_keys: Set[str] = set()
    _flash_exhausted_keys: Set[str] = set()

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        voice_name: Optional[str] = None,
    ) -> None:
        super().__init__("gemini_tts")
        self.api_key = (
            api_key
            or getattr(settings, "gemini_api_key", None)
            or os.getenv("GEMINI_API_KEY")
            or os.getenv("GOOGLE_API_KEY")
        )
        self.model = model or getattr(settings, "gemini_tts_model", self.DEFAULT_MODEL)
        self.voice_name = voice_name or getattr(settings, "gemini_tts_voice", self.DEFAULT_VOICE)
        self.last_used_model: str = self.model

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key and not self.api_key.startswith("mock_"))

    async def health_check(self) -> Dict[str, Any]:
        return {
            "provider": self.name,
            "status": "HEALTHY" if self.is_configured else "NOT_CONFIGURED",
            "model": self.model,
            "voice": self.voice_name,
            "has_key": self.is_configured,
        }

    @staticmethod
    def _pcm_to_wav_bytes(pcm_bytes: bytes, sample_rate: int = 24000, channels: int = 1, sampwidth: int = 2) -> bytes:
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(channels)
            wf.setsampwidth(sampwidth)
            wf.setframerate(sample_rate)
            wf.writeframes(pcm_bytes)
        return buf.getvalue()

    @staticmethod
    def _parse_rate_from_mime(mime_type: str) -> int:
        for part in (mime_type or "").split(";"):
            part = part.strip().lower()
            if part.startswith("rate="):
                try:
                    return int(part.split("=", 1)[1])
                except ValueError:
                    pass
        return 24000

    def synthesize_sync(
        self,
        text: str,
        output_path: str,
        style_prompt: str = "Speak warmly, energetically, and clearly like a friendly Telugu-English Python coding mentor:",
    ) -> str:
        """Call Google AI Studio Gemini 2.5 Pro TTS and save audio to output_path (MP3/WAV)."""
        if not self.is_configured:
            raise RuntimeError("GEMINI_API_KEY is not configured. Set GEMINI_API_KEY in .env from Google AI Studio.")

        client = genai.Client(api_key=self.api_key, http_options={"api_version": "v1beta"})
        prompt = f"{style_prompt}\n\n{text.strip()}"

        config = types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                        voice_name=self.voice_name
                    )
                )
            ),
        )

        key_id = self.api_key or ""
        if self.model == self.FALLBACK_MODEL and key_id in self._flash_exhausted_keys:
            raise RuntimeError("Gemini Flash TTS Free Tier daily quota (10 req/day) already exhausted for this key.")

        active_model = self.FALLBACK_MODEL if (self.model == self.DEFAULT_MODEL and key_id in self._pro_exhausted_keys) else self.model
        if active_model == self.FALLBACK_MODEL and key_id in self._flash_exhausted_keys:
            raise RuntimeError("Gemini TTS Free Tier quota exhausted (Pro limit=0, Flash 10 req/day exhausted) for this key.")
        response = None
        last_err: Optional[Exception] = None

        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=active_model,
                    contents=prompt,
                    config=config,
                )
                self.last_used_model = active_model
                break
            except Exception as err:
                last_err = err
                err_msg = str(err)
                is_quota = "RESOURCE_EXHAUSTED" in err_msg or "429" in err_msg
                is_daily = "PerDay" in err_msg or "limit: 0" in err_msg
                if active_model == self.DEFAULT_MODEL and is_quota:
                    if is_daily:
                        GeminiTTSProvider._pro_exhausted_keys.add(key_id)
                    if key_id in self._flash_exhausted_keys:
                        raise RuntimeError(f"Gemini Pro & Flash TTS Free Tier quotas exhausted: {err_msg}")
                    logger.warning(
                        f"[GeminiTTS] {active_model} quota/tier exhausted on current key. "
                        f"Switching to {self.FALLBACK_MODEL} with male voice {self.voice_name}..."
                    )
                    active_model = self.FALLBACK_MODEL
                    continue
                if is_quota and is_daily:
                    GeminiTTSProvider._flash_exhausted_keys.add(key_id)
                    raise RuntimeError(f"Gemini Flash TTS Free Tier daily limit (10/day) reached: {err_msg}")
                if is_quota and attempt < 2:
                    m = re.search(r"retry in (\d+(?:\.\d+)?)s", err_msg, re.IGNORECASE)
                    wait_sec = float(m.group(1)) + 2.0 if m else 20.0 * (attempt + 1)
                    if wait_sec > 90.0:
                        GeminiTTSProvider._flash_exhausted_keys.add(key_id)
                        raise RuntimeError(f"Gemini TTS retry window too long ({wait_sec:.0f}s): {err_msg}")
                    logger.warning(f"[GeminiTTS] RPM limit on {active_model}; waiting {wait_sec:.1f}s (attempt {attempt + 1}/3)...")
                    time.sleep(wait_sec)
                    continue
                raise

        if response is None:
            raise RuntimeError(f"Gemini TTS failed after retries: {last_err}")

        audio_bytes: Optional[bytes] = None
        mime_type = "audio/L16;rate=24000"
        candidates = getattr(response, "candidates", None) or []
        for cand in candidates:
            content = getattr(cand, "content", None)
            for part in (getattr(content, "parts", None) or []):
                inline = getattr(part, "inline_data", None)
                if inline and getattr(inline, "data", None):
                    audio_bytes = inline.data
                    mime_type = getattr(inline, "mime_type", mime_type) or mime_type
                    break
            if audio_bytes:
                break

        if not audio_bytes:
            raise RuntimeError(f"Gemini TTS ({self.model}) returned no inline audio data.")

        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        ffmpeg_bin = get_ffmpeg_binary()

        # Convert raw PCM/L16 or WAV into target extension (e.g. .mp3 or .wav) cleanly via FFmpeg
        is_pcm = "pcm" in mime_type.lower() or "l16" in mime_type.lower()
        wav_bytes = self._pcm_to_wav_bytes(audio_bytes, sample_rate=self._parse_rate_from_mime(mime_type)) if is_pcm else audio_bytes

        tmp_in = out.with_suffix(".gemini_raw.wav")
        tmp_in.write_bytes(wav_bytes)
        try:
            subprocess.run(
                [ffmpeg_bin, "-y", "-i", str(tmp_in), "-ar", "48000", "-ac", "2", str(out)],
                capture_output=True,
                check=True,
            )
        finally:
            if tmp_in.exists():
                tmp_in.unlink(missing_ok=True)

        logger.info(f"[GeminiTTS:{self.model}] Synthesized voiceover ({self.voice_name}): {out}")
        return str(out)

    @classmethod
    def synthesize_with_key_pool(
        cls,
        text: str,
        output_path: str,
        style_prompt: str = "Speak warmly, energetically, and clearly like a friendly Telugu-English Python coding mentor:",
        model: Optional[str] = None,
        voice_name: Optional[str] = None,
        keys: Optional[List[str]] = None,
        strict: bool = True,
        problem_title: str = "DSA Reel",
    ) -> Dict[str, Any]:
        """Loop across all configured Gemini API keys until one succeeds.

        If every key fails or hits quota and strict=True, sends an urgent SMTP email
        alert (when configured) and raises VoicePoolExhaustedError so video generation
        and Instagram posting halt cleanly.
        """
        from backend.app.dsa.alerts import VoicePoolExhaustedError, send_voice_exhausted_email

        candidate_keys = [k for k in (keys if keys is not None else settings.effective_gemini_api_keys) if k]
        errors: List[str] = []

        for idx, api_key in enumerate(candidate_keys, start=1):
            masked = f"...{api_key[-4:]}" if len(api_key) >= 4 else "***"
            provider = cls(api_key=api_key, model=model, voice_name=voice_name)
            try:
                out = provider.synthesize_sync(text=text, output_path=output_path, style_prompt=style_prompt)
                return {
                    "audio_path": out,
                    "key_index": idx,
                    "key_suffix": masked,
                    "model_used": provider.last_used_model,
                    "voice_used": provider.voice_name,
                }
            except Exception as exc:
                short_err = str(exc).splitlines()[0][:200]
                logger.warning(f"[GeminiTTSPool] Key #{idx} ({masked}) failed: {short_err}")
                errors.append(f"Key #{idx} ({masked}): {short_err}")

        if not candidate_keys:
            errors.append("No Gemini API keys configured in GEMINI_API_KEYS or GEMINI_API_KEY.")

        if strict:
            alert_result = send_voice_exhausted_email(
                problem_title=problem_title,
                error_details=errors,
                attempted_keys_count=len(candidate_keys),
            )
            raise VoicePoolExhaustedError(
                f"All {len(candidate_keys)} Gemini Voice API key(s) failed for '{problem_title}'. "
                f"Email alert sent={alert_result.get('email_sent')}. Halting video & post."
            )

        raise RuntimeError(f"All Gemini API keys failed: {errors}")

    async def synthesize(self, text: str, output_path: str, style_prompt: Optional[str] = None) -> str:
        """Async wrapper around synthesize_sync."""
        import asyncio
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            lambda: self.synthesize_sync(
                text=text,
                output_path=output_path,
                style_prompt=style_prompt or "Speak warmly, energetically, and clearly like a friendly Telugu-English Python coding mentor:",
            ),
        )
