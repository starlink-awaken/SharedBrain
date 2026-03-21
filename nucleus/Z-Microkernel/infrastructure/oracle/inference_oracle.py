"""
---
Type: Infrastructure
Status: ACTIVE
Layer: L1 (Kernel Infrastructure)
Summary: Unified LLM Inference Oracle for the whole B-OS with Fallback.
Version: 2.1.0 (Cognitive-Evolution)
---
"""
from __future__ import annotations

import asyncio
import logging
from typing import Any, AsyncIterator, Callable, Dict, List, Optional, Union

_log = logging.getLogger(__name__)

class InferenceOracle:
    """
    [RFC-019/028/029] 推理神谕 (Cognitive-Evolution)
    B-OS 核心推理控制面，支持语义重排序、流式响应、多级回退与 Tool-Calling。
    """
    _instance: InferenceOracle | None = None

    def __init__(self):
        self._providers: dict[str, Any] = {}
        self._priority_list: list[str] = []
        self._reranker: Any | None = None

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
        _log.info(f"🔮 [InferenceOracle] Integrated provider: {provider_id} (Priority: {priority})")

    def _get_reranker(self) -> Any:
        """懒加载 Reranker 以避免循环依赖。"""
        if self._reranker is None:
            try:
                from organs.D_Execution.organs.engine.reranker import SemanticReranker
                self._reranker = SemanticReranker()
            except ImportError:
                _log.debug("SemanticReranker not available, context compression skipped.")
        return self._reranker

    def _get_association_engine(self) -> Any:
        """懒加载 AssociationEngine。"""
        try:
            from organs.D_Execution.organs.engine.association_engine import AssociationEngine
            return AssociationEngine.get_instance()
        except ImportError:
            _log.debug("AssociationEngine not available.")
            return None

    async def _preprocess_context(self, prompt: str, kwargs: dict[str, Any]) -> str:
        """[RFC-029/030] 执行上下文重排序、压缩与跨语境联想。"""
        # 1. 跨语境联想 (RFC-030)
        assoc_engine = self._get_association_engine()
        assoc_hints = []
        if assoc_engine:
            complexity = kwargs.get("complexity", 1.0)
            assoc_hints = assoc_engine.trigger_association(prompt, complexity=complexity)

        facts = kwargs.pop("context_facts", None)
        
        # 如果既没有事实也没有联想，直接返回
        if (not facts or not isinstance(facts, list)) and not assoc_hints:
            return prompt

        # 2. 语义重排序与压缩 (RFC-029)
        if facts and isinstance(facts, list):
            reranker = self._get_reranker()
            if reranker:
                eu_budget = kwargs.get("eu_budget", 1.0)
                facts = await reranker.rerank(prompt, facts, eu_budget=eu_budget)

        # 3. 格式化上下文
        context_str = ""
        if facts:
            context_str += "### DIRECT CONTEXT:\n"
            context_str += "\n".join([f"- {f['sub']} {f['pred']} {f['obj']}" for f in facts])
            context_str += "\n\n"
            
        if assoc_hints:
            context_str += "### ASSOCIATIVE INSIGHTS (Cross-Domain):\n"
            context_str += "\n".join(assoc_hints)
            context_str += "\n\n"

        if context_str:
            enhanced_prompt = f"{context_str}### INSTRUCTION:\n{prompt}"
            return enhanced_prompt
            
        return prompt

    async def infer(self, prompt: str, provider_id: str | None = None, **kwargs) -> dict[str, Any]:
        """
        执行推理，支持异步回退与上下文压缩。
        """
        # [RFC-029] 预处理上下文
        prompt = await self._preprocess_context(prompt, kwargs)

        if provider_id:
            return await self._execute_inference(provider_id, prompt, **kwargs)

        last_error = "No providers available"
        for pid in self._priority_list:
            res = await self._execute_inference(pid, prompt, **kwargs)
            if res["status"] == "success":
                return res
            last_error = res.get("message", "Unknown error")

        return {
            "status": "error",
            "message": f"Oracle inference failed: {last_error}"
        }

    async def infer_stream(self, prompt: str, provider_id: str | None = None, **kwargs) -> AsyncIterator[str]:
        """
        执行流式推理，支持上下文压缩。
        """
        # [RFC-029] 预处理上下文
        prompt = await self._preprocess_context(prompt, kwargs)

        pid = provider_id or (self._priority_list[0] if self._priority_list else None)
        if not pid:
            yield "Error: No providers available"
            return

        provider = self._providers[pid]
        try:
            if hasattr(provider, "stream"):
                async for chunk in provider.stream(prompt, **kwargs):
                    yield chunk
            else:
                # 如果不支持流式，退化为普通推理并模拟流
                res = await self._execute_inference(pid, prompt, **kwargs)
                if res["status"] == "success":
                    yield res["content"]
                else:
                    yield f"Error: {res['message']}"
        except Exception as e:
            _log.error(f"[InferenceOracle] Streaming failed for {pid}: {e}")
            yield f"Error: {str(e)}"

    async def _execute_inference(self, pid: str, prompt: str, **kwargs) -> dict[str, Any]:
        """执行单次推理（带异步转换）。"""
        try:
            provider = self._providers[pid]
            
            # 检测是否为异步方法
            if hasattr(provider, "generate"):
                if asyncio.iscoroutinefunction(provider.generate):
                    response = await provider.generate(prompt, **kwargs)
                else:
                    response = provider.generate(prompt, **kwargs)
                
                content = response.text if hasattr(response, "text") else str(response)
                usage = response.tokens_used if hasattr(response, "tokens_used") else {}
            
            elif hasattr(provider, "complete"):
                if asyncio.iscoroutinefunction(provider.complete):
                    response = await provider.complete(prompt, **kwargs)
                else:
                    response = provider.complete(prompt, **kwargs)
                
                if isinstance(response, dict):
                    content = response.get("text") or response.get("content", "")
                    usage = response.get("usage", {})
                else:
                    content = response.text if hasattr(response, "text") else str(response)
                    usage = getattr(response, "tokens_used", 0)
            else:
                return {"status": "error", "message": f"Provider {pid} has no execution method"}

            return {
                "status": "success",
                "content": content,
                "usage": usage,
                "provider": pid
            }
        except Exception as e:
            _log.debug(f"[InferenceOracle] Provider {pid} failed: {e}")
            return {"status": "error", "message": str(e)}
