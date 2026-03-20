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
from __future__ import annotations

import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from ..api.models import (
    HealthResponse,
    KnowledgeQueryRequest,
    KnowledgeQueryResponse,
)

_log = logging.getLogger(__name__)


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
async def log_requests(request: Request, call_next):
    """请求日志中间件"""
    start_time = datetime.utcnow()
    response = await call_next(request)
    duration = (datetime.utcnow() - start_time).total_seconds() * 1000

    _log.debug(
        f"{request.method} {request.url.path} "
        f"status={response.status_code} duration={duration:.2f}ms"
    )
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """HTTP异常统一处理"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "error_code": f"HTTP_{exc.status_code}",
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """通用异常处理"""
    _log.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc),
            "error_code": "INTERNAL_ERROR",
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


# ============================================================================
# 基础端点
# ============================================================================

@app.get("/health", response_model=HealthResponse, tags=["基础"])
async def health_check():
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
async def root():
    """根端点"""
    return {
        "service": "D_KnowledgeIntegration API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }


# ============================================================================
# 知识查询端点
# ============================================================================

@app.post("/api/v1/knowledge/query", response_model=KnowledgeQueryResponse, tags=["知识查询"])
async def query_knowledge(request: KnowledgeQueryRequest):
    """
    知识查询端点

    从FactGraph中查询知识三元组。

    - **query_type=semantic**: 语义搜索
    - **query_type=triple**: 三元组查询
    - **query_type=subject**: 主体查询
    """
    import importlib
    import time

    start = time.monotonic()
    try:
        fg_mod = importlib.import_module("organs.D_Memory.organs.fact_graph")
        svc_mod = importlib.import_module(
            "organs.D_KnowledgeIntegration.services.knowledge_query_service"
        )
        factgraph = fg_mod.get_fact_graph()
        service = svc_mod.KnowledgeQueryService(factgraph)

        core_triples = await service.query_knowledge(
            query=request.query,
            query_type=request.query_type,
            limit=request.limit,
            min_quality=request.min_quality,
            time_window_hours=request.time_window_hours,
        )

        api_triples = [
            {
                "subject": t.subject,
                "predicate": t.predicate,
                "obj": t.obj,
                "metadata": t.metadata,
            }
            for t in core_triples
        ]

        elapsed_ms = (time.monotonic() - start) * 1000
        return KnowledgeQueryResponse(
            triples=api_triples,
            metadata={
                "query_type": request.query_type,
                "stats": service.get_query_stats(),
            },
            total_count=len(api_triples),
            query_time_ms=round(elapsed_ms, 2),
        )
    except Exception as exc:  # noqa: BLE001
        elapsed_ms = (time.monotonic() - start) * 1000
        _log.error("Knowledge query failed: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Knowledge query failed: {exc}",
        ) from exc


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
