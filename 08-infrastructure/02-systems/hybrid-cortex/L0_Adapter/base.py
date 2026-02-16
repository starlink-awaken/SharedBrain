from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional


class LLMAdapter(ABC):
    @abstractmethod
    def generate(self, prompt: str, system_prompt: str = None, **kwargs) -> str:
        pass

    @abstractmethod
    def stream(self, prompt: str, system_prompt: str = None, **kwargs):
        pass

    @abstractmethod
    def count_tokens(self, text: str) -> int:
        pass
