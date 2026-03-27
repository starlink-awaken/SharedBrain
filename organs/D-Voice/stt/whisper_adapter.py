# ---
# domain: D-Voice
# layer: stt
# status: active
# version: 1.0.0
# owner: '@Prime'
# authority: P6 voice I/O architecture
# ---
"""
Whisper STT adapter — local-first speech-to-text using OpenAI Whisper.

Supports streaming chunked audio input.  Processes audio locally on-device
to preserve privacy.  Falls back gracefully if whisper is unavailable.
"""

from __future__ import annotations

import logging
from typing import Any

from ..interfaces.voice_io import VoiceConfig, VoiceResult

_log = logging.getLogger(__name__)

WhisperAvailable = True
_WhisperModel: Any = None
_fwhisper: Any = None

try:
    import whisper
except ImportError:
    try:
        import faster_whisper as fwhisper

        _fwhisper = fwhisper
    except ImportError:
        _log.warning(
            "Neither 'openai-whisper' nor 'faster-whisper' is installed. "
            "WhisperAdapter will return empty results."
        )
        WhisperAvailable = False


class WhisperAdapter:
    """
    Whisper-based STT adapter with streaming chunk support.

    Uses faster-whisper if available (faster), falls back to openai-whisper,
    and degrades gracefully to empty results if neither is installed.
    """

    def __init__(self, config: VoiceConfig | None = None) -> None:
        self._config = config or VoiceConfig(provider_type="whisper")
        self._model: Any = None
        self._buffer: list[bytes] = []
        self._model_loaded = False
        self._load_model()

    def _load_model(self) -> None:
        """Lazily load the Whisper model on first use."""
        if not WhisperAvailable:
            _log.info("Whisper libraries unavailable — running in dummy mode")
            return

        model_name = self._config.model_name or "base.en"
        try:
            if _fwhisper is not None:
                _log.info("Loading faster-whisper model: %s", model_name)
                self._model = _fwhisper.WhisperModel(
                    model_name,
                    device="auto",
                    compute_type="int8",
                )
            else:
                _log.info("Loading openai-whisper model: %s", model_name)
                self._model = whisper.load_model(model_name)
            self._model_loaded = True
        except Exception as exc:  # noqa: BLE001
            _log.error("Failed to load Whisper model '%s': %s", model_name, exc)
            self._model_loaded = False

    def transcribe(self, audio_data: bytes) -> VoiceResult:
        """
        Transcribe a full audio segment to text.

        Args:
            audio_data: Raw PCM audio bytes.

        Returns:
            VoiceResult with recognized text.
        """
        if not self._model_loaded or self._model is None:
            return VoiceResult(
                text="",
                confidence=0.0,
                language=self._config.language,
            )

        try:
            if _fwhisper is not None:
                import numpy as np

                audio_np = self._bytes_to_np(audio_data)
                segments, info = self._model.transcribe(
                    audio_np,
                    language=self._config.language,
                    beam_size=5,
                )
                text_parts = [seg.text for seg in segments]
                return VoiceResult(
                    text="".join(text_parts).strip(),
                    confidence=info.language_probability,
                    duration_seconds=info.duration,
                    language=info.language,
                )
            else:
                import numpy as np

                audio_np = self._bytes_to_np(audio_data)
                result = self._model.transcribe(
                    audio_np,
                    language=self._config.language,
                )
                return VoiceResult(
                    text=result["text"].strip(),
                    confidence=result.get("confidence", 0.0),
                    duration_seconds=result.get("duration", 0.0),
                    language=result.get("language", self._config.language),
                )
        except Exception as exc:  # noqa: BLE001
            _log.exception("Whisper transcription failed: %s", exc)
            return VoiceResult(
                text="",
                confidence=0.0,
                language=self._config.language,
            )

    def transcribe_chunk(self, audio_chunk: bytes) -> VoiceResult:
        """
        Process a streaming audio chunk.

        Buffers chunks internally. Call transcribe_buffer() to flush.

        Args:
            audio_chunk: Audio bytes from a stream.

        Returns:
            VoiceResult (may be empty if buffering mode is active).
        """
        self._buffer.append(audio_chunk)
        return VoiceResult(
            text="",
            confidence=0.0,
            language=self._config.language,
        )

    def transcribe_buffer(self) -> VoiceResult:
        """
        Transcribe all buffered audio chunks.

        Clears the buffer after transcription.

        Returns:
            VoiceResult from combined buffered audio.
        """
        if not self._buffer:
            return VoiceResult(
                text="",
                confidence=0.0,
                language=self._config.language,
            )
        combined = b"".join(self._buffer)
        self._buffer.clear()
        return self.transcribe(combined)

    def cleanup(self) -> None:
        """Release the Whisper model from memory."""
        if self._model is not None:
            del self._model
            self._model = None
            self._model_loaded = False
            _log.info("Whisper model unloaded")

    @staticmethod
    def _bytes_to_np(audio_bytes: bytes) -> "np.ndarray":
        """Convert PCM 16-bit audio bytes to a float32 numpy array."""
        import numpy as np

        int16_data = np.frombuffer(audio_bytes, dtype=np.int16)
        float32_data = int16_data.astype(np.float32) / 32768.0
        return float32_data


__all__ = ["WhisperAdapter"]
