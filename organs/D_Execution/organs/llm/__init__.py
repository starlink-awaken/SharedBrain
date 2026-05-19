from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# version: 1.0.0
# owner: bos-core
# summary: "organs.llm 公开 API — LLMProvider ABC, LLMRequest, LLMResponse, MockLLMProvider, LLMProviderFactory"
# authority: organs/D-Execution/AGENTS.md
# created: "2026-01-01"
# ---

from organs.D_Execution.organs.llm.anthropic_provider import AnthropicProvider
from organs.D_Execution.organs.llm.gemini_provider import GeminiProvider
from organs.D_Execution.organs.llm.openai_provider import OpenAIProvider
from organs.D_Execution.organs.llm.provider import (
    LLMProvider,
    LLMRequest,
    LLMResponse,
    MockLLMProvider,
)
from organs.D_Execution.organs.llm.provider_factory import (
    LLMProviderFactory,
    get_default_factory,
)

__all__ = [
    "LLMProvider",
    "LLMRequest",
    "LLMResponse",
    "MockLLMProvider",
    "AnthropicProvider",
    "OpenAIProvider",
    "GeminiProvider",
    "LLMProviderFactory",
    "get_default_factory",
]
