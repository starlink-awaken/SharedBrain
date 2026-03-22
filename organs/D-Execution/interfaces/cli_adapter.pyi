import abc
import subprocess
from abc import abstractmethod
from typing import Any

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

BaseMembrane = object

class ICliAdapter(BaseMembrane, metaclass=abc.ABCMeta):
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
