"""
Hybrid Cortex: Model Adapter Interface.
Location: 08-infrastructure/02-systems/cortex/hybrid/adapter.py
Description: Abstract base class for model adapters.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class ModelAdapter(ABC):
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        """Generate text from prompt."""
        pass

    @abstractmethod
    def get_metadata(self) -> Dict[str, Any]:
        """Return model metadata (name, type, cost)."""
        pass


class OllamaAdapter(ModelAdapter):
    def __init__(self, model_name: str = "llama3"):
        self.model_name = model_name

    def generate(self, prompt: str, **kwargs) -> str:
        # Mock implementation
        return f"[Local-Ollama] Processed: {prompt[:50]}..."

    def get_metadata(self) -> Dict[str, Any]:
        return {"name": self.model_name, "type": "local", "cost": 0.0}


class GeminiAdapter(ModelAdapter):
    def __init__(self, model_name: str = "gemini-1.5-pro"):
        self.model_name = model_name

    def generate(self, prompt: str, **kwargs) -> str:
        # Mock implementation
        return f"[Cloud-Gemini] Reasoned: {prompt[:50]}..."

    def get_metadata(self) -> Dict[str, Any]:
        return {"name": self.model_name, "type": "cloud", "cost": 1.0}
