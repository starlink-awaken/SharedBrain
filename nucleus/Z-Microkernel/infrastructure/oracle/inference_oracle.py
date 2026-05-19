from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Layer: L1 (Kernel Infrastructure)
Summary: Unified LLM Inference Oracle for the whole B-OS with Fallback.
Version: 2.1.0 (Cognitive-Evolution)
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Inference Oracle ≡ Module
# 内涵 ≝ {Inference, Oracle}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, InferenceOracle)}
# 功能 ⊢ {Inference_Oracle, Init_Inference, Validate_Oracle}
# =============================================================================



import importlib
import inspect
import logging
from collections.abc import AsyncIterator
from typing import Any

_log = logging.getLogger(__name__)


def _create_semantic_reranker() -> Any | None:
    """Resolve the optional D-Execution reranker lazily."""
    try:
        module = importlib.import_module("organs.D_Execution.organs.engine.reranker")
    except ImportError:
        return None

    reranker_cls = getattr(module, "SemanticReranker", None)
    if reranker_cls is None:
        return None
    return reranker_cls()


def _load_association_engine() -> Any | None:
    """Resolve the optional D-Execution association engine lazily."""
    try:
        module = importlib.import_module("organs.D_Execution.organs.engine.association_engine")
    except ImportError:
        return None

    association_engine_cls = getattr(module, "AssociationEngine", None)
    if association_engine_cls is None:
        return None

    get_instance = getattr(association_engine_cls, "get_instance", None)
    if get_instance is None:
        return None
    return get_instance()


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

        self._priority_list.sort(
            key=lambda pid: int(getattr(self._providers[pid], "priority", 100))
        )
        _log.info(f"🔮 [InferenceOracle] Integrated provider: {provider_id} (Priority: {priority})")

    def _get_reranker(self) -> Any:
        """懒加载 Reranker 以避免循环依赖。"""
        if self._reranker is None:
            self._reranker = _create_semantic_reranker()
            if self._reranker is None:
                _log.debug("SemanticReranker not available, context compression skipped.")
        return self._reranker

    def _get_association_engine(self) -> Any:
        """懒加载 AssociationEngine。"""
        association_engine = _load_association_engine()
        if association_engine is None:
            _log.debug("AssociationEngine not available.")
        return association_engine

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

        return {"status": "error", "message": f"Oracle inference failed: {last_error}"}

    async def infer_stream(
        self, prompt: str, provider_id: str | None = None, **kwargs
    ) -> AsyncIterator[str]:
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
        except (OSError, RuntimeError, TimeoutError, ValueError) as e:
            _log.error(f"[InferenceOracle] Streaming failed for {pid}: {e}")
            yield f"Error: {str(e)}"

    async def _execute_inference(self, pid: str, prompt: str, **kwargs) -> dict[str, Any]:
        """执行单次推理（带异步转换与指数退避重试）。"""
        import importlib
        try:
            with_llm_retry = importlib.import_module(
                "organs.D_Immunity.organs.llm_retry"
            ).with_llm_retry
        except ImportError:
            def with_llm_retry(fn, **_kw): return fn()

        try:
            provider = self._providers[pid]

            def _call_provider():
                # 检测是否为异步方法 (Note: with_llm_retry expects sync callable)
                if hasattr(provider, "generate"):
                    # Use a small wrapper to handle both sync and async if needed
                    # but here we assume sync generate() is available as per provider contract
                    return provider.generate(prompt, **kwargs)
                elif hasattr(provider, "complete"):
                    return provider.complete(prompt, **kwargs)
                else:
                    raise AttributeError(f"Provider {pid} has no execution method")

            # Execute with 2 retries
            response = with_llm_retry(_call_provider, max_retries=2)
            if inspect.isawaitable(response):
                response = await response

            if hasattr(response, "text"):
                content = response.text
                usage = getattr(response, "tokens_used", {})
            elif isinstance(response, dict):
                content = response.get("content") or response.get("text") or ""
                usage = response.get("usage") or response.get("tokens_used") or {}
            else:
                content = str(response)
                usage = {}

            return {"status": "success", "content": content, "usage": usage, "provider": pid}
        except (AttributeError, OSError, RuntimeError, TimeoutError, TypeError) as e:
            _log.debug(f"[InferenceOracle] Provider {pid} failed after retries: {e}")
            return {"status": "error", "message": str(e)}
