"""
---
Type: Module  
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import logging
import time as _time_module
from collections.abc import Callable
from typing import Any

from aiohttp import web

try:
    from nucleus.interfaces.trace_context import (
        TraceContext,
        clear_trace,
        start_trace,
    )
    _TRACING_AVAILABLE = True
except ImportError:
    TraceContext = None  # type: ignore[assignment,misc]
    def start_trace(name="root"):  # type: ignore[misc]
        return None
    def clear_trace():  # type: ignore[misc]
        pass
    _TRACING_AVAILABLE = False

from .api_types import APIRequest, APIResponse, APIRoute, HTTPMethod  # noqa: F401
from .auth_models import AuthenticatedUser, AuthenticationError

_log = logging.getLogger(__name__)
_tracing_available = _TRACING_AVAILABLE

RATE_LIMIT_RETRY_AFTER: int = 60


class _APIRoutingMixin:
    """Route registration and middleware extracted from APIGateway.

    Provides: register_route, _create_handler, _setup_middleware, _find_route.
    Mixed into APIGateway.
    """

    def register_route(self, route: APIRoute):
        """
        注册 API 路由

        Args:
            route: API 路由对象
        """
        self._routes[route.path] = route

        # 为 aiohttp 注册路由处理器
        for method in route.methods:
            self._app.router.add_route(method.value, route.path, self._create_handler(route))


    def _create_handler(self, route: APIRoute) -> Callable:
        """创建 aiohttp 处理器"""

        async def handler(request: web.Request) -> web.Response:
            _t0 = _time_module.monotonic()
            self._inc("requests_total")
            # 1. 限流检查
            if route.rate_limit:
                client_ip = request.remote or "unknown"
                allowed = self._rate_limiter.is_allowed(
                    client_ip=client_ip, route_path=route.path, config=route.rate_limit
                )

                if not allowed:
                    self._inc("requests_rate_limited")
                    self._record_latency((_time_module.monotonic() - _t0) * 1000)
                    resp = APIResponse.error(
                        "Too Many Requests", status_code=429, code="rate_limit_exceeded"
                    ).to_aiohttp_response()
                    resp.headers["Retry-After"] = str(RATE_LIMIT_RETRY_AFTER)
                    return resp

            # 2. 认证检查
            if route.auth_required:
                token = self._extract_token(request)
                if not token:
                    self._inc("requests_unauthorized")
                    self._record_latency((_time_module.monotonic() - _t0) * 1000)
                    return APIResponse.error(
                        "Unauthorized",
                        status_code=401,
                        code="missing_token",
                        details={"message": "Missing authentication token"},
                    ).to_aiohttp_response()

                try:
                    user = self._oauth2_server.validate_token(token)
                    request["user"] = user
                    self._inc("auth_token_validated")

                    # 3. 范围检查
                    if route.scopes and not route.scopes.issubset(user.scopes):
                        self._inc("requests_forbidden")
                        self._record_latency((_time_module.monotonic() - _t0) * 1000)
                        return APIResponse.error(
                            "Forbidden",
                            status_code=403,
                            code="insufficient_scope",
                            details={"message": "Insufficient scope"},
                        ).to_aiohttp_response()

                except AuthenticationError as e:
                    self._inc("auth_token_invalid")
                    self._inc("requests_unauthorized")
                    self._record_latency((_time_module.monotonic() - _t0) * 1000)
                    return APIResponse.error(
                        "Unauthorized",
                        status_code=401,
                        code=e.code or "authentication_failed",
                        details={"message": str(e)},
                    ).to_aiohttp_response()

            # 4. 提取路径参数
            path_params = route.match(request.path) or {}
            request["path_params"] = path_params

            # 5. 解析请求体
            body = None
            if request.method in ["POST", "PUT", "PATCH"]:
                try:
                    body = await request.json()
                except json.JSONDecodeError:
                    try:
                        text = await request.text()
                        body = {"raw": text}
                    except (OSError, UnicodeDecodeError):
                        body = {}

            # 6. 创建 API 请求对象
            api_request = APIRequest.from_aiohttp(request)
            api_request.body = body

            # 7. 调用路由处理器
            try:
                result = await route.handler(api_request)
                self._inc("requests_ok")
                self._record_latency((_time_module.monotonic() - _t0) * 1000)

                # 如果是 APIResponse，直接转换
                if isinstance(result, APIResponse):
                    return result.to_aiohttp_response()

                # 否则包装为标准响应
                return APIResponse.ok(result).to_aiohttp_response()

            except web.HTTPException:
                raise
            except Exception as e:  # noqa: BLE001
                self._inc("requests_error")
                self._record_latency((_time_module.monotonic() - _t0) * 1000)
                _log.exception(f"Handler exception: {e}")
                return APIResponse.error(
                    "Internal Server Error",
                    status_code=500,
                    code="internal_error",
                    details={"message": str(e)},
                ).to_aiohttp_response()

        return handler


    def _setup_middleware(self):
        """设置中间件"""

        @web.middleware
        async def error_middleware(request: web.Request, handler):
            """错误处理中间件"""
            try:
                return await handler(request)
            except web.HTTPException:
                raise
            except Exception as e:  # noqa: BLE001
                _log.exception(f"Unhandled exception in middleware: {e}")
                return APIResponse.error(
                    "Internal Server Error",
                    status_code=500,
                    code="internal_error",
                    details={"message": str(e)},
                ).to_aiohttp_response()

        @web.middleware
        async def cors_middleware(request: web.Request, handler):
            """CORS 中间件"""
            if request.method == "OPTIONS":
                return web.Response(headers=self._get_cors_headers())

            response = await handler(request)
            for key, value in self._get_cors_headers().items():
                response.headers[key] = value

            return response

        @web.middleware
        async def request_logging_middleware(request: web.Request, handler):
            """请求日志中间件 — propagates X-Trace-ID into a TraceContext."""
            start_time = aiohttp.web.time.time() if hasattr(aiohttp.web, "time") else time.time()

            # Distributed tracing: continue an upstream trace or start a new one.
            trace_ctx: TraceContext | None = None
            _trace_owned = False
            if _tracing_available:
                raw_trace_header = request.headers.get("X-Trace-ID")
                if raw_trace_header:
                    trace_ctx = TraceContext.from_header(raw_trace_header)
                    from nucleus.interfaces.trace_context import _current_trace as _tc_var
                    _tc_var.set(trace_ctx)
                else:
                    trace_ctx = start_trace(name=f"D-Gateway.{request.method}")
                _trace_owned = True
                request["trace_ctx"] = trace_ctx

            try:
                response = await handler(request)
                elapsed = (time.time() - start_time) * 1000  # ms
                _tid = trace_ctx.trace_id[:8] if trace_ctx else ""
                _log.info(
                    f"{request.method} {request.path} - {response.status} - {elapsed:.2f}ms"
                    + (f" trace={_tid}" if _tid else "")
                )
                if trace_ctx is not None:
                    response.headers["X-Trace-ID"] = trace_ctx.to_header()
                return response
            except Exception:
                _log.exception(f"Request failed: {request.method} {request.path}")
                raise
            finally:
                if _trace_owned and _tracing_available:
                    clear_trace()

        import time

        import aiohttp

        @web.middleware
        async def version_middleware(request: web.Request, handler):
            """Inject API version and module identity headers on every response."""
            response = await handler(request)
            response.headers["X-BOS-API-Version"] = "1.0"
            response.headers["X-BOS-Module"] = "D-Gateway"
            return response

        self._app.middlewares.extend(
            [error_middleware, cors_middleware, request_logging_middleware, version_middleware]
        )


    def _find_route(self, path: str, method: str) -> APIRoute | None:
        """查找匹配的路由"""
        for route in self._routes.values():
            if method in [m.value for m in route.methods]:
                params = route.match(path)
                if params:
                    return route
        return None


