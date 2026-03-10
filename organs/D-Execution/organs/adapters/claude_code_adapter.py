"""
---
Type: Adapter
Status: ACTIVE
Layer: L3
Domain: D-Execution
Owner: '@Prime'
Created: '2026-03-09'
---
"""

import os
import signal
import subprocess
import threading
import time
from typing import Any

from organs.D_Execution.interfaces.cli_adapter import ICliAdapter


class ClaudeCodeAdapter(ICliAdapter):
    def __init__(self):
        self._eu_check_interval = 30
        self._running_monitors: dict[int, threading.Thread] = {}

    def _eu_monitor_thread(self, process: subprocess.Popen, agent_id: str):
        while process.poll() is None:
            time.sleep(self._eu_check_interval)

    def spawn_process(self, persona: str, task_msg: str, mcp_server_url: str) -> subprocess.Popen:
        env = os.environ.copy()
        env["MCP_SERVER_URL"] = mcp_server_url
        env["BOS_PERSONA"] = persona
        env["BOS_TASK"] = task_msg

        cmd = ["claude", "--mcp-server", mcp_server_url, "-p", task_msg]

        return subprocess.Popen(
            cmd,
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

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
            except Exception:
                return False
