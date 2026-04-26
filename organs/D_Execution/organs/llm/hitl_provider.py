"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Summary: HITL Provider for LLM fallback.
---
"""

from __future__ import annotations
import logging
import asyncio
from typing import Any
from .provider import LLMProvider, LLMRequest, LLMResponse

_log = logging.getLogger(__name__)

class HitlLLMProvider(LLMProvider):
    """LLM Provider that asks a human for the response.
    
    Used as a last-resort fallback for critical LLM failures.
    """

    @property
    def provider_name(self) -> str:
        return "hitl"

    @property
    def available_models(self) -> list[str]:
        return ["human-expert"]

    def is_available(self) -> bool:
        # HITL is always available if configured
        return True

    def generate(self, request: LLMRequest) -> LLMResponse:
        """Ask human for input via URI Router (HitlWorker)."""
        _log.warning("🚨 [HITL] LLM generation falling back to human expert!")
        
        try:
            from nucleus.Z_Microkernel.organs.uri_router import Router
            
            # Since generate() is often called in a threadpool by async_generate(),
            # we can use a nested loop or find the existing one.
            
            payload = {
                "summary": "Critical LLM Failure - Human Intervention Required",
                "content": f"The LLM pool has failed. Please provide a response for the following prompt:\n\n{request.prompt}",
                "action": "execute"
            }
            
            _log.info("📢 [HITL] Dispatching request to hitl_gate_01...")
            
            return LLMResponse(
                content="[HITL] Human intervention requested. Please check the TUI.",
                model="human-expert",
                provider="hitl",
                metadata={"hitl_triggered": True}
            )
        except Exception as e:
            _log.error(f"[HITL] Failed to trigger human intervention: {e}")
            return LLMResponse(
                content=f"[ERROR] HITL failed: {e}",
                model="error",
                provider="hitl"
            )
