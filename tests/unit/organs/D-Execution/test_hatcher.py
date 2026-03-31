from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Comprehensive unit tests for Hatcher — subprocess spawning, env injection,
  timeout handling, SIGTERM/SIGKILL termination, and worker_id uniqueness.
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_Hatcher ≡ Test
# 内涵 ≝ {Test, Hatcher, Subprocess}
# 外延 ≝ {e | e ∈ D-Execution/engine ∧ tests(e, Hatcher)}
# 功能 ⊢ {Spawn, Inject, Timeout, Terminate}
# =============================================================================

import os
import signal
import subprocess
from unittest.mock import MagicMock, call, patch

import pytest

# ---------------------------------------------------------------------------
# Imports under test
# ---------------------------------------------------------------------------
from nucleus.Z_Spore.interfaces.swarm import WorkerHandle, WorkerState
from organs.D_Execution.organs.engine.hatcher import Hatcher, HatchError, HatchTimeoutError

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _spore(
    spore_id: str = "test-spore",
    template: str = "echo '{TASK_PROMPT}'",
    env_whitelist: list[str] | None = None,
    hatch_timeout_s: float = 5.0,
    handler_type: str = "cli_subprocess",
) -> dict:
    """Return a minimal spore config dict."""
    return {
        "id": spore_id,
        "handler_type": handler_type,
        "cli_command_template": template,
        "capabilities": ["test.*"],
        "cost_class": "low",
        "default_eu_budget": 100.0,
        "hatch_timeout_s": hatch_timeout_s,
        "env_whitelist": env_whitelist or [],
    }


def _mock_popen(pid: int = 99999, poll_return: int | None = None) -> MagicMock:
    """Return a MagicMock that simulates a running subprocess.Popen."""
    proc = MagicMock(spec=subprocess.Popen)
    proc.pid = pid
    proc.poll.return_value = poll_return  # None = still running
    proc.stdout = MagicMock()
    proc.stderr = MagicMock()
    proc.stdout.read.return_value = b""
    proc.stderr.read.return_value = b""
    return proc


# ---------------------------------------------------------------------------
# Fixture: fresh Hatcher with no real subprocesses
# ---------------------------------------------------------------------------


@pytest.fixture
def hatcher():
    """Return a Hatcher instance. BaseMembrane.initialize() is allowed to run."""
    return Hatcher()


# ===========================================================================
# 1. hatch() with cli_subprocess — happy path
# ===========================================================================


class TestHatchCliSubprocess:
    """Tests for the primary CLI subprocess hatch flow."""

    def test_hatch_starts_subprocess(self, hatcher):
        """hatch() with cli_subprocess calls subprocess.Popen."""
        mock_proc = _mock_popen(pid=55555)
        with patch("subprocess.Popen", return_value=mock_proc) as mock_popen:
            handle = hatcher.hatch(_spore(), "run this task", eu_budget=100.0)
        mock_popen.assert_called_once()
        assert handle is not None

    def test_hatch_returns_handle_with_active_state(self, hatcher):
        """hatch() returns a WorkerHandle with state == ACTIVE."""
        mock_proc = _mock_popen(pid=55556)
        with patch("subprocess.Popen", return_value=mock_proc):
            handle = hatcher.hatch(_spore(), "task", eu_budget=100.0)
        assert handle.state == WorkerState.ACTIVE

    def test_hatch_returns_handle_with_correct_pid(self, hatcher):
        """hatch() sets handle.pid to the actual subprocess PID."""
        mock_proc = _mock_popen(pid=77777)
        with patch("subprocess.Popen", return_value=mock_proc):
            handle = hatcher.hatch(_spore(), "task", eu_budget=100.0)
        assert handle.pid == 77777

    def test_hatch_stores_handle_internally(self, hatcher):
        """hatch() registers the returned handle in Hatcher._handles."""
        mock_proc = _mock_popen(pid=55557)
        with patch("subprocess.Popen", return_value=mock_proc):
            handle = hatcher.hatch(_spore(), "task", eu_budget=100.0)
        assert handle.worker_id in hatcher._handles

    def test_hatch_sets_correct_eu_budget(self, hatcher):
        """hatch() reflects the provided eu_budget on the WorkerHandle."""
        mock_proc = _mock_popen(pid=55558)
        with patch("subprocess.Popen", return_value=mock_proc):
            handle = hatcher.hatch(_spore(), "task", eu_budget=333.0)
        assert handle.eu_budget == 333.0


