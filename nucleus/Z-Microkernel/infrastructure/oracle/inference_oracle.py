"""
---
Type: Infrastructure
Status: ACTIVE
Layer: L1 (Kernel Infrastructure)
Summary: Unified LLM Inference Oracle for the whole B-OS.
---
"""
from __future__ import annotations
import logging
from typing import Any, Dict, Optional, Protocol

_log = logging.getLogger(__name__)

class ILLMProvider(Protocol):
    """LLM Provider 必须遵循的协议。"""
    def complete(self, prompt: str, **kwargs) -> Dict[str, Any]:
        ...

class InferenceOracle:
    """
    [RFC-019] 推理神谕
    B-OS 统一推理入口，负责多 Provider 调度、负载均衡与响应归一化。
    """
    _instance: Optional[InferenceOracle] = None

    def __init__(self):
        self._providers: Dict[str, ILLMProvider] = {}
        self._default_provider: Optional[str] = None

    @classmethod
    def get_instance(cls) -> InferenceOracle:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def register_provider(self, provider_id: str, provider: ILLMProvider, is_default: bool = False):
        """注册一个推理 Provider。"""
        self._providers[provider_id] = provider
        if is_default or self._default_provider is None:
            self._default_provider = provider_id
        _log.info(f"🔮 [InferenceOracle] Registered provider: {provider_id}")

    def infer(self, prompt: str, provider_id: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        执行推理请求。
        
        Returns:
            Dict 包含 status, content, usage 等标准字段。
        """
        pid = provider_id or self._default_provider
        if not pid or pid not in self._providers:
            return {
                "status": "error",
                "message": f"No inference provider available for id: {pid}"
            }

        try:
            provider = self._providers[pid]
            # 执行底层调用
            raw_res = provider.complete(prompt, **kwargs)
            
            # 归一化响应 (Evolution V4)
            return {
                "status": "success",
                "content": raw_res.get("text") or raw_res.get("content", ""),
                "usage": raw_res.get("usage", {}),
                "model": kwargs.get("model", "unknown"),
                "provider": pid
            }
        except Exception as e:
            _log.error(f"❌ [InferenceOracle] Inference failed on {pid}: {e}")
            return {
                "status": "error",
                "message": str(e)
            }
