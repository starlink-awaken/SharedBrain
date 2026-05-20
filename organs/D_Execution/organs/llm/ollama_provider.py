from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Summary: "OllamaProvider — local LLM via Ollama API"
---
"""

import logging
import os
import time
from typing import Any

from organs.D_Execution.organs.llm.provider import LLMProvider, LLMRequest, LLMResponse

_log = logging.getLogger(__name__)


class OllamaProvider(LLMProvider):
    """Local LLM provider via Ollama REST API.

    Environment variables:
        OLLAMA_BASE_URL: Ollama server URL (default: http://localhost:11434)
        OLLAMA_DEFAULT_MODEL: Default model name (default: qwen3.5:4b)
    """

    @property
    def provider_name(self) -> str:
        return "ollama"

    @property
    def available_models(self) -> list[str]:
        models = self._list_models()
        return models or [self.default_model]

    def __init__(
        self,
        base_url: str | None = None,
        default_model: str | None = None,
    ) -> None:
        super().__init__()
        self._base_url = (base_url or os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")).rstrip("/")
        self.default_model = default_model or os.environ.get("OLLAMA_DEFAULT_MODEL", "qwen3.5:4b")

    # ------------------------------------------------------------------
    # Session (lazy)
    # ------------------------------------------------------------------

    def _get_session(self) -> Any:
        import requests as _req
        session = _req.Session()
        session.headers.update({"Content-Type": "application/json"})
        return session

    # ------------------------------------------------------------------
    # Availability
    # ------------------------------------------------------------------

    def is_available(self) -> bool:
        """Return True if Ollama server is reachable and has at least one model."""
        import requests as _req

        try:
            resp = _req.get(f"{self._base_url}/api/tags", timeout=3.0)
            return resp.status_code == 200
        except _req.exceptions.RequestException:
            return False

    # ------------------------------------------------------------------
    # Generation
    # ------------------------------------------------------------------

    def generate(self, request: LLMRequest) -> LLMResponse:
        """Call Ollama generate API."""
        import requests as _req

        model = request.model or self.default_model
        url = f"{self._base_url}/api/generate"

        payload: dict[str, Any] = {
            "model": model,
            "prompt": request.prompt,
            "stream": False,
        }
        if request.system:
            payload["system"] = request.system

        start_t = time.time()
        try:
            resp = _req.post(url, json=payload, timeout=120.0)
            resp.raise_for_status()
            data = resp.json()
        except _req.exceptions.ConnectionError as e:
            raise ConnectionError(f"Ollama unreachable at {self._base_url}: {e}") from e
        except _req.exceptions.Timeout as e:
            raise TimeoutError(f"Ollama request timed out for model {model}") from e
        except _req.exceptions.HTTPError as e:
            raise RuntimeError(f"Ollama API error: {e}") from e

        latency_ms = (time.time() - start_t) * 1000
        eval_count = data.get("eval_count", 0)
        prompt_eval_count = data.get("prompt_eval_count", 0)

        return LLMResponse(
            content=data.get("response", "").strip(),
            model=model,
            provider=self.provider_name,
            input_tokens=prompt_eval_count,
            output_tokens=eval_count,
            finish_reason="stop" if data.get("done", False) else "",
            metadata={
                "latency_ms": round(latency_ms, 1),
                "total_duration_ms": data.get("total_duration", 0) / 1e6,
                "load_duration_ms": data.get("load_duration", 0) / 1e6,
            },
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _list_models(self) -> list[str]:
        """Return list of available model names from Ollama."""
        import requests as _req

        try:
            resp = _req.get(f"{self._base_url}/api/tags", timeout=3.0)
            resp.raise_for_status()
            data = resp.json()
        except (_req.exceptions.RequestException, ValueError):
            return []

        if not isinstance(data, dict):
            return []

        models = data.get("models", [])
        if not isinstance(models, list):
            return []

        return [
            name
            for model in models
            if isinstance(model, dict) and isinstance((name := model.get("name")), str)
        ]
