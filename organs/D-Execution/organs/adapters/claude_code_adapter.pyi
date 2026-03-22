import subprocess
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Execution.interfaces.cli_adapter import ICliAdapter as ICliAdapter

Coordinator: Incomplete
BaseMembrane = object

class ClaudeCodeAdapter(ICliAdapter, BaseMembrane):
    def __init__(self) -> None: ...
    def spawn_process(
        self, persona: str, task_msg: str, mcp_server_url: str
    ) -> subprocess.Popen: ...
    def inject_context(self, process: subprocess.Popen, context: dict[str, Any]) -> bool: ...
    def parse_output(self, process: subprocess.Popen) -> str: ...
    def send_halt(self, process: subprocess.Popen) -> bool: ...
