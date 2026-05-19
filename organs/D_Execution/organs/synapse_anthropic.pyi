from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

class AnthropicSynapse(BaseMembrane):
    api_key: Incomplete
    base_url: Incomplete
    version: str
    def __init__(self, api_key: str = ..., base_url: str = ...) -> None: ...
    def generate(
        self, model: str, prompt: str, system: str | None = None, max_tokens: int = 4096
    ) -> dict[str, Any]: ...
    def sync_to_gateway(self, model_list: list[str] | None = None) -> None: ...
    def validate_internal_state(self) -> bool: ...
