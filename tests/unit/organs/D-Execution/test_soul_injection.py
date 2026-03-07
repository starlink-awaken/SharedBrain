from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Unit tests for Phase 2C soul role-context injection into swarm worker
  subprocess environments.
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_SoulInjection ≡ Test
# 内涵 ≝ {Test, Soul, Injection, Subprocess}
# 外延 ≝ {e | e ∈ D-Execution ∧ tests(e, SoulInjection)}
# 功能 ⊢ {Inject_Soul_Env, Validate_Format, Thread_Safety, Clear_On_Exit}
# =============================================================================

import json
import subprocess
import sys
import threading
from collections.abc import Callable
from unittest.mock import MagicMock, patch

import pytest

# ---------------------------------------------------------------------------
# sys.path bootstrap — mirrors the pattern used in existing D-Execution tests
# ---------------------------------------------------------------------------
sys.path.insert(0, ".")
sys.path.insert(0, "organs/D-Execution/organs")
sys.path.insert(0, "organs/D-Execution/organs/engine")

# ---------------------------------------------------------------------------
# Imports under test
# ---------------------------------------------------------------------------
from nucleus.interfaces.swarm import WorkerHandle, WorkerState

try:
    from organs.D_Execution.organs.engine.hatcher import (
        Hatcher,
        HatchError,
        HatchTimeoutError,
    )
except ImportError:
    from hatcher import Hatcher, HatchError, HatchTimeoutError  # type: ignore[no-redef]

try:
    from organs.D_Execution.organs.swarm_lifecycle_manager import (
        SwarmLifecycleManager,
    )
except ImportError:
    from swarm_lifecycle_manager import SwarmLifecycleManager  # type: ignore[no-redef]

try:
    from organs.D_Gateway.organs.possession_manager import (
        PossessionManager,
        _soul_context_callbacks,
        register_soul_context_callback,
    )
    _HAS_POSSESSION_MANAGER = True
except ImportError:
    _HAS_POSSESSION_MANAGER = False


# ---------------------------------------------------------------------------
# Shared helpers / factories
# ---------------------------------------------------------------------------

_SAMPLE_SOUL_CONTEXT: dict = {
    "role_id": "role-guardian-001",
    "persona": "You are the Guardian — a sentinel of system integrity.",
    "capabilities": ["audit.read", "audit.write", "system.monitor"],
    "constraints": ["no_external_network", "read_only_production"],
}


def _spore(
    spore_id: str = "soul-test-spore",
    template: str = "echo '{TASK_PROMPT}'",
    env_whitelist: list[str] | None = None,
    hatch_timeout_s: float = 5.0,
) -> dict:
    """Return a minimal spore config dict."""
    return {
        "id": spore_id,
        "handler_type": "cli_subprocess",
        "cli_command_template": template,
        "capabilities": ["test.*"],
        "cost_class": "low",
        "default_eu_budget": 100.0,
        "hatch_timeout_s": hatch_timeout_s,
        "env_whitelist": env_whitelist or [],
    }


def _mock_popen(pid: int = 12345) -> MagicMock:
    """Return a MagicMock simulating a running subprocess.Popen."""
    proc = MagicMock()
    proc.pid = pid
    proc.poll.return_value = None  # still running
    proc.stdout = MagicMock()
    proc.stderr = MagicMock()
    proc.stdout.read.return_value = b""
    proc.stderr.read.return_value = b""
    return proc


def _make_minimal_soul_data(
    role_id: str = "role-test-001",
    persona: str = "Test persona",
    capabilities: list[str] | None = None,
    constraints: list[str] | None = None,
) -> dict:
    """Return minimal soul_data suitable for PossessionManager.enter_possession."""
    return {
        "identity": {
            "role_id": role_id,
            "persona": persona,
            "capabilities": capabilities or ["test.capability"],
        },
        "constraints": constraints or ["constraint-alpha"],
    }


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def hatcher() -> Hatcher:
    return Hatcher()


@pytest.fixture()
def mock_spore_registry():
    """Return a MagicMock SporeRegistry that always returns our test spore."""
    registry = MagicMock()
    registry.get_spore.return_value = _spore()
    registry.find_spore_by_capability.return_value = _spore()
    return registry


@pytest.fixture()
def mock_hatcher():
    """Return a MagicMock Hatcher for use with SwarmLifecycleManager."""
    h = MagicMock(spec=Hatcher)
    h.hatch.return_value = WorkerHandle(
        worker_id="worker_soul-test-spore_deadbeef",
        spore_id="soul-test-spore",
        pid=42000,
        state=WorkerState.ACTIVE,
        eu_budget=100.0,
        eu_consumed=0.0,
    )
    return h


