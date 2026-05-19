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
# Oracle Facade ≡ Module
# 内涵 ≝ {Oracle, Facade}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, OracleFacade)}
# 功能 ⊢ {Oracle_Facade, Init_Oracle, Validate_Facade}
# =============================================================================

"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: Oracle facade for L2 organs
---

Provides a clean interface for Organs to access LLM inference services
without directly importing from nucleus.Z_Microkernel.infrastructure.oracle.
"""


import logging
from typing import Any, ClassVar

logger = logging.getLogger(__name__)


class OracleFacade:
    """Facade for LLM inference oracle services.

    This facade provides inference access for Organs (L2) without
    requiring direct imports from nucleus.Z_Microkernel.infrastructure.oracle.
    """

    _instance: ClassVar[OracleFacade | None] = None

    def __new__(cls) -> OracleFacade:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        initialized: bool = getattr(self, '_initialized', False)
        if initialized:
            return
        self._oracle: Any | None = None
        self._initialized: bool = True

    def _get_oracle(self) -> Any:
        """Lazy load the actual InferenceOracle from infrastructure."""
        if self._oracle is None:
            try:
                from nucleus.Z_Microkernel.infrastructure.oracle.inference_oracle import (
                    InferenceOracle,
                )
                self._oracle = InferenceOracle.get_instance()
            except ImportError:
                logger.warning("InferenceOracle not available")
                self._oracle = None
        return self._oracle

    async def infer(
        self, prompt: str, provider_id: str | None = None, **kwargs
    ) -> dict[str, Any]:
        """Execute LLM inference with fallback support."""
        oracle = self._get_oracle()
        if oracle is None:
            return {"status": "error", "message": "Oracle not available"}
        return await oracle.infer(prompt, provider_id=provider_id, **kwargs)

    async def infer_stream(
        self, prompt: str, provider_id: str | None = None, **kwargs
    ):
        """Execute streaming LLM inference with fallback support."""
        oracle = self._get_oracle()
        if oracle is None:
            yield "Error: Oracle not available"
            return
        async for chunk in oracle.infer_stream(prompt, provider_id=provider_id, **kwargs):
            yield chunk

    def register_provider(self, provider_id: str, provider: Any, priority: int = 100):
        """Register an LLM provider with the oracle."""
        oracle = self._get_oracle()
        if oracle is not None:
            oracle.register_provider(provider_id, provider, priority=priority)

    @property
    def providers(self) -> list[str]:
        """Get list of registered provider IDs."""
        oracle = self._get_oracle()
        if oracle is None:
            return []
        return list(oracle._priority_list) if hasattr(oracle, "_priority_list") else []


def get_oracle_facade() -> OracleFacade:
    """Get the OracleFacade singleton instance."""
    return OracleFacade()
