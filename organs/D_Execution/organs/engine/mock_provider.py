from __future__ import annotations

"""
---
domain: D-Execution
layer: organ
status: active
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Mock Provider ≡ Module
# 内涵 ≝ {Mock, Provider}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, MockProvider)}
# 功能 ⊢ {Mock_Provider, Init_Mock, Validate_Provider}
# =============================================================================



import json
import logging
from collections.abc import AsyncIterator

_log = logging.getLogger(__name__)


class LocalMockProvider:
    """[RFC-028] A deterministic mock LLM provider for zero-config onboarding."""

    def __init__(self, model_name: str = "bos-mock-v1") -> None:
        self.model_name = model_name

    async def generate(self, prompt: str, **kwargs: object) -> str:
        """根据 Prompt 返回简单的 Mock 响应。"""
        _log.info(f"🤖 [MockProvider] Generating response for: {prompt[:50]}...")

        # 简单的意图分发 Mock
        if "Decompose" in prompt or "tasks" in prompt:
            return json.dumps(
                [
                    {"summary": "Mock Step 1: Initialize", "capability_req": "infra.any"},
                    {"summary": "Mock Step 2: Execute", "capability_req": "code.any"},
                ]
            )

        if "Calculate" in prompt:
            return "The result of your calculation is 42 (Mocked)."

        return "B-OS Mock Response: I am running in zero-config mode."

    async def stream(self, prompt: str, **kwargs: object) -> AsyncIterator[str]:
        """流式 Mock 响应。"""
        response = await self.generate(prompt, **kwargs)
        for word in response.split():
            yield word + " "
