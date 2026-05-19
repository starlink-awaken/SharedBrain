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
# Voice Session Manager ≡ Manager
# 内涵 ≝ {Voice, Session, Manager}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, VoiceSessionManager)}
# 功能 ⊢ {Voice_Session, Session_Manager, Manager_Init}
# =============================================================================

# ---
# domain: D-Voice
# layer: session
# status: active
# version: 1.0.0
# owner: '@Prime'
# authority: P6 voice I/O architecture
# ---
"""
Voice Session Manager — state machine for managing voice interaction sessions.

Handles:
- Session lifecycle (IDLE → LISTENING → PROCESSING → SPEAKING → IDLE)
- Continuous listening mode with VAD (Voice Activity Detection)
- Wake word detection (optional, pluggable)
- Speech → Intent routing through VoiceIntentDigestor
"""


import asyncio
import logging
import threading
import time
import uuid
from collections.abc import Callable
from enum import Enum
from typing import Any, Protocol

from .interfaces.voice_io import VoiceConfig, VoiceInputProvider, VoiceOutputProvider, VoiceResult

try:
    from organs.D_Continuity.organs.session.session_sync import SessionSync
except ImportError:
    SessionSync = None  # type: ignore

try:
    from organs.D_Continuity.organs.session.voice_session_particle_queue import (
        get_default_voice_session_particle_queue,
    )
except ImportError:
    get_default_voice_session_particle_queue = None  # type: ignore

try:
    from organs.D_Execution.organs import ResultBus
except ImportError:
    ResultBus = None  # type: ignore

_log = logging.getLogger(__name__)
_SESSION_REGISTRY_LOCK = threading.RLock()
_SESSION_REGISTRY: dict[str, Any] = {}
_VOICE_RESULT_BUS_RUNTIME_ERRORS = (OSError, RuntimeError, TimeoutError, ValueError)


class _IntentDigestorProtocol(Protocol):
    def ingest(self, text: str, context: dict[str, Any] | None = None) -> object: ...


class _WorkerDispatcherProtocol(Protocol):
    def dispatch_queued_particles(
        self,
        session_id: str,
        *,
        possession_session_manager: object | None = None,
    ) -> object: ...
    def record_execution_outcome(
        self,
        task_id: str,
        *,
        result: object | None = None,
        error: str | None = None,
    ) -> dict[str, object]: ...
    def consume_task_results(
        self,
        worker_id: str,
        *,
        task_id: str | None = None,
    ) -> list[dict[str, object]]: ...


class SessionState(Enum):
    """Voice session lifecycle states."""

    IDLE = "idle"
    LISTENING = "listening"
    PROCESSING = "processing"
    SPEAKING = "speaking"
    WAIT_SPEECH = "wait_speech"
    ERROR = "error"


