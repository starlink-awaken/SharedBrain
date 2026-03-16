from collections.abc import Generator

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Execution.organs.llm.provider import LLMProvider as LLMProvider
from organs.D_Execution.organs.llm.provider import LLMRequest as LLMRequest
from organs.D_Execution.organs.llm.provider import LLMResponse as LLMResponse

with_llm_retry: Incomplete
BaseMembrane = object

class GeminiProvider(LLMProvider, BaseMembrane):
    @property
    def provider_name(self) -> str: ...
    @property
    def available_models(self) -> list[str]: ...
    def __init__(self, api_key: str | None = None) -> None: ...
    def is_available(self) -> bool: ...
    def generate(self, request: LLMRequest) -> LLMResponse: ...
    async def stream_generate(self, request) -> Generator[Incomplete]: ...
