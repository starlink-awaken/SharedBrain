"""
Hybrid Cortex: Model Router.
Location: 08-infrastructure/02-systems/cortex/hybrid/router.py
Description: Routes prompts to appropriate model based on criteria.
"""

from typing import Dict, Any

try:
    from adapter import ModelAdapter, OllamaAdapter, GeminiAdapter
except ImportError:
    import sys
    import os

    sys.path.append(os.path.dirname(__file__))
    from adapter import ModelAdapter, OllamaAdapter, GeminiAdapter


class ModelRouter:
    def __init__(self):
        self.local = OllamaAdapter()
        self.cloud = GeminiAdapter()

    def route(self, prompt: str, context: Dict[str, Any] = {}) -> ModelAdapter:
        """
        Decide which model to use.
        """
        # 1. Privacy Check
        if self._contains_sensitive_data(prompt):
            print("[Router] Sensitive data detected -> Routing to LOCAL")
            return self.local

        # 2. Complexity Check
        if self._is_complex_task(prompt):
            print("[Router] Complex task detected -> Routing to CLOUD")
            return self.cloud

        # 3. Default
        print("[Router] Standard task -> Routing to CLOUD (Default)")
        return self.cloud

    def _contains_sensitive_data(self, text: str) -> bool:
        """Heuristic for PII/Secrets."""
        keywords = ["password", "secret", "key", "private", "confidential"]
        return any(kw in text.lower() for kw in keywords)

    def _is_complex_task(self, text: str) -> bool:
        """Heuristic for complexity."""
        keywords = ["design", "architect", "reason", "plan", "analyze"]
        return any(kw in text.lower() for kw in keywords)


if __name__ == "__main__":
    router = ModelRouter()

    p1 = "Summarize this private meeting note."
    model1 = router.route(p1)
    print(f"Prompt: '{p1}' -> {model1.get_metadata()['type']}")

    p2 = "Design a distributed system architecture."
    model2 = router.route(p2)
    print(f"Prompt: '{p2}' -> {model2.get_metadata()['type']}")