class VoiceSessionManager:
    """
    Voice interaction state machine.

    Manages the full voice interaction loop:
    1. Wait for activation (wake word or manual)
    2. Listen for speech (continuous or single utterance)
    3. Transcribe audio
    4. Parse intent
    5. Execute response
    6. Speak response
    7. Return to idle

    Thread-safe: all public methods are safe to call from any thread.
    """

    def __init__(
        self,
        stt_provider: VoiceInputProvider | None = None,
        tts_provider: VoiceOutputProvider | None = None,
        intent_digestor: _IntentDigestorProtocol | None = None,
        config: VoiceConfig | None = None,
    ) -> None:
        self._session_id = str(uuid.uuid4())
        self._state = SessionState.IDLE
        self._state_lock = threading.RLock()
        self._config = config or VoiceConfig(provider_type="voice_session")

        # Providers
        self._stt = stt_provider
        self._tts = tts_provider
        self._intent_digestor = intent_digestor

        # Continuous listening
        self._continuous_mode = False
        self._continuous_thread: threading.Thread | None = None
        self._stop_continuous = threading.Event()

        # Wake word
        self._wake_word: str | None = None
        self._wake_callback: Callable[[], None] | None = None
        self._wake_lock = threading.Lock()

        # Audio buffer
        self._audio_buffer: list[bytes] = []
        self._buffer_lock = threading.Lock()

        # Session metadata
        self._turn_count = 0
        self._last_transcript = ""
        self._last_intent: dict[str, Any] | None = None
        self._last_handoff_result: dict[str, Any] | None = None
        self._created_at = time.time()

        # VAD (Voice Activity Detection) settings
        self._silence_threshold_db = config.metadata.get("silence_threshold_db", -40) if config else -40
        self._silence_duration_s = config.metadata.get("silence_duration_s", 1.5) if config else 1.5
        self._max_listen_seconds = config.metadata.get("max_listen_seconds", 30.0) if config else 30.0

        # Session persistence for multi-device sync
        self._session_sync = SessionSync() if SessionSync else None
        self._particle_queue = (
            get_default_voice_session_particle_queue()
            if get_default_voice_session_particle_queue
            else None
        )
        self._worker_dispatcher: _WorkerDispatcherProtocol | None = None
        self._possession_session_manager: object | None = None
        self._result_bus_subscriptions: set[tuple[str, str]] = set()
        with _SESSION_REGISTRY_LOCK:
            _SESSION_REGISTRY[self._session_id] = self

    # ─── State management ────────────────────────────────────────────────

    @property
    def state(self) -> SessionState:
        with self._state_lock:
            return self._state

    @property
    def session_id(self) -> str:
        return self._session_id

    @property
    def turn_count(self) -> int:
        return self._turn_count

    def _set_state(self, new_state: SessionState) -> None:
        with self._state_lock:
            old = self._state
            self._state = new_state
            _log.info("[VoiceSession] State transition: %s → %s", old.value, new_state.value)

    def _build_surface_context(
        self,
        overrides: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Build the explicit voice/control-plane context for this session."""
        metadata = dict(self._config.metadata or {})
        if overrides:
            for key, value in overrides.items():
                if value in (None, ""):
                    continue
                if metadata.get(key) in (None, ""):
                    metadata[key] = value
        context = {
            "session_id": self._session_id,
            "control_plane": str(metadata.get("control_plane", "voice")),
            "controller_session_id": str(metadata.get("controller_session_id", "")),
            "controller_node_id": str(metadata.get("controller_node_id", "")),
            "owner_id": str(metadata.get("owner_id", "")),
            "hive_id": str(metadata.get("hive_id", "")),
            "governance_scope": str(metadata.get("governance_scope", "")),
            "sovereignty_level": str(metadata.get("sovereignty_level", "")),
            "risk_tier": str(metadata.get("risk_tier", "standard")),
            "device_id": str(metadata.get("device_id", "")),
            "twin_id": str(metadata.get("twin_id", "")),
            "scope": str(metadata.get("scope", "")),
            "continuity_scope": str(metadata.get("continuity_scope", "")),
        }
        if metadata.get("source"):
            context["source"] = metadata["source"]
        return context

    def _persist_session_snapshot(
        self,
        *,
        continuity_overrides: dict[str, Any] | None = None,
        particle_id: str = "",
        handoff_result: dict[str, Any] | None = None,
    ) -> None:
        if self._session_sync is None or not self._session_id:
            return
        continuity_context = self._build_surface_context(continuity_overrides)
        state: dict[str, Any] = {
            "session_id": self._session_id,
            "state": self._state.value,
            "transcript": self._last_transcript,
            "particle_id": particle_id,
            "device_id": continuity_context.get("device_id"),
            "twin_id": continuity_context.get("twin_id"),
            "owner_id": continuity_context.get("owner_id"),
            "controller_session_id": continuity_context.get("controller_session_id"),
            "controller_node_id": continuity_context.get("controller_node_id"),
            "control_plane": continuity_context.get("control_plane"),
            "hive_id": continuity_context.get("hive_id"),
            "continuity_scope": continuity_context.get("continuity_scope")
            or continuity_context.get("scope"),
            "source_surface": "voice",
            "continuity_context": continuity_context,
        }
        if handoff_result is not None:
            state["handoff_result"] = dict(handoff_result)
        self._session_sync.save_session_state(state)

    def configure_execution_handoff(
        self,
        worker_dispatcher: _WorkerDispatcherProtocol | None,
        *,
        possession_session_manager: object | None = None,
    ) -> None:
        """Attach an optional live execution handoff bridge for queued particles."""
        self._worker_dispatcher = worker_dispatcher
        self._possession_session_manager = possession_session_manager

    def _store_handoff_result(self, result: dict[str, Any]) -> dict[str, Any]:
        stored = dict(result)
        with self._state_lock:
            self._last_handoff_result = stored
        return stored

    def _build_handoff_error_result(self, error: str) -> dict[str, Any]:
        pending = self._particle_queue.size(self._session_id) if self._particle_queue else 0
        return {
            "session_id": self._session_id,
            "dispatched": 0,
            "failed": pending,
            "pending": pending,
            "error": error,
        }

    def _subscribe_result_bus(self, task_id: str, worker_id: str) -> dict[str, Any] | None:
        if ResultBus is None or not task_id or not worker_id:
            return None
        key = (worker_id, task_id)
        if key in self._result_bus_subscriptions:
            return {
                "task_id": task_id,
                "worker_id": worker_id,
                "mode": "result_bus_callback",
                "subscribed": False,
                "reason": "already-subscribed",
            }

        def _callback(result: object, *, _worker_id: str = worker_id, _task_id: str = task_id) -> None:
            if str(getattr(result, "task_id", "")) != _task_id:
                return
            try:
                self.converge_result_bus_outcome(_worker_id, task_id=_task_id)
            except _VOICE_RESULT_BUS_RUNTIME_ERRORS as exc:
                _log.error("[VoiceSession] ResultBus callback convergence error: %s", exc)

        ResultBus.get_instance().subscribe(worker_id, _callback, task_id=task_id)
        self._result_bus_subscriptions.add(key)
        return {
            "task_id": task_id,
            "worker_id": worker_id,
            "mode": "result_bus_callback",
            "subscribed": True,
        }

    def _unsubscribe_result_bus(self, task_id: str, worker_id: str) -> bool:
        if ResultBus is None or not task_id or not worker_id:
            return False
        key = (worker_id, task_id)
        if key not in self._result_bus_subscriptions:
            return False
        self._result_bus_subscriptions.discard(key)
        return ResultBus.get_instance().unsubscribe_task(worker_id, task_id)

    def _unsubscribe_all_result_bus(self) -> None:
        subscriptions = list(self._result_bus_subscriptions)
        for worker_id, task_id in subscriptions:
            self._unsubscribe_result_bus(task_id, worker_id)

    def _subscribe_result_bus_for_handoff(
        self,
        handoff_result: dict[str, Any],
    ) -> dict[str, dict[str, Any]]:
        task_workers = handoff_result.get("task_workers", {})
        if not isinstance(task_workers, dict):
            return {}

        subscriptions: dict[str, dict[str, Any]] = {}
        for task_id, worker_id in task_workers.items():
            subscription = self._subscribe_result_bus(str(task_id), str(worker_id))
            if subscription is not None:
                subscriptions[str(task_id)] = subscription
        return subscriptions

    def _consume_live_handoff_task(self, task: asyncio.Task[dict[str, Any]]) -> None:
        try:
            result = task.result()
        except Exception as exc:  # noqa: BLE001
            _log.error("[VoiceSession] Live handoff task error: %s", exc)
            self._store_handoff_result(self._build_handoff_error_result(str(exc)))
            return
        if not isinstance(result, dict):
            self._store_handoff_result(self._build_handoff_error_result("invalid live handoff result"))
            return
        subscriptions = self._subscribe_result_bus_for_handoff(result)
        if subscriptions:
            result = dict(result)
            result["result_subscriptions"] = subscriptions
        self._store_handoff_result(result)

    def _dispatch_live_handoff(self) -> dict[str, Any] | None:
        if self._worker_dispatcher is None or not hasattr(
            self._worker_dispatcher, "dispatch_queued_particles"
        ):
            return None

        dispatch = self._worker_dispatcher.dispatch_queued_particles
        if self._possession_session_manager is None:
            coroutine = dispatch(self._session_id)
        else:
            coroutine = dispatch(
                self._session_id,
                possession_session_manager=self._possession_session_manager,
            )

        try:
            running_loop = asyncio.get_running_loop()
        except RuntimeError:
            try:
                result = asyncio.run(coroutine)
            except Exception as exc:  # noqa: BLE001
                _log.error("[VoiceSession] Live handoff dispatch error: %s", exc)
                result = self._build_handoff_error_result(str(exc))
            if not isinstance(result, dict):
                result = self._build_handoff_error_result("invalid live handoff result")
            subscriptions = self._subscribe_result_bus_for_handoff(result)
            if subscriptions:
                result = dict(result)
                result["result_subscriptions"] = subscriptions
            return {
                "dispatch_triggered": True,
                "dispatch_mode": "sync",
                "dispatch_result": self._store_handoff_result(result),
            }

        task = running_loop.create_task(coroutine)
        task.add_done_callback(self._consume_live_handoff_task)
        self._store_handoff_result(
            {
                "session_id": self._session_id,
                "dispatched": 0,
                "failed": 0,
                "pending": self._particle_queue.size(self._session_id) if self._particle_queue else 0,
                "scheduled": True,
                "dispatch_mode": "async",
            }
        )
        return {"dispatch_triggered": True, "dispatch_mode": "async"}

    def converge_execution_outcome(
        self,
        task_id: str,
        *,
        result: object | None = None,
        error: str | None = None,
    ) -> dict[str, Any]:
        if self._worker_dispatcher is None or not hasattr(
            self._worker_dispatcher, "record_execution_outcome"
        ):
            raise RuntimeError("execution outcome recorder unavailable")

        execution = self._worker_dispatcher.record_execution_outcome(
            task_id,
            result=result,
            error=error,
        )
        handoff_result = dict(self._last_handoff_result or {"session_id": self._session_id})
        handoff_result["task_id"] = task_id
        handoff_result["queue_depth"] = self._particle_queue.size(self._session_id) if self._particle_queue else 0
        handoff_result["execution"] = dict(execution)
        stored = self._store_handoff_result(handoff_result)

        if self._last_intent is not None and self._last_intent.get("particle_id") == task_id:
            handoff = dict(self._last_intent.get("handoff", {}))
            handoff["execution"] = dict(execution)
            self._last_intent["handoff"] = handoff
        worker_id = str(execution.get("worker_id", "")).strip()
        if worker_id:
            self._unsubscribe_result_bus(task_id, worker_id)

        self._persist_session_snapshot(
            particle_id=task_id,
            handoff_result=stored,
        )
        return stored

    def converge_result_bus_outcome(
        self,
        worker_id: str,
        *,
        task_id: str | None = None,
    ) -> dict[str, Any] | None:
        if self._worker_dispatcher is None or not hasattr(
            self._worker_dispatcher, "consume_task_results"
        ):
            raise RuntimeError("result bus convergence unavailable")

        resolved_task_id = task_id
        if resolved_task_id is None and self._last_intent is not None:
            resolved_task_id = str(self._last_intent.get("particle_id", "")).strip() or None
        if resolved_task_id is None:
            raise ValueError("task_id required when no live handoff particle is available")

        outcomes = self._worker_dispatcher.consume_task_results(
            worker_id,
            task_id=resolved_task_id,
        )
        if not outcomes:
            return None

        execution = dict(outcomes[-1])
        handoff_result = dict(self._last_handoff_result or {"session_id": self._session_id})
        handoff_result["task_id"] = resolved_task_id
        handoff_result["queue_depth"] = self._particle_queue.size(self._session_id) if self._particle_queue else 0
        handoff_result["execution"] = execution
        stored = self._store_handoff_result(handoff_result)

        if self._last_intent is not None and self._last_intent.get("particle_id") == resolved_task_id:
            handoff = dict(self._last_intent.get("handoff", {}))
            handoff["execution"] = execution
            self._last_intent["handoff"] = handoff
        self._unsubscribe_result_bus(resolved_task_id, worker_id)

        self._persist_session_snapshot(
            particle_id=resolved_task_id,
            handoff_result=stored,
        )
        return stored

    # ─── Wake word ────────────────────────────────────────────────────────

    def set_wake_word(self, word: str, callback: Callable[[], None] | None = None) -> None:
        """Register a wake word and optional callback."""
        with self._wake_lock:
            self._wake_word = word.lower().strip()
            self._wake_callback = callback
        _log.info("[VoiceSession] Wake word set: '%s'", self._wake_word)

    def check_wake_word(self, text: str) -> bool:
        """Check if text contains the wake word."""
        with self._wake_lock:
            if not self._wake_word:
                return False
            return self._wake_word in text.lower()

    # ─── Continuous listening ─────────────────────────────────────────────

    def start_continuous(self) -> None:
        """Start continuous listening mode in a background thread."""
        if self._continuous_mode:
            _log.warning("[VoiceSession] Continuous mode already running")
            return

        self._continuous_mode = True
        self._stop_continuous.clear()
        self._continuous_thread = threading.Thread(
            target=self._continuous_listen_loop,
            name=f"VoiceContinuous-{self._session_id[:8]}",
            daemon=True,
        )
        self._continuous_thread.start()
        _log.info("[VoiceSession] Continuous listening started")

    def stop_continuous(self) -> None:
        """Stop continuous listening mode."""
        if not self._continuous_mode:
            return
        self._continuous_mode = False
        self._stop_continuous.set()
        if self._continuous_thread:
            self._continuous_thread.join(timeout=5.0)
            self._continuous_thread = None
        _log.info("[VoiceSession] Continuous listening stopped")

    def _continuous_listen_loop(self) -> None:
        """Background loop for continuous listening with simple VAD."""
        while not self._stop_continuous.is_set():
            if self._state == SessionState.IDLE:
                self._set_state(SessionState.LISTENING)
                self._listen_for_speech()
            elif self._state == SessionState.WAIT_SPEECH:
                self._listen_for_speech()
            time.sleep(0.05)

    def _listen_for_speech(self) -> None:
        """Wait for speech input with silence detection."""
        silence_start: float | None = None
        audio_chunks: list[bytes] = []
        start_time = time.time()

        while not self._stop_continuous.is_set():
            # Check timeout
            if time.time() - start_time > self._max_listen_seconds:
                _log.debug("[VoiceSession] Listen timeout")
                self._set_state(SessionState.IDLE)
                return

            # Check for VAD-ready audio chunks
            if self._stt is not None and hasattr(self._stt, "get_audio_chunks"):
                chunks = self._stt.get_audio_chunks()
                if chunks:
                    silence_start = None
                    audio_chunks.extend(chunks)
                elif audio_chunks:
                    # Silence detected after speech
                    if silence_start is None:
                        silence_start = time.time()
                    elif time.time() - silence_start > self._silence_duration_s:
                        # End of utterance
                        self._process_audio(audio_chunks)
                        audio_chunks.clear()
                        silence_start = None

            time.sleep(0.01)

    def _process_audio(self, audio_chunks: list[bytes]) -> None:
        """Process collected audio chunks: transcribe → intent → respond."""
        if not audio_chunks:
            return

        self._set_state(SessionState.PROCESSING)

        try:
            # Concatenate audio chunks
            audio_data = b"".join(audio_chunks)

            # Transcribe
            if self._stt is not None:
                result: VoiceResult = self._stt.transcribe(audio_data)
            else:
                _log.warning("[VoiceSession] No STT provider configured")
                self._set_state(SessionState.ERROR)
                return

            text = result.text.strip()
            if not text:
                self._set_state(SessionState.IDLE)
                return

            self._last_transcript = text
            self._turn_count += 1
            _log.info("[VoiceSession] Turn %d: '%s'", self._turn_count, text[:80])

            # Parse intent
            result_metadata = dict(result.metadata or {})
            intent = self._parse_intent(text, context_overrides=result_metadata)
            self._last_intent = intent

            if self._particle_queue and intent.get("particle") is not None:
                try:
                    continuity_context = intent.get("continuity_context") or self._build_surface_context(
                        result_metadata
                    )
                    entry = self._particle_queue.enqueue_particle(
                        session_id=self._session_id,
                        particle=intent["particle"],
                        continuity_context=continuity_context,
                    )
                    intent["handoff"] = {
                        "queued": True,
                        "queue_depth": self._particle_queue.size(self._session_id),
                        "source_surface": entry.source_surface,
                    }
                    dispatch_status = self._dispatch_live_handoff()
                    if dispatch_status is not None:
                        intent["handoff"].update(dispatch_status)
                except Exception as exc:  # noqa: BLE001
                    _log.error("[VoiceSession] Queue handoff error: %s", exc)
                    intent["handoff"] = {"queued": False, "error": str(exc)}

            # When voice processing completes, persist session state for multi-device sync
            self._persist_session_snapshot(
                continuity_overrides=result_metadata,
                particle_id=intent.get("particle_id", ""),
                handoff_result=self._last_handoff_result,
            )

            # Speak response
            self._speak_response(intent)

        except Exception as exc:  # noqa: BLE001
            _log.error("[VoiceSession] Processing error: %s", exc)
            self._set_state(SessionState.ERROR)

    # ─── Single-turn interaction ──────────────────────────────────────────

    def listen_once(self) -> VoiceResult | None:
        """
        Perform a single listen-transcribe cycle.

        Returns:
            VoiceResult from transcription, or None if no audio captured.
        """
        if self._state not in (SessionState.IDLE, SessionState.WAIT_SPEECH):
            _log.warning("[VoiceSession] listen_once called in state %s", self._state.value)
            return None

        self._set_state(SessionState.LISTENING)

        try:
            if self._stt is None:
                _log.error("[VoiceSession] No STT provider")
                self._set_state(SessionState.ERROR)
                return None

            # Gather audio until silence
            silence_start: float | None = None
            audio_chunks: list[bytes] = []
            start_time = time.time()

            while True:
                if time.time() - start_time > self._max_listen_seconds:
                    break

                chunks = self._stt.get_audio_chunks()
                if chunks:
                    silence_start = None
                    audio_chunks.extend(chunks)
                elif audio_chunks:
                    if silence_start is None:
                        silence_start = time.time()
                    elif time.time() - silence_start > self._silence_duration_s:
                        break

                time.sleep(0.01)

            if not audio_chunks:
                self._set_state(SessionState.IDLE)
                return None

            audio_data = b"".join(audio_chunks)
            self._set_state(SessionState.PROCESSING)
            result: VoiceResult = self._stt.transcribe(audio_data)

            self._last_transcript = result.text
            self._turn_count += 1
            self._set_state(SessionState.IDLE)
            return result

        except Exception as exc:  # noqa: BLE001
            _log.error("[VoiceSession] listen_once error: %s", exc)
            self._set_state(SessionState.ERROR)
            return None

    # ─── Intent parsing ───────────────────────────────────────────────────

    def _parse_intent(
        self,
        text: str,
        *,
        context_overrides: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Parse transcribed text into an intent dict.

        Routes to VoiceIntentDigestor if available, otherwise returns
        a basic intent structure.
        """
        continuity_context = self._build_surface_context(context_overrides)
        if self._intent_digestor is not None:
            try:
                particle = self._intent_digestor.ingest(
                    text,
                    context=continuity_context,
                )
                stage = getattr(particle, "stage", "")
                normalized_stage = getattr(stage, "value", stage)
                return {
                    "raw_text": text,
                    "particle_id": particle.id,
                    "intent": particle.intent,
                    "stage": str(normalized_stage),
                    "particle": particle,
                    "continuity_context": continuity_context,
                }
            except Exception as exc:  # noqa: BLE001
                _log.warning("[VoiceSession] Intent digestor error: %s", exc)

        # Fallback: basic intent
        return {
            "raw_text": text,
            "particle_id": f"VOICE-{uuid.uuid4().hex[:8].upper()}",
            "intent": text,
            "stage": "ingested",
            "continuity_context": continuity_context,
        }

    # ─── TTS / Response ───────────────────────────────────────────────────

    def speak(self, text: str) -> None:
        """
        Synthesize and play text as speech.

        Args:
            text: Text to speak.
        """
        if self._state == SessionState.SPEAKING:
            _log.warning("[VoiceSession] Already speaking")
            return

        self._set_state(SessionState.SPEAKING)

        try:
            if self._tts is None:
                _log.warning("[VoiceSession] No TTS provider configured")
                self._set_state(SessionState.IDLE)
                return

            audio = self._tts.synthesize(text)
            if audio:
                self._tts.stream_audio(audio)
            self._set_state(SessionState.IDLE)

        except Exception as exc:  # noqa: BLE001
            _log.error("[VoiceSession] speak error: %s", exc)
            self._set_state(SessionState.ERROR)

    def _speak_response(self, intent: dict[str, Any]) -> None:
        """
        Speak a response for a parsed intent using real TTS.

        Uses the response_text from the IntentDigestor pipeline, or the
        original transcribed text as fallback. Raises NotImplementedError
        if neither is available.
        """
        # D-Execution IntentDigestor generates the actual response text
        response_text = (
            intent.get("response_text")
            or intent.get("text", "")
            or intent.get("raw_text", "")
            or intent.get("intent", "")
        ).strip()
        if not response_text:
            raise RuntimeError(
                f"[VoiceSession] No response text available for intent "
                f"'{intent.get('intent', 'unknown')}' — TTS cannot proceed."
            )
        self.speak(response_text)

    # ─── Session control ──────────────────────────────────────────────────

    def activate(self) -> None:
        """Activate session from idle (wake word or manual trigger)."""
        if self._state != SessionState.IDLE:
            return
        self._set_state(SessionState.WAIT_SPEECH)
        if self._wake_callback:
            try:
                self._wake_callback()
            except Exception as exc:  # noqa: BLE001
                _log.warning("[VoiceSession] Wake callback error: %s", exc)

    def reset(self) -> None:
        """Reset session to idle state and clear buffers."""
        self.stop_continuous()
        self._unsubscribe_all_result_bus()
        with self._state_lock:
            self._state = SessionState.IDLE
        with self._buffer_lock:
            self._audio_buffer.clear()
        self._last_transcript = ""
        self._last_intent = None
        _log.info("[VoiceSession] Session reset")

    def unregister_session(self) -> None:
        """Explicitly remove this session from the global registry.

        Call this when the session is no longer needed so it is not
        silently collected by GC.
        """
        with _SESSION_REGISTRY_LOCK:
            _SESSION_REGISTRY.pop(self._session_id, None)
        _log.info("[VoiceSession] Session %s unregistered", self._session_id)

    def get_session_info(self) -> dict[str, Any]:
        """Return current session metadata."""
        with self._state_lock:
            continuity_context = {}
            if self._last_intent is not None:
                raw_context = self._last_intent.get("continuity_context")
                if isinstance(raw_context, dict):
                    continuity_context = {
                        "session_id": str(raw_context.get("session_id", "")),
                        "controller_session_id": str(raw_context.get("controller_session_id", "")),
                        "controller_node_id": str(raw_context.get("controller_node_id", "")),
                        "control_plane": str(raw_context.get("control_plane", "")),
                        "owner_id": str(raw_context.get("owner_id", "")),
                        "hive_id": str(raw_context.get("hive_id", "")),
                        "device_id": str(raw_context.get("device_id", "")),
                        "twin_id": str(raw_context.get("twin_id", "")),
                        "source": str(raw_context.get("source", "")),
                        "scope": str(raw_context.get("scope", "")),
                        "continuity_scope": str(raw_context.get("continuity_scope", "")),
                    }
            surface_context = self._build_surface_context()
            surface_context = {
                "control_plane": str(surface_context.get("control_plane", "")),
                "controller_session_id": str(surface_context.get("controller_session_id", "")),
                "controller_node_id": str(surface_context.get("controller_node_id", "")),
                "owner_id": str(surface_context.get("owner_id", "")),
                "hive_id": str(surface_context.get("hive_id", "")),
                "governance_scope": str(surface_context.get("governance_scope", "")),
                "sovereignty_level": str(surface_context.get("sovereignty_level", "")),
                "risk_tier": str(surface_context.get("risk_tier", "")),
                "device_id": str(surface_context.get("device_id", "")),
                "twin_id": str(surface_context.get("twin_id", "")),
                "continuity_scope": str(surface_context.get("continuity_scope", "")),
            }
            last_handoff = dict(self._last_handoff_result) if self._last_handoff_result is not None else None
            last_response = None
            if isinstance(last_handoff, dict):
                execution = last_handoff.get("execution")
                if isinstance(execution, dict):
                    bus_result = execution.get("bus_result")
                    if isinstance(bus_result, dict) and str(bus_result.get("output", "")).strip():
                        last_response = {
                            "status": "completed",
                            "text": str(bus_result.get("output", "")),
                            "task_id": str(last_handoff.get("task_id", "")),
                            "worker_id": str(execution.get("worker_id", "")),
                            "source": "worker_result",
                        }
                    elif str(execution.get("error", "")).strip():
                        last_response = {
                            "status": "error",
                            "text": str(execution.get("error", "")),
                            "task_id": str(last_handoff.get("task_id", "")),
                            "worker_id": str(execution.get("worker_id", "")),
                            "source": "worker_result",
                        }

            return {
                "session_id": self._session_id,
                "state": self._state.value,
                "turn_count": self._turn_count,
                "continuous_mode": self._continuous_mode,
                "wake_word": self._wake_word,
                "last_transcript": self._last_transcript,
                "created_at": self._created_at,
                "uptime_seconds": round(time.time() - self._created_at, 3),
                "queue_depth": self._particle_queue.size(self._session_id) if self._particle_queue else 0,
                "last_handoff": last_handoff,
                "last_particle_id": (
                    str(self._last_intent.get("particle_id", "")) if self._last_intent is not None else ""
                ),
                "last_intent_stage": (
                    str(self._last_intent.get("stage", "")) if self._last_intent is not None else ""
                ),
                "continuity_context": continuity_context,
                "surface_context": surface_context,
                "last_response": last_response,
                "result_subscription_count": len(self._result_bus_subscriptions),
                "surface_role": "voice",
                "surface_classification": "session_runtime",
            }


def get_voice_session_snapshot(session_id: str) -> dict[str, Any] | None:
    with _SESSION_REGISTRY_LOCK:
        manager = _SESSION_REGISTRY.get(session_id)
    if manager is None:
        return None
    return manager.get_session_info()


def list_voice_session_snapshots() -> list[dict[str, Any]]:
    with _SESSION_REGISTRY_LOCK:
        managers = list(_SESSION_REGISTRY.values())
    snapshots = [manager.get_session_info() for manager in managers]
    snapshots.sort(key=lambda snapshot: float(snapshot.get("created_at", 0.0)), reverse=True)
    return snapshots


def unregister_voice_session(session_id: str) -> None:
    """Explicitly remove a session from the global registry by session_id."""
    with _SESSION_REGISTRY_LOCK:
        _SESSION_REGISTRY.pop(session_id, None)


__all__ = [
    "SessionState",
    "VoiceSessionManager",
    "get_voice_session_snapshot",
    "list_voice_session_snapshots",
    "unregister_voice_session",
]
