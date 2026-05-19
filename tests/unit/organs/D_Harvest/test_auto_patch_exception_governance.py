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
# Test Auto Patch Exception Governance ≡ Test
# 内涵 ≝ {Test, Auto, Patch, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAutoPatchExceptionGovernance)}
# 功能 ⊢ {Test_Auto, Auto_Patch, Patch_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---

import weakref
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from organs.D_Harvest.integration.auto_patch import AutoPatcher


class ExternalPatchInstallationError(RuntimeError):
    """Runtime error raised by an external patch dependency."""


class ExternalPatchRemovalError(RuntimeError):
    """Runtime error raised by an external unpatch dependency."""


class ExternalEnhancedThinkError(RuntimeError):
    """Runtime error raised by an external event loop implementation."""


class ExternalKnowledgeQueryError(RuntimeError):
    """Runtime error raised by an external knowledge query dependency."""


SupportedAutoPatchRuntimeError = type(
    "SupportedAutoPatchRuntimeError",
    (RuntimeError,),
    {"__module__": "organs.D_Harvest.testing"},
)


@pytest.fixture(autouse=True)
def reset_patcher_state() -> None:
    patcher = AutoPatcher()
    patcher._reset_state()
    yield
    patcher = AutoPatcher()
    patcher._reset_state()


def test_patch_propagates_external_runtime_error() -> None:
    patcher = AutoPatcher()

    with (
        patch.object(
            patcher,
            "_import_cognitive_loop",
            side_effect=ExternalPatchInstallationError("patch boom"),
        ),
        pytest.raises(ExternalPatchInstallationError, match="patch boom"),
    ):
        patcher.patch(force=False)


def test_patch_wraps_supported_domain_runtime_error() -> None:
    patcher = AutoPatcher()

    with patch.object(
        patcher,
        "_import_cognitive_loop",
        side_effect=SupportedAutoPatchRuntimeError("supported patch boom"),
    ):
        result = patcher.patch(force=False)

    assert result is False
    assert patcher.status.error_message == "supported patch boom"


class _ExplodingMeta(type):
    def __delattr__(cls, name: str) -> None:
        raise ExternalPatchRemovalError(f"cannot remove {name}")


class _ExplodingLoop(metaclass=_ExplodingMeta):
    query_knowledge = object()
    _harvest_patch_version = "1.0.0"
    _harvest_patch_installed_at = "now"
    _run_think = staticmethod(lambda *_args, **_kwargs: {})


def test_unpatch_propagates_external_runtime_error() -> None:
    patcher = AutoPatcher()
    patcher._original_think = _ExplodingLoop._run_think
    patcher._cognitive_loop_ref = weakref.ref(_ExplodingLoop)

    with pytest.raises(ExternalPatchRemovalError, match="cannot remove query_knowledge"):
        patcher.unpatch()


class _BuiltinExplodingMeta(type):
    def __delattr__(cls, name: str) -> None:
        raise AttributeError(f"cannot remove {name}")


class _BuiltinExplodingLoop(metaclass=_BuiltinExplodingMeta):
    query_knowledge = object()
    _harvest_patch_version = "1.0.0"
    _harvest_patch_installed_at = "now"
    _run_think = staticmethod(lambda *_args, **_kwargs: {})


def test_unpatch_wraps_supported_attribute_error() -> None:
    patcher = AutoPatcher()
    patcher._original_think = _BuiltinExplodingLoop._run_think
    patcher._cognitive_loop_ref = weakref.ref(_BuiltinExplodingLoop)

    result = patcher.unpatch()

    assert result is False


class _ExplodingEventLoop:
    def is_running(self) -> bool:
        return False

    def run_until_complete(self, coro):
        coro.close()
        raise ExternalEnhancedThinkError("think boom")


async def _successful_knowledge_query(**_kwargs):
    return SimpleNamespace(query="q", context_summary="summary", items=[])


def test_enhanced_think_propagates_external_runtime_error() -> None:
    patcher = AutoPatcher()
    patcher._original_think = lambda _self, _observe_outputs: {"recommended_mode": "test"}
    patcher._provider = SimpleNamespace(query_for_thinking=_successful_knowledge_query)

    enhanced_think = patcher._create_enhanced_think()

    with (
        patch("asyncio.get_event_loop", return_value=_ExplodingEventLoop()),
        pytest.raises(ExternalEnhancedThinkError, match="think boom"),
    ):
        enhanced_think(SimpleNamespace(), {"topic": "testing"})


class _BuiltinFallbackLoop:
    def is_running(self) -> bool:
        return False

    def run_until_complete(self, coro):
        coro.close()
        raise RuntimeError("loop missing")


def test_enhanced_think_wraps_supported_runtime_error() -> None:
    patcher = AutoPatcher()
    patcher._original_think = lambda _self, _observe_outputs: {"recommended_mode": "test"}
    patcher._provider = SimpleNamespace(query_for_thinking=_successful_knowledge_query)

    enhanced_think = patcher._create_enhanced_think()
    fallback_context = SimpleNamespace(query="q", context_summary="summary", items=[])

    def _run_with_closed_coro(coro):
        coro.close()
        return fallback_context

    with (
        patch("asyncio.get_event_loop", return_value=_BuiltinFallbackLoop()),
        patch("asyncio.run", side_effect=_run_with_closed_coro),
    ):
        result = enhanced_think(SimpleNamespace(), {"topic": "testing"})

    assert result["recommended_mode"] == "test"
    assert result["knowledge_context"]["query"] == "q"
    assert result["knowledge_context"]["summary"] == "summary"
    assert result["knowledge_context"]["items"] == []


async def _failing_knowledge_query(**_kwargs):
    raise ExternalKnowledgeQueryError("query boom")


@pytest.mark.asyncio
async def test_query_knowledge_propagates_external_runtime_error() -> None:
    patcher = AutoPatcher()
    patcher._provider = SimpleNamespace(query_for_thinking=_failing_knowledge_query)

    query_knowledge = patcher._create_query_knowledge()

    with pytest.raises(ExternalKnowledgeQueryError, match="query boom"):
        await query_knowledge(SimpleNamespace(), "testing")


async def _supported_failing_knowledge_query(**_kwargs):
    raise RuntimeError("query supported boom")


@pytest.mark.asyncio
async def test_query_knowledge_wraps_supported_runtime_error() -> None:
    patcher = AutoPatcher()
    patcher._provider = SimpleNamespace(query_for_thinking=_supported_failing_knowledge_query)

    query_knowledge = patcher._create_query_knowledge()
    result = await query_knowledge(SimpleNamespace(), "testing")

    assert result == []
