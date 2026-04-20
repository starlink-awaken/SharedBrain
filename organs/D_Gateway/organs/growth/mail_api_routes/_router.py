# ---
# domain: D-Gateway
# layer: organ
# status: active
# ---
"""
FastAPI router integration for mail API endpoints.
"""
from __future__ import annotations

import logging
from typing import Any

from ._infrastructure import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE
from ._routes import MailAPIRoutes

logger = logging.getLogger(__name__)


def create_mail_router(api: MailAPIRoutes | None = None) -> Any:
    """Create FastAPI router for mail endpoints.

    Returns:
        FastAPI router instance
    """
    try:
        from fastapi import APIRouter, HTTPException, Query
        from fastapi import Path as FastPath
        from fastapi.responses import JSONResponse
    except ImportError:
        logger.warning("FastAPI not available, router not created")
        return None

    api = api or MailAPIRoutes()
    router = APIRouter(prefix="/api/mail", tags=["mail"])

    @router.get("/today")
    async def get_mail_today(
        category: str | None = Query(None, description="Filter by category"),
        include_read: bool = Query(True, description="Include read emails"),
        force_refresh: bool = Query(False, description="Bypass cache"),
    ):
        """Get today's emails with optimized caching."""
        try:
            result = await api.get_mail_today(
                category=category,
                include_read=include_read,
                force_refresh=force_refresh,
            )
            return JSONResponse(content=result)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e)) from e

    @router.get("/search")
    async def search_emails(
        query: str = Query(..., min_length=1, description="Search query"),
        folder: str = Query("INBOX", description="Folder to search"),
        page: int = Query(1, ge=1, description="Page number"),
        page_size: int = Query(DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
    ):
        """Search emails using FTS with pagination."""
        try:
            result = await api.search_emails(
                query=query,
                folder=folder,
                page=page,
                page_size=page_size,
            )
            return JSONResponse(content=result)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e)) from e

    @router.get("/thread/{thread_id}")
    async def get_thread(
        thread_id: str = FastPath(..., description="Thread ID"),
        include_history: bool = Query(True, description="Include history"),
        detail_level: str = Query("standard", description="Detail level"),
    ):
        """Get email thread with preloading."""
        try:
            result = await api.get_thread(
                thread_id=thread_id,
                include_history=include_history,
                detail_level=detail_level,
            )
            if "error" in result:
                raise HTTPException(status_code=404, detail=result["error"])
            return JSONResponse(content=result)
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e)) from e

    @router.get("/updates")
    async def get_updates(
        since: float = Query(..., description="Unix timestamp"),
    ):
        """Get incremental updates since timestamp."""
        try:
            result = await api.get_incremental_updates(since_timestamp=since)
            return JSONResponse(content=result)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e)) from e

    @router.post("/cache/invalidate")
    async def invalidate_cache(
        scope: str = Query("all", description="Invalidation scope"),
        thread_id: str | None = Query(None, description="Thread ID if scope=thread"),
    ):
        """Invalidate mail cache."""
        try:
            result = await api.invalidate_mail_cache(scope=scope, thread_id=thread_id)
            return JSONResponse(content=result)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e)) from e

    @router.get("/cache/stats")
    async def get_cache_stats():
        """Get cache statistics."""
        try:
            result = await api.get_cache_stats()
            return JSONResponse(content=result)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e)) from e

    return router
