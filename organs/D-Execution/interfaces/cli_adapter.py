"""
---
Type: Interface
Status: ACTIVE
Layer: L3
Domain: D-Execution
Owner: '@Prime'
Created: '2026-03-09'
---
"""
from __future__ import annotations

import subprocess
from abc import ABC, abstractmethod
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    BaseMembrane = object  # type: ignore[misc,assignment]


class ICliAdapter(ABC, BaseMembrane):
    @abstractmethod
    def spawn_process(
        self, persona: str, task_msg: str, mcp_server_url: str
    ) -> subprocess.Popen: ...

    @abstractmethod
    def inject_context(self, process: subprocess.Popen, context: dict[str, Any]) -> bool: ...

    @abstractmethod
    def parse_output(self, process: subprocess.Popen) -> str: ...

    @abstractmethod
    def send_halt(self, process: subprocess.Popen) -> bool: ...
