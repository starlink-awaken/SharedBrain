from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Tts Adapter ≡ Module
# 内涵 ≝ {Tts, Adapter}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TtsAdapter)}
# 功能 ⊢ {Tts_Adapter, Init_Tts, Validate_Adapter}
# =============================================================================

# ---
# domain: D-Voice
# layer: tts
# status: active
# version: 1.0.0
# owner: '@Prime'
# authority: P6 voice I/O architecture
# ---
"""
TTS Adapter implementations — concrete VoiceOutputProvider subclasses.

Supported providers:
- elevenlabs: ElevenLabs API (requires ELEVENLABS_API_KEY)
- google: Google Cloud Text-to-Speech
- azure: Azure Speech Services
"""


import logging
import os

from ..interfaces.base_voice import BaseVoiceOutput
from ..interfaces.voice_io import VoiceConfig

_log = logging.getLogger(__name__)


class ElevenLabsAdapter(BaseVoiceOutput):
    """
    ElevenLabs TTS adapter.

    Requires ELEVENLABS_API_KEY environment variable.
    Supports voice selection, model selection, and audio format options.
    """

    def __init__(self, config: VoiceConfig | None = None) -> None:
        super().__init__(config)
        self._api_key = os.environ.get("ELEVENLABS_API_KEY", "")
        self._voice_id = config.metadata.get("voice_id") if config else None
        self._model = config.metadata.get("model", "eleven_monolingual_v1") if config else "eleven_monolingual_v1"
        self._stability = config.metadata.get("stability", 0.5) if config else 0.5
        self._similarity_boost = config.metadata.get("similarity_boost", 0.75) if config else 0.75

    def synthesize(self, text: str) -> bytes:
        if not self._api_key:
            _log.warning("[ElevenLabsAdapter] ELEVENLABS_API_KEY not set, returning empty audio")
            return b""

        try:
            import json
            import urllib.request

            voice_id = self._voice_id or "21m00Tcm4TlvDq8ikWAM"
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"

            payload = json.dumps({
                "text": text,
                "model_id": self._model,
                "voice_settings": {
                    "stability": self._stability,
                    "similarity_boost": self._similarity_boost,
                },
            }).encode("utf-8")

            req = urllib.request.Request(
                url,
                data=payload,
                headers={
                    "Accept": "audio/mpeg",
                    "Content-Type": "application/json",
                    "xi-api-key": self._api_key,
                },
                method="POST",
            )

            with urllib.request.urlopen(req, timeout=self._config.timeout_seconds) as resp:
                return resp.read()

        except Exception as exc:  # noqa: BLE001
            _log.warning("[ElevenLabsAdapter] Synthesis failed: %s", exc)
            return b""

    def stream_audio(self, audio_data: bytes) -> None:
        """Stream audio to output device using simple playback."""
        if not audio_data:
            return
        try:
            import os as _os
            import subprocess
            import tempfile

            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as fh:
                fh.write(audio_data)
                tmp_path = fh.name

            try:
                subprocess.run(
                    ["afplay" if _os.uname().sysname == "Darwin" else "aplay", tmp_path],
                    capture_output=True,
                    timeout=60,
                )
            finally:
                try:
                    _os.unlink(tmp_path)
                except OSError:
                    pass
        except Exception as exc:  # noqa: BLE001
            _log.warning("[ElevenLabsAdapter] Playback failed: %s", exc)


