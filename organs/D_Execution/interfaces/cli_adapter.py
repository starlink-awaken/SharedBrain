from __future__ import annotations

"""
---
Type: Interface
Status: ACTIVE
Layer: L3
Domain: D-Execution
Owner: '@Prime'
Created: '2026-03-09'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Cli Adapter ≡ CLI
# 内涵 ≝ {Cli, Adapter}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, CliAdapter)}
# 功能 ⊢ {Cli_Adapter, Init_Cli, Validate_Adapter}
# =============================================================================



import subprocess
from abc import abstractmethod
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    BaseMembrane = object  # type: ignore[misc,assignment]


class ICliAdapter(BaseMembrane):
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
