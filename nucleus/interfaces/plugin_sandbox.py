"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: nucleus/interfaces
Summary: Subprocess-isolated plugin execution with timeout kill and EU limit enforcement.
Tags:
  - plugin
  - sandbox
  - subprocess
  - m5
Authority: nucleus/Z-Core/L2-Law/plugin-spec.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# PluginSandbox ≡ Module
# 内涵 ≝ {SandboxConfig, PluginSandbox}
# 外延 ≝ {e | e ∈ Nucleus ∧ uses(e, PluginSandbox)}
# 功能 ⊢ {Isolate_Execution, Enforce_Timeout, Parse_Result, Kill_On_Exceed}
# =============================================================================
from __future__ import annotations

import asyncio
import json
import logging
import os
import platform
import sys
import tempfile
from dataclasses import dataclass

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Memory-limit helper (called as subprocess preexec_fn on Linux)
# ---------------------------------------------------------------------------


def _set_memory_limit(memory_mb: int) -> None:  # pragma: no cover
    """Called in the subprocess (preexec_fn) to set memory limit.

    Only enforced on Linux via ``resource.RLIMIT_AS``.  On other platforms the
    call is a no-op so the sandbox degrades gracefully.
    """
    if platform.system() != "Linux":
        return
    import resource

    limit_bytes = memory_mb * 1024 * 1024
    try:
        resource.setrlimit(resource.RLIMIT_AS, (limit_bytes, limit_bytes))
    except (OSError, ValueError):
        pass  # best-effort


@dataclass
class SandboxConfig:
    """Configuration for :class:`PluginSandbox`.

    Attributes:
        timeout_seconds: Wall-clock limit per ``execute()`` call; process is
            SIGKILL'd on exceed.
        max_eu_cost: Maximum EU units permitted for a single invocation.  The
            sandbox checks ``result["eu_consumed"]`` post-execution.
        allow_network: Passed through to the runner as an env-var hint (best-effort).
        memory_limit_mb: Informational only; not enforced at the OS level.
    """

    timeout_seconds: float = 30.0
    max_eu_cost: float = 10.0
    allow_network: bool = True
    memory_limit_mb: int = 256  # enforced via RLIMIT_AS on Linux; best-effort elsewhere


class PluginSandbox:
    """Runs plugin ``execute()`` in a subprocess for fault isolation.

    The subprocess entry point is
    ``python3 -m nucleus.interfaces._plugin_runner <plugin_name> <task_file>``.
    Task data is passed via a temporary JSON file; results are read from stdout.

    Memory limit enforced via resource.RLIMIT_AS on Linux; best-effort on other platforms.

    Args:
        config: Sandbox resource limits.  Uses :class:`SandboxConfig` defaults
            if not provided.
        timeout_s: Wall-clock timeout in seconds.  When provided overrides
            ``config.timeout_seconds``.  Defaults to ``30.0``.
    """

    def __init__(
        self,
        config: SandboxConfig | None = None,
        *,
        timeout_s: float = 30.0,
    ) -> None:
        self.config = config or SandboxConfig()
        self.timeout_s: float = timeout_s
        # Keep config in sync so _execute_subprocess uses the right value.
        self.config.timeout_seconds = timeout_s

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def run(self, plugin_name: str, task: dict) -> dict:
        """Run plugin in a subprocess and return the result dict.

        Steps:

        1. Serialise *task* to a temporary JSON file.
        2. Spawn ``python3 -m nucleus.interfaces._plugin_runner <plugin_name> <task_file>``.
        3. Wait up to ``config.timeout_seconds``; SIGKILL on exceed.
        4. Parse stdout as JSON; validate ``eu_consumed`` against ``max_eu_cost``.

        Args:
            plugin_name: The kebab-case identifier of the plugin to run.
            task: Task dict passed verbatim to ``plugin.execute()``.

        Returns:
            Result dict: ``{success, output, error, eu_consumed}``.
        """
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".json",
            delete=False,
            prefix="bos_plugin_task_",
        ) as tmp:
            json.dump(task, tmp)
            task_path = tmp.name

        try:
            return await self._execute_subprocess(plugin_name, task_path)
        finally:
            try:
                os.unlink(task_path)
            except OSError:
                pass

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    async def _execute_subprocess(self, plugin_name: str, task_path: str) -> dict:
        """Spawn runner subprocess, enforce timeout, return parsed result."""
        cmd = self._build_runner_command(plugin_name, task_path)
        env = {**os.environ}
        if not self.config.allow_network:
            env["BOS_PLUGIN_NO_NETWORK"] = "1"

        # On Linux, enforce memory limit in the child process via RLIMIT_AS.
        _preexec_kwargs: dict = {}
        if platform.system() == "Linux":
            import functools

            _preexec_kwargs["preexec_fn"] = functools.partial(
                _set_memory_limit, self.config.memory_limit_mb
            )

        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=env,
                **_preexec_kwargs,
            )
        except Exception as exc:  # noqa: BLE001
            logger.error("Failed to spawn plugin runner for %r: %s", plugin_name, exc)
            return _error_result(f"spawn failed: {exc}")

        try:
            stdout_bytes, stderr_bytes = await asyncio.wait_for(
                proc.communicate(),
                timeout=self.config.timeout_seconds,
            )
        except asyncio.TimeoutError:
            try:
                proc.kill()
            except ProcessLookupError:
                pass
            logger.warning(
                "Plugin %r timed out after %.1fs",
                plugin_name,
                self.config.timeout_seconds,
            )
            return _error_result(
                f"timeout after {self.config.timeout_seconds}s"
            )

        stderr_text = stderr_bytes.decode(errors="replace").strip()
        if stderr_text:
            logger.debug("Plugin %r stderr: %s", plugin_name, stderr_text)

        stdout_text = stdout_bytes.decode(errors="replace").strip()
        if not stdout_text:
            code = proc.returncode
            return _error_result(f"runner exited {code} with empty stdout")

        try:
            result: dict = json.loads(stdout_text)
        except json.JSONDecodeError as exc:
            logger.error("Plugin %r produced invalid JSON: %s", plugin_name, exc)
            return _error_result("invalid JSON from runner")

        # EU cost guard
        eu = float(result.get("eu_consumed", 0.0))
        if eu > self.config.max_eu_cost:
            logger.warning(
                "Plugin %r consumed %.2f EU, exceeding limit %.2f",
                plugin_name,
                eu,
                self.config.max_eu_cost,
            )
            result["error"] = (
                f"eu_consumed {eu:.2f} exceeds sandbox limit {self.config.max_eu_cost:.2f}"
            )
            result["success"] = False

        return result

    def _build_runner_command(self, plugin_name: str, task_path: str) -> list[str]:
        """Build the subprocess argv list.

        Uses the same Python interpreter that is running the current process so
        that installed packages are available inside the sandbox.
        """
        return [
            sys.executable,
            "-m",
            "nucleus.interfaces._plugin_runner",
            plugin_name,
            task_path,
        ]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _error_result(error: str) -> dict:
    """Return a canonical failure result dict."""
    return {
        "success": False,
        "output": None,
        "error": error,
        "eu_consumed": 0.0,
    }
