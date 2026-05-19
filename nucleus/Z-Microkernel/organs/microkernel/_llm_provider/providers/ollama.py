from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Ollama ≡ Module
# 内涵 ≝ {Ollama}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Ollama)}
# 功能 ⊢ {Init_Ollama, Execute_Ollama, Validate_Ollama}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: organ
# status: active
# ---

import time
from typing import ClassVar

from ..base import LLMProvider
from ..types import LLMConfig, LLMResponse


class OllamaProvider(LLMProvider):
    """LLM provider for local Ollama instances."""

    provider_name: ClassVar[str] = "ollama"
    DEFAULT_BASE_URL: ClassVar[str] = "http://localhost:11434"

    def __init__(self, config: LLMConfig | None = None, **kwargs):
        super().__init__(config, **kwargs)
        self._session = None
        self._base_url = self.config.base_url.rstrip("/")
        if not self._base_url:
            self._base_url = self.DEFAULT_BASE_URL

    def initialize(self) -> None:
        """Initialize HTTP session for Ollama API."""
        try:
            import requests

            self._session = requests.Session()
            self._session.headers.update({"Content-Type": "application/json"})
            self._initialized = True
        except ImportError:
            raise RuntimeError(
                "OllamaProvider requires 'requests' package. Install with: pip install requests"
            ) from None

    def shutdown(self) -> None:
        """Close HTTP session."""
        if self._session:
            self._session.close()
            self._session = None
        self._initialized = False

    def generate(
        self,
        prompt: str,
        system_prompt: str = "",
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> LLMResponse:
        """Generate text using Ollama API."""
        if not self._initialized:
            self.initialize()

        import requests

        max_tokens = max_tokens or self.config.max_tokens
        temperature = temperature if temperature is not None else self.config.temperature
        url = f"{self._base_url}/api/generate"
        payload = {
            "model": self.config.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
                "top_p": self.config.top_p,
            },
        }
        if system_prompt:
            payload["system"] = system_prompt
        if self.config.extra_params:
            payload["options"].update(self.config.extra_params)

        start_time = time.time()
        try:
            response = self._session.post(
                url,
                json=payload,
                timeout=self.config.timeout,
            )
            response.raise_for_status()
            data = response.json()

            latency_ms = (time.time() - start_time) * 1000
            eval_count = data.get("eval_count", 0)
            prompt_eval_count = data.get("prompt_eval_count", 0)
            total_tokens = eval_count + prompt_eval_count

            return LLMResponse(
                text=data.get("response", "").strip(),
                tokens_used=total_tokens or self.estimate_tokens(prompt) + max_tokens,
                latency_ms=latency_ms,
                provider=self.provider_name,
                model=self.config.model,
                finish_reason="stop" if data.get("done", False) else "",
                metadata={
                    "total_duration_ms": data.get("total_duration", 0) / 1e6,
                    "load_duration_ms": data.get("load_duration", 0) / 1e6,
                    "prompt_eval_count": prompt_eval_count,
                    "eval_count": eval_count,
                },
            )
        except requests.exceptions.ConnectionError as e:
            raise ConnectionError(f"Cannot connect to Ollama at {self._base_url}: {e}") from e
        except requests.exceptions.Timeout:
            raise TimeoutError(f"Ollama request timed out after {self.config.timeout}s") from None
        except requests.exceptions.HTTPError as e:
            raise RuntimeError(f"Ollama API error: {e}") from e

    def health_check(self) -> bool:
        """Check if Ollama server is running and model is available."""
        if not self._initialized:
            try:
                self.initialize()
            except RuntimeError:
                return False

        import requests

        try:
            response = self._session.get(
                f"{self._base_url}/api/tags",
                timeout=5.0,
            )
            if response.status_code != 200:
                return False

            data = response.json()
            models = [m.get("name", "") for m in data.get("models", [])]
            return self.config.model in models
        except requests.exceptions.RequestException:
            return False

    def estimate_tokens(self, text: str) -> int:
        """Estimate token count using a rough approximation."""
        return self._estimate_tokens_generic(text, chars_per_token=4)

    def list_models(self) -> list[str]:
        """List available models on the Ollama server."""
        if not self._initialized:
            self.initialize()

        import requests

        try:
            response = self._session.get(
                f"{self._base_url}/api/tags",
                timeout=5.0,
            )
            response.raise_for_status()
            data = response.json()
            return [m.get("name", "") for m in data.get("models", [])]
        except requests.exceptions.RequestException:
            return []