class TestHandleRegistrationHelpers:
    """Tests for shared Hatcher runtime bookkeeping helpers."""

    def test_register_handle_tracks_worker(self, hatcher):
        handle = _mock_popen(pid=42424)
        worker = hatcher._register_handle(
            WorkerHandle(
                worker_id="worker_register_1234",
                spore_id="register-spore",
                pid=handle.pid,
                state=WorkerState.ACTIVE,
                eu_budget=12.0,
            )
        )

        assert worker.worker_id in hatcher._handles
        assert hatcher._handles[worker.worker_id] is worker

    def test_register_internal_thread_runtime_tracks_thread_and_cancel_event(self, hatcher):
        worker = WorkerHandle(
            worker_id="worker_thread_register_1234",
            spore_id="thread-spore",
            pid=10101,
            state=WorkerState.ACTIVE,
            eu_budget=7.0,
        )
        thread = MagicMock()
        cancel_event = MagicMock()

        hatcher._register_internal_thread_runtime(worker, thread, cancel_event)

        assert hatcher._handles[worker.worker_id] is worker
        assert hatcher._threads[worker.worker_id] is thread
        assert hatcher._cancel_events[worker.worker_id] is cancel_event


# ===========================================================================
# 2. task_prompt injected into CLI command
# ===========================================================================


class TestTaskPromptInjection:
    """Tests that task_prompt is correctly injected into the CLI command."""

    def test_task_prompt_injected_into_command(self, hatcher):
        """The task_prompt replaces {TASK_PROMPT} placeholder in the command."""
        mock_proc = _mock_popen()
        captured_cmd = []

        def capture_popen(cmd, **kwargs):
            captured_cmd.extend(cmd)
            return mock_proc

        with patch("subprocess.Popen", side_effect=capture_popen):
            hatcher.hatch(
                _spore(template="myworker --task '{TASK_PROMPT}'"), "hello world", eu_budget=50.0
            )

        assert "hello world" in captured_cmd

    def test_task_prompt_without_quotes_injected(self, hatcher):
        """Unquoted {TASK_PROMPT} placeholder is also replaced correctly."""
        mock_proc = _mock_popen()
        captured_cmd = []

        def capture_popen(cmd, **kwargs):
            captured_cmd.extend(cmd)
            return mock_proc

        with patch("subprocess.Popen", side_effect=capture_popen):
            hatcher.hatch(_spore(template="myworker {TASK_PROMPT}"), "my-prompt", eu_budget=50.0)

        assert "my-prompt" in captured_cmd


# ===========================================================================
# 3. Env whitelist injection
# ===========================================================================


class TestEnvInjection:
    """Tests that only whitelisted env vars are passed to subprocess."""

    def test_only_whitelisted_env_vars_are_passed(self, hatcher):
        """Only env vars in env_whitelist are included in the subprocess env."""
        mock_proc = _mock_popen()
        captured_env: dict = {}

        def capture_popen(cmd, env=None, **kwargs):
            if env is not None:
                captured_env.update(env)
            return mock_proc

        with patch.dict(
            os.environ,
            {"MY_SECRET": "secret_value", "BOS_ROOT": "/test", "BOS_ECONOMY_DB": ":memory:"},
        ):
            with patch("subprocess.Popen", side_effect=capture_popen):
                hatcher.hatch(
                    _spore(env_whitelist=["BOS_ROOT"]),
                    "task",
                    eu_budget=50.0,
                )

        assert "BOS_ROOT" in captured_env
        assert "MY_SECRET" not in captured_env

    def test_path_always_included_in_env(self, hatcher):
        """PATH is always injected even when not in env_whitelist."""
        mock_proc = _mock_popen()
        captured_env: dict = {}

        def capture_popen(cmd, env=None, **kwargs):
            if env is not None:
                captured_env.update(env)
            return mock_proc

        with patch("subprocess.Popen", side_effect=capture_popen):
            hatcher.hatch(_spore(env_whitelist=[]), "task", eu_budget=50.0)

        # PATH should always be present
        assert "PATH" in captured_env


# ===========================================================================
# 4. Timeout and immediate-exit error paths
# ===========================================================================


class TestHatchErrors:
    """Tests for HatchTimeoutError and HatchError error conditions."""

    def test_hatch_times_out_raises_hatch_timeout_error(self, hatcher):
        """hatch() raises HatchTimeoutError when process does not start in time."""
        # A process that always reports poll() = None but we set hatch_timeout_s = 0
        mock_proc = _mock_popen()
        # Make poll() always return None (running) but timeout is 0
        mock_proc.poll.return_value = None

        spore = _spore(hatch_timeout_s=0.0)

        with patch("subprocess.Popen", return_value=mock_proc):
            with patch("time.monotonic", side_effect=[0.0, 999.0]):  # deadline immediately exceeded
                with pytest.raises(HatchTimeoutError):
                    hatcher.hatch(spore, "task", eu_budget=50.0)

    def test_hatch_process_exits_immediately_raises_hatch_error(self, hatcher):
        """hatch() raises HatchError when the process exits immediately (rc != None)."""
        mock_proc = _mock_popen(pid=12321)
        mock_proc.poll.return_value = 1  # immediately exited with error code

        with patch("subprocess.Popen", return_value=mock_proc):
            with pytest.raises(HatchError):
                hatcher.hatch(_spore(), "task", eu_budget=50.0)

    def test_hatch_binary_not_found_raises_hatch_error(self, hatcher):
        """hatch() raises HatchError when Popen raises FileNotFoundError."""
        with patch("subprocess.Popen", side_effect=FileNotFoundError("no such file")):
            with pytest.raises(HatchError):
                hatcher.hatch(
                    _spore(template="nonexistent_binary '{TASK_PROMPT}'"), "task", eu_budget=50.0
                )


