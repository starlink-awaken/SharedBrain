from typing import Dict, Any, Optional
from L0_Adapter import LLMAdapter, MockAdapter, GeminiAdapter, OllamaAdapter, ClaudeAdapter


class Router:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.adapters: Dict[str, LLMAdapter] = {
            "mock": MockAdapter(),
            "gemini": GeminiAdapter(),
            "ollama": OllamaAdapter(),
            "claude": ClaudeAdapter(),
        }
        self.default_adapter = "mock"

    def route(self, request: Dict[str, Any]) -> LLMAdapter:
        privacy = request.get("privacy", "low")
        complexity = request.get("complexity", "low")

        print(f"[Router] Routing request: Privacy={privacy}, Complexity={complexity}")

        if privacy == "high":
            return self.adapters.get("ollama", self.adapters["mock"])

        if complexity == "high":
            return self.adapters.get("claude", self.adapters["gemini"])

        return self.adapters.get(self.default_adapter, self.adapters["mock"])
