# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)
_PROJECT_ROOT = Path(__file__).resolve().parents[4]
_PYTHON_SANDBOX_RUNNER = """from __future__ import annotations
import json
import sys

from organs.D_Execution.organs.security_utils import safe_exec_sandbox


def _json_safe(value):
    try:
        json.dumps(value)
    except TypeError:
        return repr(value)
    return value


payload = json.loads(sys.stdin.read())
exec_result = safe_exec_sandbox(payload["code"], capture_stdout=True)
response = {
    "success": exec_result["success"],
    "output": exec_result["output"],
    "result": _json_safe(exec_result["result"]),
    "error": exec_result["error"],
}
sys.stdout.write(json.dumps(response))
"""


@dataclass
class LocalWorkerConfig:
    """Configuration for the local task worker."""

    poll_interval: float = 2.0
    max_concurrent: int = 4
    task_timeout: float = 120.0
    db_path: str = ""


class LocalWorker:
    """Lightweight local worker that polls TaskStore and executes tasks.

    Supports three task types dispatched via the ``type`` key inside
    the JSON-encoded ``intent`` field of a :class:`TaskRecord`:

    * ``shell``  – run a subprocess command
    * ``python`` – execute a Python snippet
    * ``echo``   – return the input verbatim (useful for testing)
    """

    def __init__(self, config: LocalWorkerConfig | None = None) -> None:
        self._config = config or LocalWorkerConfig()
        self._running = False
        self._semaphore = asyncio.Semaphore(self._config.max_concurrent)
        self._tasks: set[asyncio.Task[None]] = set()
        self._store: Any = None
        self._poll_task: asyncio.Task[None] | None = None

    # -- store access (lazy) ------------------------------------------------

    def _get_store(self) -> Any:
        if self._store is None:
            from organs.D_Execution.organs.engine.task_store import TaskStore

            db = self._config.db_path or ":memory:"
            self._store = TaskStore(db_path=db)
        return self._store

    @property
    def store(self) -> Any:
        return self._get_store()

    @store.setter
    def store(self, value: Any) -> None:
        self._store = value

    # -- lifecycle -----------------------------------------------------------

    async def start(self) -> None:
        """Start the worker polling loop."""
        self._running = True
        _log.info(
            "LocalWorker starting (poll=%.1fs, concurrency=%d)",
            self._config.poll_interval,
            self._config.max_concurrent,
        )
        self._poll_task = asyncio.create_task(self._poll_loop())

    async def stop(self) -> None:
        """Gracefully stop the worker."""
        self._running = False
        if self._poll_task:
            self._poll_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self._poll_task
        if self._tasks:
            await asyncio.gather(*self._tasks, return_exceptions=True)
        _log.info("LocalWorker stopped")

    # -- polling -------------------------------------------------------------

    async def _poll_loop(self) -> None:
        while self._running:
            try:
                await self._poll_and_execute()
            except (OSError, KeyError, ValueError):
                _log.exception("Error in poll cycle")
            await self._get_store().wait_for_task(timeout=self._config.poll_interval)

    async def _poll_and_execute(self) -> None:
        """Poll for pending and retryable tasks by priority and execute them."""
        from organs.D_Execution.organs.engine.task_store import TaskState

        store = self._get_store()

        available = self._config.max_concurrent - len(self._tasks)
        if available <= 0:
            return

        # First pick up retryable tasks whose next_retry_at has passed
        retryable = store.get_retryable_tasks()
        worker_id = f"local-{id(self)}"
        for record in retryable[:available]:
            store.transition(record.task_id, TaskState.running, worker_id=worker_id)
            intent, payload = self._parse_intent(record.intent)
            task = asyncio.create_task(
                self._run_task(record.task_id, intent, payload),
            )
            self._tasks.add(task)
            task.add_done_callback(self._tasks.discard)

        available = self._config.max_concurrent - len(self._tasks)
        for _ in range(available):
            record = store.claim_next_priority(worker_id)
            if record is None:
                break
            intent, payload = self._parse_intent(record.intent)
            task = asyncio.create_task(
                self._run_task(record.task_id, intent, payload),
            )
            self._tasks.add(task)
            task.add_done_callback(self._tasks.discard)

    # -- intent parsing ------------------------------------------------------

    @staticmethod
    def _parse_intent(raw: str) -> tuple[str, dict[str, Any]]:
        """Parse a JSON intent string into *(type, payload)*.

        Expected format: ``{"type": "shell", "command": "..."}``
        Falls back to treating the raw string as the type with an empty
        payload when the value is not valid JSON.
        """
        try:
            data = json.loads(raw)
            if isinstance(data, dict):
                task_type = data.pop("type", "echo")
                return task_type, data
        except (json.JSONDecodeError, TypeError):
            pass
        return raw, {}

    # -- execution -----------------------------------------------------------

    async def _run_task(self, task_id: str, intent: str, payload: dict[str, Any]) -> None:
        from organs.D_Execution.organs.engine.task_store import TaskState

        store = self._get_store()
        async with self._semaphore:
            try:
                result = await self._execute_task(task_id, intent, payload)
                store.transition(
                    task_id,
                    TaskState.completed,
                    result=json.dumps(result),
                )
            except (OSError, KeyError, ValueError, RuntimeError, TimeoutError) as exc:
                _log.error("Task %s failed: %s", task_id, exc)
                store.transition(task_id, TaskState.failed, error=str(exc))
                store.schedule_retry(task_id)

    async def _execute_task(
        self, task_id: str, intent: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        """Execute a single task based on its type."""
        _log.info("Executing task %s (type=%s)", task_id, intent)
        timeout = float(payload.pop("timeout", self._config.task_timeout))

        handlers: dict[str, Any] = {
            "shell": lambda: self._execute_shell(
                payload.get("command", ""),
                timeout,
            ),
            "python": lambda: self._execute_python(payload.get("code", ""), timeout),
            "echo": lambda: self._execute_echo(payload.get("message", "")),
        }

        handler = handlers.get(intent)
        if handler is None:
            msg = f"Unknown task type: {intent}"
            raise ValueError(msg)
        return await handler()

    async def _execute_shell(self, command: str, timeout: float) -> dict[str, Any]:
        """Execute a shell command via subprocess with timeout."""
        proc = await asyncio.create_subprocess_shell(
            command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(),
                timeout=timeout,
            )
        except TimeoutError:
            proc.kill()
            await proc.communicate()
            msg = f"Shell command timed out after {timeout}s"
            raise TimeoutError(msg) from None

        stdout_str = stdout.decode(errors="replace").strip() if stdout else ""
        stderr_str = stderr.decode(errors="replace").strip() if stderr else ""

        if proc.returncode != 0:
            msg = f"Command failed (rc={proc.returncode}): {stderr_str}"
            raise RuntimeError(msg)

        return {
            "stdout": stdout_str,
            "stderr": stderr_str,
            "returncode": proc.returncode,
        }

    async def _execute_python(self, code: str, timeout: float) -> dict[str, Any]:
        """Execute Python code in a sandboxed subprocess with timeout enforcement."""
        env = os.environ.copy()
        existing_pythonpath = env.get("PYTHONPATH")
        env["PYTHONPATH"] = (
            f"{_PROJECT_ROOT}{os.pathsep}{existing_pythonpath}"
            if existing_pythonpath
            else str(_PROJECT_ROOT)
        )
        proc = await asyncio.create_subprocess_exec(
            sys.executable,
            "-c",
            _PYTHON_SANDBOX_RUNNER,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(_PROJECT_ROOT),
            env=env,
        )
        payload = json.dumps({"code": code}).encode("utf-8")
        try:
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(payload),
                timeout=timeout,
            )
        except TimeoutError:
            proc.kill()
            await proc.communicate()
            msg = f"Python code timed out after {timeout}s"
            raise TimeoutError(msg) from None

        stdout_str = stdout.decode(errors="replace") if stdout else ""
        stderr_str = stderr.decode(errors="replace").strip() if stderr else ""
        if proc.returncode != 0:
            msg = stderr_str or stdout_str or "Python subprocess execution failed"
            raise RuntimeError(msg)

        try:
            exec_result = json.loads(stdout_str or "{}")
        except json.JSONDecodeError as exc:
            msg = f"Python execution returned invalid sandbox payload: {stdout_str}"
            raise RuntimeError(msg) from exc
        if not exec_result["success"]:
            msg = exec_result["error"] or "Python execution failed"
            raise RuntimeError(msg)
        return {
            "stdout": str(exec_result["output"]).strip(),
            "result": exec_result["result"],
        }

    async def _execute_echo(self, message: str) -> dict[str, Any]:
        """Simple echo handler for testing."""
        return {"echo": message}
