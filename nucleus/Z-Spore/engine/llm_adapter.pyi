from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane as BaseMembrane

class BaseMembrane:
    def __init__(self, *args, **kwargs) -> None: ...

class LLMRateLimitExhausted(RuntimeError): ...

class StandardAdapter(BaseMembrane):
    api_key: Incomplete
    base_url: Incomplete
    model_name: Incomplete
    protocol: str
    def __init__(self, model_name=None) -> None: ...
    @property
    def is_mock(self) -> bool: ...
    def chat(
        self, prompt: str, context: list | None = None, schema: dict | None = None
    ) -> dict: ...

def get_default_adapter() -> StandardAdapter: ...

LLMAdapter = StandardAdapter
