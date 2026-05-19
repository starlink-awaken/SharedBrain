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
# Test Api App Exception Governance ≡ Test
# 内涵 ≝ {Test, Api, App, Exception, Governance}
# 外延 ≝ {e | e ∈ D-KnowledgeIntegration ∧ implements(e, TestApiAppExceptionGovernance)}
# 功能 ⊢ {Test_Api, Api_App, App_Init}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: test
# status: active
# ---

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_KnowledgeIntegration.api import app as api_app_module
from organs.D_KnowledgeIntegration.api.models import (
    FreshnessCheckRequest,
    KnowledgeQueryRequest,
    PatternExtractionRequest,
)


class ExternalKnowledgeQueryError(RuntimeError):
    """Runtime error raised by an external integration."""


SupportedKnowledgeQueryError = type(
    "SupportedKnowledgeQueryError",
    (RuntimeError,),
    {"__module__": "organs.D_KnowledgeIntegration.testing"},
)


@pytest.mark.asyncio
async def test_query_knowledge_propagates_external_runtime_error() -> None:
    service = SimpleNamespace(
        query_knowledge=AsyncMock(side_effect=ExternalKnowledgeQueryError("boom"))
    )

    with (
        patch.object(api_app_module, "_get_factgraph", return_value=object()),
        patch(
            "organs.D_KnowledgeIntegration.core.interfaces.get_knowledge_query_service",
            return_value=service,
        ),
        pytest.raises(ExternalKnowledgeQueryError, match="boom"),
    ):
        await api_app_module.query_knowledge(KnowledgeQueryRequest(query="test"))


@pytest.mark.asyncio
async def test_query_knowledge_wraps_supported_domain_runtime_error() -> None:
    service = SimpleNamespace(
        query_knowledge=AsyncMock(side_effect=SupportedKnowledgeQueryError("supported boom"))
    )

    with (
        patch.object(api_app_module, "_get_factgraph", return_value=object()),
        patch(
            "organs.D_KnowledgeIntegration.core.interfaces.get_knowledge_query_service",
            return_value=service,
        ),
        pytest.raises(api_app_module.HTTPException, match="supported boom") as exc_info,
    ):
        await api_app_module.query_knowledge(KnowledgeQueryRequest(query="test"))

    assert exc_info.value.status_code == 500
    assert exc_info.value.detail == "supported boom"


@pytest.mark.asyncio
async def test_check_freshness_propagates_external_runtime_error() -> None:
    manager = SimpleNamespace(
        is_fresh=MagicMock(side_effect=ExternalKnowledgeQueryError("freshness boom"))
    )

    with (
        patch.object(api_app_module, "_get_factgraph", return_value=object()),
        patch(
            "organs.D_KnowledgeIntegration.core.interfaces.get_freshness_manager",
            return_value=manager,
        ),
        pytest.raises(ExternalKnowledgeQueryError, match="freshness boom"),
    ):
        await api_app_module.check_freshness(
            FreshnessCheckRequest(subject="node-1", category="default")
        )


@pytest.mark.asyncio
async def test_check_freshness_wraps_supported_domain_runtime_error() -> None:
    manager = SimpleNamespace(
        is_fresh=MagicMock(side_effect=SupportedKnowledgeQueryError("freshness supported"))
    )

    with (
        patch.object(api_app_module, "_get_factgraph", return_value=object()),
        patch(
            "organs.D_KnowledgeIntegration.core.interfaces.get_freshness_manager",
            return_value=manager,
        ),
        pytest.raises(api_app_module.HTTPException, match="freshness supported") as exc_info,
    ):
        await api_app_module.check_freshness(
            FreshnessCheckRequest(subject="node-1", category="default")
        )

    assert exc_info.value.status_code == 500
    assert exc_info.value.detail == "freshness supported"


@pytest.mark.asyncio
async def test_freshness_stats_propagates_external_runtime_error() -> None:
    manager = SimpleNamespace(
        get_freshness_stats=MagicMock(side_effect=ExternalKnowledgeQueryError("stats boom"))
    )

    with (
        patch.object(api_app_module, "_get_factgraph", return_value=object()),
        patch(
            "organs.D_KnowledgeIntegration.core.interfaces.get_freshness_manager",
            return_value=manager,
        ),
        pytest.raises(ExternalKnowledgeQueryError, match="stats boom"),
    ):
        await api_app_module.freshness_stats()


@pytest.mark.asyncio
async def test_freshness_stats_wraps_supported_domain_runtime_error() -> None:
    manager = SimpleNamespace(
        get_freshness_stats=MagicMock(side_effect=SupportedKnowledgeQueryError("stats supported"))
    )

    with (
        patch.object(api_app_module, "_get_factgraph", return_value=object()),
        patch(
            "organs.D_KnowledgeIntegration.core.interfaces.get_freshness_manager",
            return_value=manager,
        ),
        pytest.raises(api_app_module.HTTPException, match="stats supported") as exc_info,
    ):
        await api_app_module.freshness_stats()

    assert exc_info.value.status_code == 500
    assert exc_info.value.detail == "stats supported"


@pytest.mark.asyncio
async def test_extract_patterns_propagates_external_runtime_error() -> None:
    extractor = SimpleNamespace(
        extract_patterns=AsyncMock(side_effect=ExternalKnowledgeQueryError("pattern boom"))
    )

    with (
        patch.object(api_app_module, "_get_factgraph", return_value=object()),
        patch(
            "organs.D_KnowledgeIntegration.core.interfaces.get_pattern_extractor",
            return_value=extractor,
        ),
        pytest.raises(ExternalKnowledgeQueryError, match="pattern boom"),
    ):
        await api_app_module.extract_patterns(PatternExtractionRequest())


@pytest.mark.asyncio
async def test_extract_patterns_wraps_supported_domain_runtime_error() -> None:
    extractor = SimpleNamespace(
        extract_patterns=AsyncMock(side_effect=SupportedKnowledgeQueryError("pattern supported"))
    )

    with (
        patch.object(api_app_module, "_get_factgraph", return_value=object()),
        patch(
            "organs.D_KnowledgeIntegration.core.interfaces.get_pattern_extractor",
            return_value=extractor,
        ),
        pytest.raises(api_app_module.HTTPException, match="pattern supported") as exc_info,
    ):
        await api_app_module.extract_patterns(PatternExtractionRequest())

    assert exc_info.value.status_code == 500
    assert exc_info.value.detail == "pattern supported"
