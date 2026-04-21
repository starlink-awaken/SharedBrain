# ---
# domain: Z-Microkernel
# layer: organ
# status: active
# ---
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Any


@dataclass
class LLMResponse:
    """Standardized response format for all LLM providers."""

    text: str
    tokens_used: int
    latency_ms: float
    provider: str
    model: str
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    metadata: dict[str, Any] = field(default_factory=dict)
    finish_reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Convert response to dictionary format."""
        return {
            "text": self.text,
            "tokens_used": self.tokens_used,
            "latency_ms": self.latency_ms,
            "provider": self.provider,
            "model": self.model,
            "request_id": self.request_id,
            "metadata": self.metadata,
            "finish_reason": self.finish_reason,
        }


@dataclass
class LLMConfig:
    """Configuration for LLM providers."""

    model: str = "llama3.2"
    base_url: str = "http://localhost:11434"
    api_key: str = ""
    timeout: float = 30.0
    temperature: float = 0.7
    max_tokens: int = 500
    top_p: float = 1.0
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    extra_params: dict[str, Any] = field(default_factory=dict)
