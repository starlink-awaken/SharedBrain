from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Execution.organs.llm.anthropic_provider import AnthropicProvider as AnthropicProvider
from organs.D_Execution.organs.llm.gemini_provider import GeminiProvider as GeminiProvider
from organs.D_Execution.organs.llm.openai_provider import OpenAIProvider as OpenAIProvider
from organs.D_Execution.organs.llm.provider import LLMProvider as LLMProvider
from organs.D_Execution.organs.llm.provider import MockLLMProvider as MockLLMProvider

class BaseMembrane:
    def __init__(self, *args: object, **kwargs: Any) -> None: ...

logger: Incomplete

class LLMProviderFactory(BaseMembrane):
    def __init__(self) -> None: ...
    def register_provider(
        self, name: str, provider: LLMProvider | type[LLMProvider], priority: int | None = None
    ) -> None: ...
    def get_provider(self, name: str) -> LLMProvider: ...
    def get_available_providers(self) -> list[str]: ...
    def get_best_available(self) -> LLMProvider: ...
    def get_all_providers(self) -> dict[str, LLMProvider]: ...

def get_default_factory() -> LLMProviderFactory: ...