@pytest.fixture()
def swarm_manager(mock_spore_registry, mock_hatcher) -> SwarmLifecycleManager:
    """Return a SwarmLifecycleManager with mocked dependencies."""
    return SwarmLifecycleManager(
        spore_registry=mock_spore_registry,
        hatcher=mock_hatcher,
    )


# ===========================================================================
# Tests — Hatcher.hatch() soul env injection
# ===========================================================================

class TestHatcherSoulInjection:
    """Verify that Hatcher merges BOS_SOUL_* env vars when soul_context provided."""

    def test_hatch_injects_soul_env_vars(self, hatcher: Hatcher) -> None:
        """subprocess env must contain all five BOS_SOUL_* keys when soul_context provided."""
        captured_env: dict | None = None

        def fake_popen(cmd, env, stdout, stderr):  # noqa: ANN001
            nonlocal captured_env
            captured_env = env
            return _mock_popen()

        with patch("subprocess.Popen", side_effect=fake_popen):
            hatcher.hatch(
                _spore(),
                task_prompt="test task",
                eu_budget=100.0,
                soul_context=_SAMPLE_SOUL_CONTEXT,
            )

        assert captured_env is not None, "subprocess.Popen was never called"
        assert "BOS_SOUL_ROLE_ID" in captured_env
        assert "BOS_SOUL_PERSONA" in captured_env
        assert "BOS_SOUL_CAPABILITIES" in captured_env
        assert "BOS_SOUL_CONSTRAINTS" in captured_env
        assert "BOS_SOUL_CONTEXT" in captured_env

    def test_hatch_no_soul_context_no_soul_vars(self, hatcher: Hatcher) -> None:
        """When soul_context is None, NO BOS_SOUL_* keys must appear in the env."""
        captured_env: dict | None = None

        def fake_popen(cmd, env, stdout, stderr):  # noqa: ANN001
            nonlocal captured_env
            captured_env = env
            return _mock_popen()

        with patch("subprocess.Popen", side_effect=fake_popen):
            hatcher.hatch(
                _spore(),
                task_prompt="test task",
                eu_budget=100.0,
                soul_context=None,
            )

        assert captured_env is not None
        soul_keys = [k for k in (captured_env or {}) if k.startswith("BOS_SOUL_")]
        assert soul_keys == [], f"Unexpected BOS_SOUL_* keys: {soul_keys}"

    def test_hatch_soul_env_format_capabilities_json(self, hatcher: Hatcher) -> None:
        """BOS_SOUL_CAPABILITIES must be a valid JSON array string."""
        captured_env: dict | None = None

        def fake_popen(cmd, env, stdout, stderr):  # noqa: ANN001
            nonlocal captured_env
            captured_env = env
            return _mock_popen()

        soul_ctx = {**_SAMPLE_SOUL_CONTEXT, "capabilities": ["audit.read", "system.monitor"]}

        with patch("subprocess.Popen", side_effect=fake_popen):
            hatcher.hatch(_spore(), "task", 100.0, soul_context=soul_ctx)

        caps_raw = (captured_env or {}).get("BOS_SOUL_CAPABILITIES", "")
        parsed = json.loads(caps_raw)
        assert isinstance(parsed, list), "BOS_SOUL_CAPABILITIES must decode to a list"
        assert parsed == ["audit.read", "system.monitor"]

    def test_hatch_soul_env_format_constraints_json(self, hatcher: Hatcher) -> None:
        """BOS_SOUL_CONSTRAINTS must be a valid JSON array string."""
        captured_env: dict | None = None

        def fake_popen(cmd, env, stdout, stderr):  # noqa: ANN001
            nonlocal captured_env
            captured_env = env
            return _mock_popen()

        soul_ctx = {**_SAMPLE_SOUL_CONTEXT, "constraints": ["no_external_network", "read_only_production"]}

        with patch("subprocess.Popen", side_effect=fake_popen):
            hatcher.hatch(_spore(), "task", 100.0, soul_context=soul_ctx)

        cons_raw = (captured_env or {}).get("BOS_SOUL_CONSTRAINTS", "")
        parsed = json.loads(cons_raw)
        assert isinstance(parsed, list)
        assert parsed == ["no_external_network", "read_only_production"]

    def test_hatch_soul_env_role_id_value(self, hatcher: Hatcher) -> None:
        """BOS_SOUL_ROLE_ID must exactly equal soul_context['role_id']."""
        captured_env: dict | None = None

        def fake_popen(cmd, env, stdout, stderr):  # noqa: ANN001
            nonlocal captured_env
            captured_env = env
            return _mock_popen()

        with patch("subprocess.Popen", side_effect=fake_popen):
            hatcher.hatch(_spore(), "task", 100.0, soul_context=_SAMPLE_SOUL_CONTEXT)

        assert (captured_env or {}).get("BOS_SOUL_ROLE_ID") == "role-guardian-001"

    def test_hatch_soul_context_partial_data(self, hatcher: Hatcher) -> None:
        """Missing keys in soul_context must gracefully default to empty string / array."""
        captured_env: dict | None = None

        def fake_popen(cmd, env, stdout, stderr):  # noqa: ANN001
            nonlocal captured_env
            captured_env = env
            return _mock_popen()

        partial_soul: dict = {"role_id": "partial-role"}  # no persona, capabilities, constraints

        with patch("subprocess.Popen", side_effect=fake_popen):
            hatcher.hatch(_spore(), "task", 100.0, soul_context=partial_soul)

        env = captured_env or {}
        assert env.get("BOS_SOUL_ROLE_ID") == "partial-role"
        assert env.get("BOS_SOUL_PERSONA") == ""
        assert json.loads(env.get("BOS_SOUL_CAPABILITIES", "null")) == []
        assert json.loads(env.get("BOS_SOUL_CONSTRAINTS", "null")) == []

    def test_hatch_soul_context_full_json_in_bos_soul_context(self, hatcher: Hatcher) -> None:
        """BOS_SOUL_CONTEXT must be a valid JSON encoding of the full soul_context dict."""
        captured_env: dict | None = None

        def fake_popen(cmd, env, stdout, stderr):  # noqa: ANN001
            nonlocal captured_env
            captured_env = env
            return _mock_popen()

        with patch("subprocess.Popen", side_effect=fake_popen):
            hatcher.hatch(_spore(), "task", 100.0, soul_context=_SAMPLE_SOUL_CONTEXT)

        raw = (captured_env or {}).get("BOS_SOUL_CONTEXT", "")
        decoded = json.loads(raw)
        assert decoded == _SAMPLE_SOUL_CONTEXT


