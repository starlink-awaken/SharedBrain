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
# App ≡ Module
# 内涵 ≝ {App}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, App)}
# 功能 ⊢ {Init_App, Execute_App, Validate_App}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: active
# ---
"""
FastAPI应用框架 - D_KnowledgeIntegration API服务

提供知识查询、时效性管理、模式提取等RESTful API。
遵循KISS原则 - 简单清晰的API设计。
"""


import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from datetime import UTC, datetime

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import RequestResponseEndpoint
from starlette.responses import Response

from ..api.models import (
    FreshnessCheckRequest,
    FreshnessStatsResponse,
    HealthResponse,
    KnowledgeQueryRequest,
    KnowledgeQueryResponse,
    KnowledgeTriple,
    PatternExtractionRequest,
    PatternExtractionResponse,
)

_log = logging.getLogger(__name__)

_KNOWLEDGE_API_OPERATIONAL_ERRORS = (
    AttributeError,
    ImportError,
    IndexError,
    RuntimeError,
    TypeError,
    ValueError,
)
_KNOWLEDGE_API_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "builtins",
    "organs.D_KnowledgeIntegration",
)

# Lazy singleton for FactGraph — initialized on first request
_factgraph_instance = None


def _is_supported_knowledge_api_error(exc: BaseException) -> bool:
    return type(exc).__module__.startswith(_KNOWLEDGE_API_SUPPORTED_ERROR_MODULE_PREFIXES)


def _get_factgraph() -> object | None:
    """Lazy-init FactGraph singleton."""
    import importlib

    global _factgraph_instance  # noqa: PLW0603
    if _factgraph_instance is None:
        try:
            _fg_mod = importlib.import_module("organs.D_Memory.organs.fact_graph")
            _factgraph_instance = _fg_mod.FactGraph()
        except (ImportError, AttributeError, RuntimeError, ValueError) as exc:
            _log.warning("FactGraph init failed: %s", exc)
            return None
    return _factgraph_instance


# ============================================================================
# FastAPI应用实例
# ============================================================================