# ===========================================================================
# 5. internal_thread handler_type now implemented — verify it does NOT raise
# ===========================================================================


class TestUnsupportedHandlerType:
    """Tests for handler_type dispatch."""

    def test_internal_thread_handler_raises_value_error(self, hatcher):
        """hatch() with handler_type='internal_thread' now succeeds (Phase 3A implemented).

        The old behaviour (raising ValueError) is superseded.  This test is
        retained under the original name to preserve test-suite stability and
        documents the Phase 3A contract: internal_thread must NOT raise.
        """
        from organs.D_Execution.organs.engine.result_bus import ResultBus  # noqa: PLC0415

        ResultBus.reset_instance()
        spore = _spore(handler_type="internal_thread")
        # Should not raise — internal_thread is now a supported handler_type
        handle = hatcher.hatch(spore, "task", eu_budget=50.0)
        assert handle.state.value == "ACTIVE"
        ResultBus.reset_instance()

    def test_truly_unsupported_handler_type_raises_value_error(self, hatcher):
        """hatch() with a genuinely unsupported handler_type raises ValueError."""
        spore = _spore(handler_type="telepathy_subprocess")
        with pytest.raises(ValueError, match="telepathy_subprocess"):
            hatcher.hatch(spore, "task", eu_budget=50.0)


# ===========================================================================
# 6. terminate()
# ===========================================================================


class TestTerminate:
    """Tests for Hatcher.terminate() — SIGTERM→SIGKILL sequence."""

    def test_terminate_sends_sigterm(self, hatcher):
        """terminate() sends SIGTERM to the worker's process first."""
        mock_proc = _mock_popen(pid=88888)
        with patch("subprocess.Popen", return_value=mock_proc):
            handle = hatcher.hatch(_spore(), "task", eu_budget=50.0)

        hatcher.terminate(handle.worker_id)
        mock_proc.send_signal.assert_any_call(signal.SIGTERM)

    def test_terminate_sends_sigkill_if_process_does_not_exit(self, hatcher):
        """terminate() escalates to SIGKILL if process ignores SIGTERM."""
        mock_proc = _mock_popen(pid=88889)
        mock_proc.wait.side_effect = [subprocess.TimeoutExpired(cmd="x", timeout=5.0), None]

        with patch("subprocess.Popen", return_value=mock_proc):
            handle = hatcher.hatch(_spore(), "task", eu_budget=50.0)

        hatcher.terminate(handle.worker_id)
        kill_calls = [c for c in mock_proc.send_signal.call_args_list if c == call(signal.SIGKILL)]
        assert len(kill_calls) >= 1

    def test_terminate_unknown_worker_id_raises_key_error(self, hatcher):
        """terminate() raises KeyError for an unknown worker_id."""
        with pytest.raises(KeyError):
            hatcher.terminate("totally-unknown-worker-id")

    def test_terminate_already_exited_process_is_no_op(self, hatcher):
        """terminate() is a no-op if the process has already exited."""
        # First, hatch with a running process (poll=None)
        mock_proc = _mock_popen(pid=88890)
        mock_proc.poll.return_value = None  # running during hatch

        with patch("subprocess.Popen", return_value=mock_proc):
            handle = hatcher.hatch(_spore(), "task", eu_budget=50.0)

        # Now simulate the process has already exited before terminate() is called
        mock_proc.poll.return_value = 0  # exited

        # Should not raise, send_signal should NOT be called
        hatcher.terminate(handle.worker_id)
        mock_proc.send_signal.assert_not_called()


# ===========================================================================
# 7. worker_id uniqueness
# ===========================================================================


class TestWorkerIdUniqueness:
    """Tests that each hatch() call generates a unique worker_id."""

    def test_hatch_generates_unique_worker_id_per_call(self, hatcher):
        """Each call to hatch() produces a different worker_id."""
        mock_proc_a = _mock_popen(pid=11111)
        mock_proc_b = _mock_popen(pid=22222)

        with patch("subprocess.Popen", side_effect=[mock_proc_a, mock_proc_b]):
            handle_a = hatcher.hatch(_spore(), "task a", eu_budget=50.0)
            handle_b = hatcher.hatch(_spore(), "task b", eu_budget=50.0)

        assert handle_a.worker_id != handle_b.worker_id