# ===========================================================================
# Tests — SwarmLifecycleManager soul context management
# ===========================================================================

class TestSwarmManagerSoulContext:
    """Verify soul context flows from manager state into Hatcher.hatch calls."""

    def test_swarm_manager_set_soul_context_persists(
        self, swarm_manager: SwarmLifecycleManager
    ) -> None:
        """After set_soul_context(), _soul_context must equal the provided dict."""
        swarm_manager.set_soul_context(_SAMPLE_SOUL_CONTEXT)
        with swarm_manager._lock:
            stored = swarm_manager._soul_context
        assert stored == _SAMPLE_SOUL_CONTEXT

    def test_swarm_manager_hatch_passes_soul_context_to_hatcher(
        self,
        swarm_manager: SwarmLifecycleManager,
        mock_hatcher: MagicMock,
    ) -> None:
        """hatch() must forward the instance soul_context to Hatcher.hatch()."""
        swarm_manager.set_soul_context(_SAMPLE_SOUL_CONTEXT)
        swarm_manager.hatch("soul-test-spore", "do work", 100.0)

        mock_hatcher.hatch.assert_called_once()
        _args, kwargs = mock_hatcher.hatch.call_args
        assert kwargs.get("soul_context") == _SAMPLE_SOUL_CONTEXT

    def test_swarm_manager_spawn_passes_soul_context_to_hatcher(
        self,
        swarm_manager: SwarmLifecycleManager,
        mock_hatcher: MagicMock,
    ) -> None:
        """spawn() must forward the instance soul_context to Hatcher.hatch()."""
        swarm_manager.set_soul_context(_SAMPLE_SOUL_CONTEXT)
        swarm_manager.spawn("test.*", 100.0, "do work")

        mock_hatcher.hatch.assert_called_once()
        _args, kwargs = mock_hatcher.hatch.call_args
        assert kwargs.get("soul_context") == _SAMPLE_SOUL_CONTEXT

    def test_soul_context_clear_on_set_none(
        self,
        swarm_manager: SwarmLifecycleManager,
        mock_hatcher: MagicMock,
    ) -> None:
        """After set_soul_context(None), subsequent hatch passes soul_context=None."""
        swarm_manager.set_soul_context(_SAMPLE_SOUL_CONTEXT)
        swarm_manager.set_soul_context(None)
        swarm_manager.hatch("soul-test-spore", "do work", 100.0)

        mock_hatcher.hatch.assert_called_once()
        _args, kwargs = mock_hatcher.hatch.call_args
        assert kwargs.get("soul_context") is None

    def test_explicit_soul_context_overrides_instance_context(
        self,
        swarm_manager: SwarmLifecycleManager,
        mock_hatcher: MagicMock,
    ) -> None:
        """Explicit soul_context arg to hatch() takes precedence over set_soul_context()."""
        swarm_manager.set_soul_context(_SAMPLE_SOUL_CONTEXT)

        override_ctx: dict = {
            "role_id": "override-role",
            "persona": "Override persona",
            "capabilities": [],
            "constraints": [],
        }
        swarm_manager.hatch("soul-test-spore", "do work", 100.0, soul_context=override_ctx)

        _args, kwargs = mock_hatcher.hatch.call_args
        assert kwargs.get("soul_context") == override_ctx

    def test_soul_injection_thread_safe(
        self,
        mock_spore_registry: MagicMock,
    ) -> None:
        """Concurrent hatch() calls each receive their own soul context correctly.

        Creates a dedicated SwarmLifecycleManager with a custom Hatcher mock
        that records the soul_context kwarg on each call, then verifies that
        concurrently issued hatch() calls all carry the same pre-set context.
        """
        soul_contexts_seen: list[dict | None] = []
        lock = threading.Lock()

        def capturing_hatch(spore_config, task_prompt, eu_budget, soul_context=None):  # noqa: ANN001
            with lock:
                soul_contexts_seen.append(soul_context)
            return WorkerHandle(
                worker_id=f"worker_{id(threading.current_thread())}",
                spore_id=spore_config.get("id", "x"),
                pid=10000,
                state=WorkerState.ACTIVE,
                eu_budget=eu_budget,
            )

        thread_hatcher = MagicMock(spec=Hatcher)
        thread_hatcher.hatch.side_effect = capturing_hatch

        manager = SwarmLifecycleManager(
            spore_registry=mock_spore_registry,
            hatcher=thread_hatcher,
        )
        manager.set_soul_context(_SAMPLE_SOUL_CONTEXT)

        threads = [
            threading.Thread(target=manager.hatch, args=("soul-test-spore", f"task-{i}", 100.0))
            for i in range(8)
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=5.0)

        assert len(soul_contexts_seen) == 8, "Expected 8 hatch calls"
        for ctx in soul_contexts_seen:
            assert ctx == _SAMPLE_SOUL_CONTEXT, f"Thread received wrong soul_context: {ctx}"


