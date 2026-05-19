from __future__ import annotations

"""
---
Type: Adapter
Status: ACTIVE
Layer: L3
Domain: D-Extension
Owner: '@Prime'
Created: '2026-03-09'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Claude Code Adapter ≡ Module
# 内涵 ≝ {Claude, Code, Adapter}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ClaudeCodeAdapter)}
# 功能 ⊢ {Claude_Code, Code_Adapter, Adapter_Init}
# =============================================================================



import asyncio
import os
import signal
import subprocess
import threading
import time
from typing import Any

Coordinator = None

from organs.D_Execution.interfaces.cli_adapter import ICliAdapter

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    BaseMembrane = object  # type: ignore[misc,assignment]


class ClaudeCodeAdapter(ICliAdapter, BaseMembrane):
    def __init__(self) -> None:
        super().__init__()
        self._eu_check_interval = 30
        self._running_monitors: dict[int, threading.Thread] = {}

    def _eu_monitor_thread(self, process: subprocess.Popen, agent_id: str) -> None:
        while process.poll() is None:
            time.sleep(self._eu_check_interval)
            balance = self._query_eu_balance()
            if balance is not None and balance <= 0:
                self.send_halt(process)
                break

    def _query_eu_balance(self) -> float | None:
        coordinator = Coordinator
        if coordinator is None:
            try:
                from execution_coordinator import Coordinator as runtime_coordinator
            except ImportError:
                return None
            coordinator = runtime_coordinator

        try:
            result = asyncio.run(coordinator.call("bos://economy/ledger/balance"))
        except (subprocess.SubprocessError, OSError):
            return None

        if isinstance(result, dict) and result.get("status") == "success":
            balance = result.get("balance")
            if isinstance(balance, (int, float)):
                return float(balance)
        return None

    def spawn_process(self, persona: str, task_msg: str, mcp_server_url: str) -> subprocess.Popen:
        env = os.environ.copy()
        env["MCP_SERVER_URL"] = mcp_server_url
        env["BOS_PERSONA"] = persona
        env["BOS_TASK"] = task_msg

        cmd = ["claude", "--mcp-server", mcp_server_url, "-p", task_msg]

        process = subprocess.Popen(
            cmd,
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        monitor = threading.Thread(
            target=self._eu_monitor_thread,
            args=(process, persona),
            daemon=True,
            name=f"claude-eu-monitor-{process.pid}",
        )
        monitor.start()
        self._running_monitors[process.pid] = monitor
        return process

    def inject_context(self, process: subprocess.Popen, context: dict[str, Any]) -> bool:
        if not context:
            return False

        context_str = "\n".join(f"{k}: {v}" for k, v in context.items())
        inject_msg = f"\n\n[BOS CONTEXT INJECTION]\n{context_str}\n[END CONTEXT]\n"

        try:
            process.stdin.write(inject_msg)
            process.stdin.flush()
            return True
        except (OSError, BrokenPipeError):
            return False

    def parse_output(self, process: subprocess.Popen) -> str:
        try:
            stdout, _ = process.communicate(timeout=60)
            return stdout
        except subprocess.TimeoutExpired:
            return ""

    def send_halt(self, process: subprocess.Popen) -> bool:
        try:
            pgid = os.getpgid(process.pid)
            os.killpg(pgid, signal.SIGTERM)
            return True
        except (ProcessLookupError, PermissionError):
            try:
                process.terminate()
                return True
            except OSError:
                return False
