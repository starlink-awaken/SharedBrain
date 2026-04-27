import abc
from abc import abstractmethod
from dataclasses import dataclass
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

class BaseMembrane:
    def __init__(self, *args: object, **kwargs: Any) -> None: ...

@dataclass
class LLMResponse:
    text: str
    model: str
    provider: str
    tokens_used: int = ...
    latency_ms: float = ...
    cost_eu: float = ...
    error: str = ...

class LLMProvider(BaseMembrane, metaclass=abc.ABCMeta):
    @abstractmethod
    async def complete(
        self,
        prompt: str,
        *,
        model: str | None = None,
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> LLMResponse: ...
    @abstractmethod
    def is_available(self) -> bool: ...

class OllamaProvider(LLMProvider, BaseMembrane):
    def __init__(self) -> None: ...
    def is_available(self) -> bool: ...
    async def complete(
        self,
        prompt: str,
        *,
        model: str | None = None,
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> LLMResponse: ...

class OpenAIProvider(LLMProvider, BaseMembrane):
    def __init__(self) -> None: ...
    def is_available(self) -> bool: ...
    async def complete(
        self,
        prompt: str,
        *,
        model: str | None = None,
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> LLMResponse: ...

class AnthropicProvider(LLMProvider, BaseMembrane):
    def __init__(self) -> None: ...
    def is_available(self) -> bool: ...
    async def complete(
        self,
        prompt: str,
        *,
        model: str | None = None,
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> LLMResponse: ...

class GoogleGeminiProvider(LLMProvider, BaseMembrane):
    def __init__(self) -> None: ...
    def is_available(self) -> bool: ...
    async def complete(
        self,
        prompt: str,
        *,
        model: str | None = None,
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> LLMResponse: ...

class LLMProviderRegistry(BaseMembrane):
    def __init__(self) -> None: ...
    def register(self, name: str, provider: LLMProvider) -> None: ...
    def get(self, name: str) -> LLMProvider | None: ...
    def get_best(self, *, prefer_local: bool = True) -> LLMProvider: ...
    def list_available(self) -> list[str]: ...
    @classmethod
    def from_env(cls) -> LLMProviderRegistry: ...

def get_registry() -> LLMProviderRegistry: ...
