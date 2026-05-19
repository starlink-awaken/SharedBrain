from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Memory.organs.config import BosConfig as BosConfig
from organs.D_Memory.organs.holo_memory import MNode as MNode
from organs.D_Memory.organs.services.prompts import (
    MEMORY_SIFTER_SYSTEM_PROMPT as MEMORY_SIFTER_SYSTEM_PROMPT,
)
from organs.D_Memory.organs.services.prompts import (
    build_sifter_user_prompt as build_sifter_user_prompt,
)

class BaseMembrane:
    def __init__(self, *args: object, **kwargs: object) -> None: ...

class MemorySifter(BaseMembrane):
    proxy_model: Incomplete
    ollama_url: Incomplete
    api_endpoint: Incomplete
    def __init__(self, proxy_model: str = "qwen3.5:4b", ollama_url: str | None = None) -> None: ...
    async def sift(self, query: str, candidates: list[MNode]) -> list[MNode]: ...
    def report_outcome(self, nodes: list[MNode], success: bool, reward: float = 1.0) -> None: ...