app = FastAPI(
    title="D_KnowledgeIntegration API",
    description="知识架构集成服务 - 提供知识查询、时效性管理、模式提取等API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


# ============================================================================
# 生命周期管理
# ============================================================================


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    """应用生命周期管理"""
    _log.info("D_KnowledgeIntegration API 启动中...")
    yield
    _log.info("D_KnowledgeIntegration API 关闭中...")


app.router.lifespan_context = lifespan


# ============================================================================
# CORS中间件 (支持前端调用)
# ============================================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# 中间件
# ============================================================================


@app.middleware("http")
async def log_requests(request: Request, call_next: RequestResponseEndpoint) -> Response:
    """请求日志中间件"""
    start_time = datetime.now(UTC)
    response = await call_next(request)
    duration = (datetime.now(UTC) - start_time).total_seconds() * 1000

    _log.debug(
        f"{request.method} {request.url.path} "
        f"status={response.status_code} duration={duration:.2f}ms"
    )
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """HTTP异常统一处理"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "error_code": f"HTTP_{exc.status_code}",
            "timestamp": datetime.now(UTC).isoformat(),
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """通用异常处理"""
    _log.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc),
            "error_code": "INTERNAL_ERROR",
            "timestamp": datetime.now(UTC).isoformat(),
        },
    )


# ============================================================================
# 基础端点
# ============================================================================


@app.get("/health", response_model=HealthResponse, tags=["基础"])
async def health_check() -> HealthResponse:
    """健康检查端点"""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        components={
            "database": "unknown",
            "factgraph": "unknown",
            "services": "initializing",
        },
    )


@app.get("/", tags=["基础"])
async def root() -> dict[str, str]:
    """根端点"""
    return {
        "service": "D_KnowledgeIntegration API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }


# ============================================================================
# 知识查询端点 (占位符实现)
# ============================================================================


@app.post("/api/v1/docs/knowledge/query", response_model=KnowledgeQueryResponse, tags=["知识查询"])
async def query_knowledge(request: KnowledgeQueryRequest) -> KnowledgeQueryResponse:
    """
    知识查询端点

    从FactGraph中查询知识三元组。

    - **query_type=semantic**: 语义搜索
    - **query_type=triple**: 三元组查询
    - **query_type=subject**: 主体查询
    """
    import time

    t0 = time.monotonic()
    fg = _get_factgraph()
    if fg is None:
        raise HTTPException(status_code=503, detail="FactGraph unavailable")

    try:
        from organs.D_KnowledgeIntegration.core.interfaces import (
            get_knowledge_query_service,
        )

        service = get_knowledge_query_service(fg)
        results = await service.query_knowledge(
            query=request.query,
            query_type=request.query_type,
            limit=request.limit,
            time_window_hours=request.time_window_hours,
        )
        triples = [
            KnowledgeTriple(
                subject=t.subject if hasattr(t, "subject") else str(t[0]),
                predicate=t.predicate if hasattr(t, "predicate") else str(t[1]),
                obj=t.obj if hasattr(t, "obj") else str(t[2]),
                metadata=t.metadata if hasattr(t, "metadata") else (t[3] if len(t) > 3 else {}),
            )
            for t in results
        ]
        elapsed = (time.monotonic() - t0) * 1000
        return KnowledgeQueryResponse(
            triples=triples,
            metadata={"query_type": request.query_type},
            total_count=len(triples),
            query_time_ms=round(elapsed, 2),
        )
    except HTTPException:
        raise
    except _KNOWLEDGE_API_OPERATIONAL_ERRORS as exc:
        if not _is_supported_knowledge_api_error(exc):
            raise
        _log.exception("Knowledge query failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/api/v1/freshness/check", tags=["时效性管理"])
async def check_freshness(request: FreshnessCheckRequest) -> dict[str, str | bool]:
    """检查知识节点时效性"""
    fg = _get_factgraph()
    if fg is None:
        raise HTTPException(status_code=503, detail="FactGraph unavailable")
    try:
        from organs.D_KnowledgeIntegration.core.interfaces import get_freshness_manager

        manager = get_freshness_manager(fg)
        is_fresh = manager.is_fresh(request.subject, request.category)
        return {"subject": request.subject, "category": request.category, "is_fresh": is_fresh}
    except _KNOWLEDGE_API_OPERATIONAL_ERRORS as exc:
        if not _is_supported_knowledge_api_error(exc):
            raise
        _log.exception("Freshness check failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/api/v1/freshness/stats", response_model=FreshnessStatsResponse, tags=["时效性管理"])
async def freshness_stats() -> FreshnessStatsResponse:
    """获取时效性统计"""
    fg = _get_factgraph()
    if fg is None:
        raise HTTPException(status_code=503, detail="FactGraph unavailable")
    try:
        from organs.D_KnowledgeIntegration.core.interfaces import get_freshness_manager

        manager = get_freshness_manager(fg)
        stats = manager.get_freshness_stats()
        return FreshnessStatsResponse(**stats)
    except _KNOWLEDGE_API_OPERATIONAL_ERRORS as exc:
        if not _is_supported_knowledge_api_error(exc):
            raise
        _log.exception("Freshness stats failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/api/v1/patterns/extract", response_model=PatternExtractionResponse, tags=["模式提取"])
async def extract_patterns(request: PatternExtractionRequest) -> PatternExtractionResponse:
    """提取知识模式"""
    import time

    t0 = time.monotonic()
    fg = _get_factgraph()
    if fg is None:
        raise HTTPException(status_code=503, detail="FactGraph unavailable")
    try:
        from organs.D_KnowledgeIntegration.core.interfaces import get_pattern_extractor

        extractor = get_pattern_extractor(fg)
        patterns = await extractor.extract_patterns(
            domain=request.domain,
            time_window=(request.time_window_start, request.time_window_end)
            if request.time_window_start is not None
            else None,
            min_confidence=request.min_confidence,
            min_frequency=request.min_frequency,
        )
        elapsed = (time.monotonic() - t0) * 1000
        return PatternExtractionResponse(
            patterns=patterns,
            metadata={"domain": request.domain},
            total_count=len(patterns),
            extraction_time_ms=round(elapsed, 2),
        )
    except _KNOWLEDGE_API_OPERATIONAL_ERRORS as exc:
        if not _is_supported_knowledge_api_error(exc):
            raise
        _log.exception("Pattern extraction failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc


# ============================================================================
# 启动配置
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "organs.D_KnowledgeIntegration.api.app:app",
        host="0.0.0.0",
        port=8420,
        reload=True,
        log_level="info",
    )
