from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

__all__ = ["OllamaSynapse"]

class OllamaSynapse(BaseMembrane):
    host: Incomplete
    api_generate: Incomplete
    api_tags: Incomplete
    def __init__(self, host: str = "http://localhost:11434") -> None: ...
    def discover_models(self) -> list[dict[str, Any]]: ...
    def generate(
        self, model: str, prompt: str, system: str | None = None, options: dict | None = None
    ) -> dict[str, Any]: ...
    def sync_to_gateway(self) -> None: ...
    def validate_internal_state(self) -> bool: ...
