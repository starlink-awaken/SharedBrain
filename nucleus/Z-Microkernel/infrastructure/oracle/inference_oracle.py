"""
---
Type: Infrastructure
Status: ACTIVE
Layer: L1 (Kernel Infrastructure)
Summary: Unified LLM Inference Oracle for the whole B-OS with Fallback.
---
"""
from __future__ import annotations

import logging
from typing import Any

# [Evolution V4] Import kernel-level provider interfaces
try:
    from nucleus.Z_Microkernel.organs.microkernel.llm_provider import LLMProvider
except ImportError:
    class LLMProvider: pass # Stub for TDD

_log = logging.getLogger(__name__)

class InferenceOracle:
    """
    [RFC-019] 推理神谕 (Enhanced)
    B-OS 核心推理控制面，支持健康感知的多级回退 (Fallback) 与负载均衡。
    """
    _instance: InferenceOracle | None = None

    def __init__(self):
        self._providers: dict[str, Any] = {}
        self._priority_list: list[str] = []

    @classmethod
    def get_instance(cls) -> InferenceOracle:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def register_provider(self, provider_id: str, provider: Any, priority: int = 100):
        """注册 Provider 并指定优先级 (数字越小优先级越高)。"""
        self._providers[provider_id] = provider
        if provider_id not in self._priority_list:
            self._priority_list.append(provider_id)

        # 保存优先级属性以便后续排序
        if not hasattr(provider, "priority"):
            provider.priority = priority

        self._priority_list.sort(key=lambda pid: int(getattr(self._providers[pid], "priority", 100)))
        _log.info(f"🔮 [InferenceOracle] Integrated provider: {provider_id}")

    def infer(self, prompt: str, provider_id: str | None = None, **kwargs) -> dict[str, Any]:
        """
        执行推理，支持自动回退。
        """
        # 如果指定了 PID，则强制使用
        if provider_id:
            return self._execute_inference(provider_id, prompt, **kwargs)

        # 否则按优先级尝试
        last_error = "No providers available"
        for pid in self._priority_list:
            res = self._execute_inference(pid, prompt, **kwargs)
            if res["status"] == "success":
                return res
            last_error = res.get("message", "Unknown error")

        return {
            "status": "error",
            "message": f"Oracle inference failed: {last_error}"
        }

    def _execute_inference(self, pid: str, prompt: str, **kwargs) -> dict[str, Any]:
        try:
            provider = self._providers[pid]
            # 兼容：
            # 1. 内核新版 LLMProvider.generate
            # 2. 执行域桥接 OracleBridge.complete
            if hasattr(provider, "generate"):
                response = provider.generate(prompt, **kwargs)
                content = response.text if hasattr(response, "text") else str(response)
                usage = response.tokens_used if hasattr(response, "tokens_used") else {}
            elif hasattr(provider, "complete"):
                response = provider.complete(prompt, **kwargs)
                if isinstance(response, dict):
                    content = response.get("text") or response.get("content", "")
                    usage = response.get("usage", {})
                else:
                    content = response.text if hasattr(response, "text") else ""
                    usage = getattr(response, "tokens_used", 0)
            else:
                return {"status": "error", "message": f"Provider {pid} has no generate/complete method"}

            return {
                "status": "success",
                "content": content,
                "usage": usage,
                "provider": pid
            }
        except (AttributeError, TypeError, RuntimeError, ValueError, OSError, Exception) as e:  # noqa: BLE001
            _log.debug(f"[InferenceOracle] Provider {pid} failed: {e}")
            return {"status": "error", "message": str(e)}