# ===========================================================================
# Tests — PossessionManager → SwarmLifecycleManager callback wiring
# ===========================================================================

@pytest.mark.skipif(not _HAS_POSSESSION_MANAGER, reason="PossessionManager not importable")
class TestPossessionManagerSoulCallbacks:
    """Verify that enter/exit/evict possession fires soul-context callbacks."""

    def _fresh_possession_manager(self) -> PossessionManager:  # type: ignore[name-defined]
        return PossessionManager()

    def test_soul_context_clear_on_exit_possession(self) -> None:
        """After exit_possession(), the callback must be invoked with None."""
        received: list[dict | None] = []

        # Register a fresh callback — we must import register_soul_context_callback
        # and the module-level list directly to isolate this test.
        from organs.D_Gateway.organs.possession_manager import (
            _soul_context_callbacks,
        )
        from organs.D_Gateway.organs.possession_manager import (
            register_soul_context_callback as _reg,
        )

        # Snapshot the current callback count to clean up after the test
        before = len(_soul_context_callbacks)
        _reg(received.append)

        pm = self._fresh_possession_manager()
        soul_data = _make_minimal_soul_data()
        session = pm.enter_possession(soul_data)
        pm.exit_possession(session.session_id)

        # Remove the test callback to avoid polluting other tests
        try:
            from organs.D_Gateway.organs import possession_manager as _pm_mod
            with _pm_mod._soul_context_callbacks_lock:
                _pm_mod._soul_context_callbacks.remove(received.append)
        except (ValueError, AttributeError):
            pass

        # The callback must have been invoked twice: once with the context, once with None
        assert len(received) >= 2, f"Expected ≥2 callbacks, got: {received}"
        assert received[-1] is None, "Last callback value must be None after exit"

    def test_soul_context_set_on_enter_possession(self) -> None:
        """enter_possession() must invoke callbacks with the role_context dict."""
        received: list[dict | None] = []

        import organs.D_Gateway.organs.possession_manager as _pm_mod
        from organs.D_Gateway.organs.possession_manager import (
            register_soul_context_callback as _reg,
        )

        _reg(received.append)

        pm = self._fresh_possession_manager()
        soul_data = _make_minimal_soul_data(
            role_id="role-enter-test",
            persona="Enter test persona",
            capabilities=["cap.one"],
            constraints=["con.one"],
        )
        session = pm.enter_possession(soul_data)

        # Clean up
        try:
            with _pm_mod._soul_context_callbacks_lock:
                _pm_mod._soul_context_callbacks.remove(received.append)
        except (ValueError, AttributeError):
            pass
        try:
            pm.exit_possession(session.session_id)
        except Exception:  # noqa: BLE001
            pass

        assert len(received) >= 1
        first_ctx = received[0]
        assert first_ctx is not None
        assert first_ctx.get("role_id") == "role-enter-test"
        assert first_ctx.get("persona") == "Enter test persona"
        assert isinstance(first_ctx.get("capabilities"), list)
        assert isinstance(first_ctx.get("constraints"), list)