class GoogleTTSAdapter(BaseVoiceOutput):
    """
    Google Cloud Text-to-Speech adapter.

    Requires google-cloud-texttospeech package and GOOGLE_APPLICATION_CREDENTIALS
    or valid credentials configured.
    """

    def __init__(self, config: VoiceConfig | None = None) -> None:
        super().__init__(config)
        self._language_code = config.language if config else "en-US"
        self._voice_name = config.metadata.get("voice_name") if config else "en-US-Neural2-J"
        self._speaking_rate = config.metadata.get("speaking_rate", 1.0) if config else 1.0
        self._sample_rate = config.sample_rate if config else 16000
        self._client = None

    def _get_client(self) -> object | None:
        if self._client is not None:
            return self._client
        try:
            _gcp = __import__("google.cloud.texttospeech", fromlist=["TextToSpeechClient"])
            self._client = _gcp.TextToSpeechClient()
            return self._client
        except ImportError:
            _log.warning("[GoogleTTSAdapter] google-cloud-texttospeech not installed")
            return None
        except Exception as exc:  # noqa: BLE001
            _log.warning("[GoogleTTSAdapter] Failed to create client: %s", exc)
            return None

    def synthesize(self, text: str) -> bytes:
        client = self._get_client()
        if client is None:
            return b""

        try:
            _gcp = __import__("google.cloud.texttospeech", fromlist=["SynthesisInput", "VoiceSelectionParams", "AudioConfig", "AudioEncoding"])
            synthesis_input = _gcp.SynthesisInput(text=text)
            voice = _gcp.VoiceSelectionParams(
                language_code=self._language_code,
                name=self._voice_name,
            )
            audio_config = _gcp.AudioConfig(
                audio_encoding=_gcp.AudioEncoding.LINEAR16,
                speaking_rate=self._speaking_rate,
                sample_rate_hertz=self._sample_rate,
            )
            response = client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config,
            )
            return response.audio_content

        except Exception as exc:  # noqa: BLE001
            _log.warning("[GoogleTTSAdapter] Synthesis failed: %s", exc)
            return b""

    def stream_audio(self, audio_data: bytes) -> None:
        if not audio_data:
            return
        try:
            import os as _os
            import subprocess
            import tempfile

            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as fh:
                fh.write(audio_data)
                tmp_path = fh.name

            try:
                subprocess.run(
                    ["afplay" if _os.uname().sysname == "Darwin" else "aplay", tmp_path],
                    capture_output=True,
                    timeout=60,
                )
            finally:
                try:
                    _os.unlink(tmp_path)
                except OSError:
                    pass
        except Exception as exc:  # noqa: BLE001
            _log.warning("[GoogleTTSAdapter] Playback failed: %s", exc)


class AzureTTSAdapter(BaseVoiceOutput):
    """
    Azure Speech Services TTS adapter.

    Requires azure.cognitiveservices.speech package and
    AZURE_SPEECH_KEY + AZURE_SPEECH_REGION environment variables.
    """

    def __init__(self, config: VoiceConfig | None = None) -> None:
        super().__init__(config)
        self._speech_key = os.environ.get("AZURE_SPEECH_KEY", "")
        self._region = os.environ.get("AZURE_SPEECH_REGION", "eastus")
        self._voice_name = config.metadata.get("voice_name") if config else "en-US-JennyNeural"
        self._speaking_rate = config.metadata.get("speaking_rate", 0) if config else 0

    def synthesize(self, text: str) -> bytes:
        if not self._speech_key:
            _log.warning("[AzureTTSAdapter] AZURE_SPEECH_KEY not set, returning empty audio")
            return b""

        try:
            import urllib.request

            url = f"https://{self._region}.tts.speech.microsoft.com/cognitiveservices/v1"

            payload = (
                f"<speak version='1.0' xml:lang='en-US'>"
                f"<voice name='{self._voice_name}'>{text}</voice></speak>"
            )
            payload_bytes = payload.encode("utf-8")

            req = urllib.request.Request(
                url,
                data=payload_bytes,
                headers={
                    "Ocp-Apim-Subscription-Key": self._speech_key,
                    "Content-Type": "application/ssml+xml",
                    "X-Microsoft-OutputFormat": "audio-16khz-32kbitrate-mono-mp3",
                },
                method="POST",
            )

            with urllib.request.urlopen(req, timeout=self._config.timeout_seconds) as resp:
                return resp.read()

        except Exception as exc:  # noqa: BLE001
            _log.warning("[AzureTTSAdapter] Synthesis failed: %s", exc)
            return b""

    def stream_audio(self, audio_data: bytes) -> None:
        if not audio_data:
            return
        try:
            import os as _os
            import subprocess
            import tempfile

            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as fh:
                fh.write(audio_data)
                tmp_path = fh.name

            try:
                subprocess.run(
                    ["afplay" if _os.uname().sysname == "Darwin" else "aplay", tmp_path],
                    capture_output=True,
                    timeout=60,
                )
            finally:
                try:
                    _os.unlink(tmp_path)
                except OSError:
                    pass
        except Exception as exc:  # noqa: BLE001
            _log.warning("[AzureTTSAdapter] Playback failed: %s", exc)


__all__ = [
    "AzureTTSAdapter",
    "BaseVoiceOutput",
    "ElevenLabsAdapter",
    "GoogleTTSAdapter",
]
