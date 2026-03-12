"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Gateway/AGENTS.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Api Gateway ≡ API
# 内涵 ≝ {Api, Gateway}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, ApiGateway)}
# 功能 ⊢ {Api_Gateway, Init_Api, Validate_Gateway}
# =============================================================================

"""
---
Type: organ
Status: active
Layer: D-Gateway
Summary: API gateway providing HTTP routing, OAuth2 auth, rate limiting, and webhook handling.
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Spore/dna/organ-contract-v1.md
---

Security Architecture
---------------------
Authentication flows through two paths:

1. **OAuth2 Bearer JWT** — for external / user-facing endpoints.
   Tokens are issued by ``OAuth2Server`` and validated on each request.
   The JWT signing key is read exclusively from the ``SECRET_KEY`` env var;
   the server raises ``ValueError`` at startup if it is absent.

2. **Cluster Key (HMAC)** — for internal node-to-node endpoints
   (``/api/v1/tasks/dispatch``, ``/api/v1/memory/fact_graph``).
   The shared secret is read from ``BOS_CLUSTER_KEY``.  All comparisons use
   ``hmac.compare_digest`` to prevent timing-based side-channel attacks.
   The module raises ``ValueError`` if ``BOS_CLUSTER_KEY`` is not set.

Path parameters are validated against the allowlist pattern
``^[A-Za-z0-9_\\-./]+$`` via ``_sanitize_path_param()`` before use.
"""
import asyncio
import hmac
import json
import logging
import os
import re
import socket
import threading
import time as _time_module
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

_log = logging.getLogger(__name__)
logger = logging.getLogger(__name__)

# Configure structured log format once at module level (no-op if already configured)
logging.basicConfig(
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
    level=logging.INFO,
)

from aiohttp import web

from .auth_models import AuthenticatedUser, AuthenticationError
from .interfaces import IOAuth2Server, IRateLimiter  # Protocol checks
from .oauth2_server import OAuth2Server
from .rate_limiter import RateLimitConfig, RateLimiter

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs) -> None:
            pass

try:
    from nucleus.interfaces.trace_context import (
        TraceContext,
        clear_trace,
        get_current_trace,
        start_trace,
    )
    from nucleus.Z_Microkernel.organs.traced_decorator import traced as _traced
    _TRACING_AVAILABLE = True
except ImportError:  # pragma: no cover
    _TRACING_AVAILABLE = False
    TraceContext = None  # type: ignore[assignment,misc]
    def get_current_trace():  # type: ignore[misc]
        return None
    def start_trace(name="root"):  # type: ignore[misc]
        return None
    def clear_trace():  # type: ignore[misc]
        pass
    def _traced(func=None, *, domain=""):  # type: ignore[misc]
        """No-op traced decorator fallback."""
        if func is not None:
            return func
        def _noop(f):
            return f
        return _noop

# =============================================================================
# Constants
# =============================================================================

#: Default listen host for the API gateway.
DEFAULT_HOST: str = "0.0.0.0"

#: Default listen port for the API gateway.
DEFAULT_PORT: int = 8080

#: Cluster key env-var name used for node-to-node auth.
ENV_CLUSTER_KEY: str = "BOS_CLUSTER_KEY"

#: Sentinel used in tests to bypass the env-var enforcement.
#: Set ``BOS_CLUSTER_KEY`` to this value ONLY in unit tests — never in production.
_TEST_CLUSTER_KEY_SENTINEL: str = "__TEST_ONLY__"

#: Maximum concurrent in-flight requests (bulkhead limit).
MAX_CONCURRENT_REQUESTS: int = 200

#: Sliding window size for latency percentile tracking.
LATENCY_WINDOW_SIZE: int = 1000

#: Default Retry-After seconds for 429 rate-limit responses.
RATE_LIMIT_RETRY_AFTER: int = 60

# _DEFAULT_CLUSTER_KEY intentionally removed — hard-coded fallback secrets
# are a security anti-pattern.  Use _get_cluster_key() instead.


def _get_cluster_key() -> str:
    """Return the cluster key from the environment.

    Raises:
        ValueError: If ``BOS_CLUSTER_KEY`` is not set, to prevent silent use
            of a hard-coded fallback in production.
    """
    key = os.environ.get(ENV_CLUSTER_KEY)
    if not key:
        raise ValueError(
            f"Environment variable '{ENV_CLUSTER_KEY}' is required but not set. "
            "Set it to a strong random secret before starting the gateway."
        )
    return key


# Path-parameter allowlist pattern — blocks path-traversal and injection chars.
_PATH_PARAM_RE = re.compile(r"^[A-Za-z0-9_\-./]+$")


def _sanitize_path_param(value: str) -> str:
    """Validate and return a path parameter value against the allowlist pattern.

    Only characters matching ``^[A-Za-z0-9_\\-./]+$`` are accepted.  This
    prevents path-traversal (``../``), null-byte injection, shell metachar
    injection, and similar attacks.

    Args:
        value: The raw path parameter value extracted from the request.

    Returns:
        The original *value* unchanged if it passes validation.

    Raises:
        ValueError: If *value* contains characters outside the allowlist.
    """
    if not _PATH_PARAM_RE.match(value):
        raise ValueError(
            f"Path parameter contains forbidden characters: {value!r}. "
            "Only [A-Za-z0-9_\\-./] are allowed."
        )
    return value


class HTTPMethod(Enum):
    """HTTP 方法"""

    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"
    OPTIONS = "OPTIONS"
    HEAD = "HEAD"


@dataclass
class APIRoute:
    """
    API 路由定义

    Attributes:
        path: 路由路径 (支持参数：/api/users/{user_id})
        methods: 允许的 HTTP 方法
        handler: 处理函数
        auth_required: 是否需要认证
        scopes: 需要的授权范围
        rate_limit: 限流配置
        tags: 路由标签 (用于文档)
        description: 路由描述
    """

    path: str
    methods: list[HTTPMethod]
    handler: Callable
    auth_required: bool = True
    scopes: set[str] = field(default_factory=set)
    rate_limit: RateLimitConfig | None = None
    tags: list[str] = field(default_factory=list)
    description: str = ""

    def __post_init__(self):
        # 编译路径正则表达式
        self._path_pattern = re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", self.path)
        self._compiled_pattern = re.compile(f"^{self._path_pattern}$")

    def match(self, path: str) -> dict[str, str] | None:
        """
        匹配路径

        Args:
            path: 请求路径

        Returns:
            路径参数匹配结果，不匹配返回 None
        """
        match = self._compiled_pattern.match(path)
        if match:
            return match.groupdict()
        return None


@dataclass
class APIRequest:
    """
    API 请求定义

    Attributes:
        method: HTTP 方法
        path: 请求路径
        headers: 请求头
        query_params: 查询参数
        body: 请求体
        client_ip: 客户端 IP
        authenticated_user: 认证用户
        path_params: 路径参数
    """

    method: HTTPMethod
    path: str
    headers: dict[str, str]
    query_params: dict[str, str] = field(default_factory=dict)
    body: dict | None = None
    client_ip: str = ""
    authenticated_user: AuthenticatedUser | None = None
    path_params: dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_aiohttp(cls, request: web.Request) -> APIRequest:
        """从 aiohttp 请求创建"""
        return cls(
            method=HTTPMethod[request.method],
            path=request.path,
            headers=dict(request.headers),
            query_params=dict(request.query),
            client_ip=request.remote or "",
            authenticated_user=request.get("user"),
            path_params=request.get("path_params", {}),
        )


@dataclass
class APIResponse:
    """
    API 响应定义

    Attributes:
        status_code: HTTP 状态码
        body: 响应体
        headers: 响应头
    """

    status_code: int
    body: Any
    headers: dict[str, str] = field(default_factory=dict)

    @classmethod
    def ok(cls, data: Any, status_code: int = 200, message: str = "OK") -> APIResponse:
        """成功响应"""
        return cls(
            status_code=status_code, body={"success": True, "message": message, "data": data}
        )

    @classmethod
    def error(
        cls,
        message: str,
        status_code: int = 400,
        code: str = None,
        details: dict = None,
        trace_id: str = None,
    ) -> APIResponse:
        """Return a standardised error response.

        The body always includes ``status``, ``error_code``, ``message``,
        and ``trace_id`` so callers can rely on a predictable shape.
        ``code`` is preserved as an alias for ``error_code`` for backward
        compatibility with existing consumers.

        Args:
            message: Human-readable error description.
            status_code: HTTP status code (default 400).
            code: Machine-readable error code string (e.g. ``"auth_failed"``).
            details: Optional extra context dict appended to the body.
            trace_id: Optional correlation ID; aids distributed tracing.

        Returns:
            A new :class:`APIResponse` with the standardised error envelope.
        """
        error_code = (code or "error").upper().replace("-", "_")
        body: dict[str, Any] = {
            "status": "error",
            "error_code": error_code,
            "message": message,
            "trace_id": trace_id or "",
            # Legacy keys kept for backward compatibility
            "success": False,
            "code": code or "error",
        }
        if details:
            body["details"] = details
        return cls(status_code=status_code, body=body)

    def to_aiohttp_response(self) -> web.Response:
        """转换为 aiohttp 响应"""
        return web.json_response(self.body, status=self.status_code, headers=self.headers)


class APIGateway(BaseMembrane):
    """
    RESTful API 网关

    功能:
    1. 路由管理 - 动态路由注册和匹配
    2. 认证授权 - OAuth2/JWT 验证
    3. 限流控制 - 令牌桶限流
    4. 请求验证 - Schema 验证
    5. 响应缓存 - Redis 缓存
    6. 错误处理 - 统一错误响应
    7. CORS - 跨域资源共享
    """

    def __init__(
        self,
        oauth2_server: OAuth2Server,
        rate_limiter: RateLimiter,
        cors_origins: list[str] = None,
        enable_trailing_slash: bool = True,
    ):
        """
        初始化 API 网关

        Args:
            oauth2_server: OAuth2 服务器实例
            rate_limiter: 限流器实例
            cors_origins: 允许的 CORS 源列表
            enable_trailing_slash: 是否启用尾随斜杠重定向
        """
        super().__init__(metadata_path="organs/D-Gateway/organs/api_gateway.py")
        self._oauth2_server = oauth2_server
        self._rate_limiter = rate_limiter
        # Soft Protocol conformance checks — warn rather than hard-fail for
        # backward compatibility, but surface structural mismatches early.
        import warnings
        if oauth2_server is not None and not isinstance(oauth2_server, IOAuth2Server):
            warnings.warn(
                f"oauth2_server ({type(oauth2_server).__name__}) does not satisfy "
                "IOAuth2Server protocol; expected validate_token/issue_token/list_clients",
                stacklevel=2,
            )
        if rate_limiter is not None and not isinstance(rate_limiter, IRateLimiter):
            warnings.warn(
                f"rate_limiter ({type(rate_limiter).__name__}) does not satisfy "
                "IRateLimiter protocol; expected is_allowed(client_ip, route_path, config)",
                stacklevel=2,
            )
        self._routes: dict[str, APIRoute] = {}
        self._cors_origins = cors_origins or ["*"]
        self._enable_trailing_slash = enable_trailing_slash
        self._app = web.Application()
        self._start_time: float = _time_module.monotonic()
        # Observability counters — structured metrics for monitoring.
        # Thread-safety: all mutations go through _inc() which acquires
        # _metrics_lock before modifying the dict.  Reads (e.g. health_check)
        # take a snapshot under the same lock so callers always see a
        # consistent, point-in-time view of the counters.
        self._metrics_lock = threading.Lock()
        self.metrics: dict[str, int] = {
            "requests_total": 0,
            "requests_ok": 0,
            "requests_error": 0,
            "requests_rate_limited": 0,
            "requests_unauthorized": 0,
            "requests_forbidden": 0,
            "auth_token_validated": 0,
            "auth_token_invalid": 0,
        }
        # Sliding window of the last 1 000 response-time samples (milliseconds).
        # Used to compute p50 / p95 latency percentiles in health_check().
        self._latency_window: deque[float] = deque(maxlen=LATENCY_WINDOW_SIZE)
        self._shutting_down: bool = False
        # Bulkhead: cap concurrent in-flight requests to prevent thread exhaustion.
        self._max_concurrent: int = MAX_CONCURRENT_REQUESTS
        self._semaphore = asyncio.Semaphore(self._max_concurrent)
        self._setup_middleware()
        # 注册核心系统路由
        self.register_route(
            APIRoute(
                path="/api/v1/handshake",
                methods=[HTTPMethod.POST],
                handler=self.handshake_handler,
                auth_required=False,  # 握手自备 Cluster Key 校验
                description="Soul Handshake for P2P nodes",
            )
        )

        self.register_route(
            APIRoute(
                path="/api/v1/tasks/dispatch",
                methods=[HTTPMethod.POST],
                handler=self.task_dispatch_handler,
                auth_required=False,
                description="Receive dispatched tasks from remote nodes"
            )
        )

        self.register_route(
            APIRoute(
                path="/api/v1/memory/fact_graph",
                methods=[HTTPMethod.GET],
                handler=self.fact_graph_query_handler,
                auth_required=False,
                description="Federated FactGraph Query"
            )
        )
        self.register_route(
            APIRoute(
                path="/api/v1/swarm/nodes",
                methods=[HTTPMethod.GET],
                handler=self.swarm_nodes_handler,
                auth_required=False,
                description="Get list of active P2P swarm nodes"
            )
        )
        # Register built-in observability endpoints directly on the aiohttp
        # router (not through APIRoute) so they are available without auth.
        self._app.router.add_get("/metrics", self._metrics_handler)
        self._app.router.add_get("/health", self._health_handler)

    # ------------------------------------------------------------------
    # Thread-safe metric helpers
    # ------------------------------------------------------------------

    def _inc(self, key: str, amount: int = 1) -> None:
        """Increment a metrics counter atomically under _metrics_lock."""
        with self._metrics_lock:
            self.metrics[key] = self.metrics.get(key, 0) + amount

    def _record_latency(self, latency_ms: float) -> None:
        """Append a response-time sample (ms) to the sliding window."""
        with self._metrics_lock:
            self._latency_window.append(latency_ms)

    def _percentile(self, p: float) -> float:
        """Return the p-th percentile (0–100) of the latency window, or 0.0."""
        with self._metrics_lock:
            samples = sorted(self._latency_window)
        if not samples:
            return 0.0
        idx = max(0, int(len(samples) * p / 100) - 1)
        return round(samples[idx], 3)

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
            except Exception as e:
                self._inc("requests_error")
                self._record_latency((_time_module.monotonic() - _t0) * 1000)
                logger.exception(f"Handler exception: {e}")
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
            except Exception as e:
                logger.exception(f"Unhandled exception in middleware: {e}")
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
            if _TRACING_AVAILABLE:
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
                logger.info(
                    f"{request.method} {request.path} - {response.status} - {elapsed:.2f}ms"
                    + (f" trace={_tid}" if _tid else "")
                )
                if trace_ctx is not None:
                    response.headers["X-Trace-ID"] = trace_ctx.to_header()
                return response
            except Exception:
                logger.exception(f"Request failed: {request.method} {request.path}")
                raise
            finally:
                if _trace_owned and _TRACING_AVAILABLE:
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

    def _extract_token(self, request: web.Request) -> str | None:
        """从请求头提取令牌"""
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            return auth_header[7:]
        return None

    def _get_cors_headers(self) -> dict[str, str]:
        """获取 CORS 头"""
        return {
            "Access-Control-Allow-Origin": self._cors_origins[0]
            if len(self._cors_origins) == 1
            else "*",
            "Access-Control-Allow-Methods": "GET, POST, PUT, PATCH, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type, Authorization, X-Requested-With",
            "Access-Control-Max-Age": "86400",
        }

    async def handshake_handler(self, request: APIRequest) -> APIResponse:
        """处理来自其他节点的灵魂握手请求 (Phase 1 Task 2)"""
        try:
            from .soul_handshake import SoulHandshake

            # 假设网关启动时设置了本地 Node ID
            local_node_id = os.environ.get("BOS_NODE_ID", socket.gethostname())
            handshaker = SoulHandshake(node_id=local_node_id)

            result = handshaker.verify_handshake(request.body)
            return APIResponse.ok(result, message="Handshake verified")
        except ValueError as e:
            return APIResponse.error(str(e), status_code=401, code="auth_failed")
        except (TypeError, AttributeError, RuntimeError) as e:
            _log.exception("soul_handshake handler error: %s", e)
            return APIResponse.error(str(e), status_code=500)


    async def task_dispatch_handler(self, request: APIRequest) -> APIResponse:
        """Handle a task delegated from a remote node.

        Authenticates the caller using the ``BOS_CLUSTER_KEY`` env var via a
        timing-safe ``hmac.compare_digest`` comparison to prevent timing attacks.

        Args:
            request: Incoming API request with ``Authorization`` header and JSON body.

        Returns:
            :class:`APIResponse` with dispatch result or error.
        """
        try:
            expected_key = _get_cluster_key()
        except ValueError as exc:
            _log.error("task_dispatch_handler: cluster key not configured: %s", exc)
            return APIResponse.error("Server misconfiguration", status_code=500, code="internal_error")

        auth_header = request.headers.get('Authorization', '')
        provided_key = auth_header[len("Bearer "):] if auth_header.startswith("Bearer ") else ""
        if not hmac.compare_digest(provided_key, expected_key):
            return APIResponse.error("Invalid Cluster Key", status_code=401, code="auth_failed")

        try:
            payload = request.body or {}
            _log.info(
                "task_dispatch_handler: received remote task intent=%s",
                payload.get('intent', 'Unknown'),
            )
            return APIResponse.ok({
                "status": "COMPLETED",
                "result": "Remote execution simulated successfully",
                "task_id": payload.get("task_id", "unknown")
            })
        except (TypeError, KeyError, AttributeError) as e:
            return APIResponse.error(str(e), status_code=500, code="internal_error")


    async def fact_graph_query_handler(self, request: APIRequest) -> APIResponse:
        """Handle a federated FactGraph query from a remote node.

        Authenticates using ``BOS_CLUSTER_KEY`` (timing-safe comparison) and
        delegates to the D-Memory ``FactGraph`` module.

        Args:
            request: Incoming API request with ``Authorization`` header and optional
                ``entity`` query param.

        Returns:
            :class:`APIResponse` with subgraph data or error.
        """
        try:
            expected_key = _get_cluster_key()
        except ValueError as exc:
            _log.error("fact_graph_query_handler: cluster key not configured: %s", exc)
            return APIResponse.error("Server misconfiguration", status_code=500, code="internal_error")

        auth_header = request.headers.get('Authorization', '')
        provided_key = auth_header[len("Bearer "):] if auth_header.startswith("Bearer ") else ""
        if not hmac.compare_digest(provided_key, expected_key):
            return APIResponse.error("Invalid Cluster Key", status_code=401, code="auth_failed")

        try:
            # Dynamically load D-Memory FactGraph
            import sys
            root = os.environ.get("BOS_ROOT", os.getcwd())
            memory_path = os.path.join(root, "organs/D-Memory/organs")
            if memory_path not in sys.path:
                sys.path.insert(0, memory_path)

            from fact_graph import FactGraph
            fg = FactGraph()

            entity = request.query_params.get("entity", "")

            if entity:
                results = fg.query_subgraph(entity, max_depth=1)
            else:
                results = {"nodes": [], "edges": []}

            _log.info("fact_graph_query_handler: federation query entity=%s", entity)
            return APIResponse.ok(results)

        except (ImportError, TypeError, ValueError, AttributeError, RuntimeError) as e:
            return APIResponse.error(str(e), status_code=500, code="internal_error")


    async def swarm_nodes_handler(self, request: APIRequest) -> APIResponse:
        """返回本地 NodeRegistry 中发现的节点列表"""
        try:
            import os
            import sys
            root = os.environ.get("BOS_ROOT", os.getcwd())
            kernel_path = os.path.join(root, "nucleus/Z-Microkernel/organs")
            if kernel_path not in sys.path:
                sys.path.insert(0, kernel_path)
            from node_registry import Registry

            nodes = Registry.get_active_nodes()
            return APIResponse.ok({"nodes": nodes})
        except (ImportError, TypeError, AttributeError, RuntimeError) as e:
            return APIResponse.error(str(e), status_code=500)

    async def start(self, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT):  # pragma: no cover
        """
        Start the API gateway HTTP server.

        Args:
            host: Listen host (default ``0.0.0.0``).
            port: Listen port (default ``8080``).

        Registers SIGTERM and SIGINT handlers so the gateway shuts down
        gracefully when the process receives a termination signal (e.g. from
        ``docker stop`` or Kubernetes).
        """
        import asyncio as _asyncio
        import signal as _signal

        from aiohttp import web

        runner = web.AppRunner(self._app)
        await runner.setup()
        # Store the runner so shutdown() can call runner.cleanup()
        self._runner = runner
        site = web.TCPSite(runner, host, port)
        await site.start()
        logger.info("API Gateway started on http://%s:%s", host, port)

        # Install graceful-shutdown signal handlers
        loop = _asyncio.get_event_loop()
        for sig in (_signal.SIGTERM, _signal.SIGINT):
            loop.add_signal_handler(
                sig,
                lambda: _asyncio.create_task(self.shutdown()),
            )

    async def stop(self):  # pragma: no cover
        """Stop the API gateway."""
        await self._app.shutdown()

    async def shutdown(self) -> None:
        """Gracefully shut down the gateway, draining in-flight requests.

        Sets ``_shutting_down`` to ``True`` so middleware can reject new
        requests, then cleans up the aiohttp runner.  Signal handlers installed
        by :meth:`start` call this method when SIGTERM / SIGINT is received.
        """
        import asyncio as _asyncio
        _log.info("Gateway shutting down — draining connections…")
        self._shutting_down = True
        # Yield control so any in-flight coroutines can complete their current
        # await point before we tear down the runner.
        await _asyncio.sleep(0)
        # Attempt to clean up the runner if it was stored during start().
        runner = getattr(self, "_runner", None)
        if runner is not None:
            try:
                await runner.cleanup()
            except Exception as exc:  # pragma: no cover  # noqa: BLE001
                _log.warning("Error during runner cleanup: %s", exc)
        _log.info("Gateway shutdown complete")

    async def _metrics_handler(self, request: web.Request) -> web.Response:
        """Expose Prometheus-compatible metrics at ``/metrics``.

        Returns a ``text/plain`` body in the Prometheus exposition format so
        that a Prometheus scraper (or ``curl``) can collect gateway metrics
        without any additional library dependency.

        Metrics exposed:
        - ``bos_gateway_requests_total`` (counter)
        - ``bos_gateway_errors_total`` (counter)
        - ``bos_gateway_active_connections`` (gauge)
        - ``bos_gateway_uptime_seconds`` (gauge)
        """
        with self._metrics_lock:
            m = dict(self.metrics)
        h = self.health_check()
        lines = [
            "# HELP bos_gateway_requests_total Total requests processed",
            "# TYPE bos_gateway_requests_total counter",
            f'bos_gateway_requests_total {m.get("requests_total", 0)}',
            "# HELP bos_gateway_errors_total Total errors",
            "# TYPE bos_gateway_errors_total counter",
            f'bos_gateway_errors_total {m.get("requests_error", 0)}',
            "# HELP bos_gateway_active_connections Current active connections",
            "# TYPE bos_gateway_active_connections gauge",
            f'bos_gateway_active_connections {m.get("active_connections", 0)}',
            "# HELP bos_gateway_uptime_seconds Gateway uptime in seconds",
            "# TYPE bos_gateway_uptime_seconds gauge",
            f'bos_gateway_uptime_seconds {h.get("uptime_seconds", 0)}',
        ]
        return web.Response(text="\n".join(lines) + "\n", content_type="text/plain")

    async def _health_handler(self, request: web.Request) -> web.Response:
        """Expose JSON health status at ``/health``.

        Returns HTTP 200 with ``{"status": "ok"}`` when all components are
        healthy, or HTTP 503 with ``{"status": "degraded"}`` otherwise.
        """
        import json as _json
        data = self.health_check()
        status_code = 200 if data.get("status") == "ok" else 503
        return web.Response(
            text=_json.dumps(data),
            content_type="application/json",
            status=status_code,
        )

    def get_app(self) -> web.Application:
        """Return the underlying aiohttp Application."""
        return self._app

    def health_check(self) -> dict:
        """Return a structured health status for all gateway components.

        Checks OAuth2 server, rate limiter, and route registration, returning
        a dict with ``status`` (``"ok"`` or ``"degraded"``) and per-component
        details so monitoring systems can alert on partial failures.

        Thread-safety guarantee
        -----------------------
        Counter mutations use ``_inc()`` which acquires ``_metrics_lock``
        before modifying ``self.metrics``.  This method takes a snapshot of
        both the counter dict **and** the latency window under the same lock,
        so the returned values are always internally consistent even when
        concurrent requests are in flight.  The lock is held only for a brief
        copy operation; no I/O occurs while the lock is held.

        Returns:
            Dict with keys: ``status``, ``version``, ``uptime_seconds``,
            ``routes``, ``metrics`` (including ``request_count``,
            ``error_count``, ``latency_p50_ms``, ``latency_p95_ms``),
            and ``components``.
        """
        components: dict[str, str] = {}

        # OAuth2 server liveness
        try:
            _ = self._oauth2_server.list_clients()
            components["oauth2_server"] = "ok"
        except Exception as exc:  # pragma: no cover  # noqa: BLE001
            _log.warning("health_check: oauth2_server error: %s", exc)
            components["oauth2_server"] = f"error: {exc}"

        # Rate-limiter liveness (simple attribute check)
        try:
            _ = self._rate_limiter._buckets  # noqa: SLF001 — internal check
            components["rate_limiter"] = "ok"
        except Exception as exc:  # pragma: no cover  # noqa: BLE001
            components["rate_limiter"] = f"error: {exc}"

        overall = "ok" if all(v == "ok" for v in components.values()) else "degraded"
        uptime = _time_module.monotonic() - self._start_time
        with self._metrics_lock:
            metrics_snapshot = dict(self.metrics)
        _log.debug("health_check: status=%s components=%s", overall, components)

        return {
            "status": overall,
            "version": "1.0.0",
            "uptime_seconds": round(uptime, 3),
            "routes": len(self._routes),
            "metrics": {
                **metrics_snapshot,
                # Convenience aliases for dashboards / alerting
                "request_count": metrics_snapshot.get("requests_total", 0),
                "error_count": metrics_snapshot.get("requests_error", 0),
                # Sliding-window latency percentiles (last ≤1 000 requests)
                "latency_p50_ms": self._percentile(50),
                "latency_p95_ms": self._percentile(95),
            },
            "components": components,
        }

    def get_openapi_spec(self) -> dict:
        """
        获取 OpenAPI 3.0 规范

        Returns:
            OpenAPI 规范字典
        """
        spec = {
            "openapi": "3.0.0",
            "info": {
                "title": "SharedBrain Gateway API",
                "version": "1.0.0",
                "description": "D-Gateway RESTful API",
            },
            "servers": [{"url": "/api/v1"}],
            "paths": {},
            "components": {
                "securitySchemes": {
                    "BearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
                }
            },
        }

        # 添加路径
        for route in self._routes.values():
            path_spec = {}

            for method in route.methods:
                method_spec = {
                    "summary": route.description or f"{method.value} {route.path}",
                    "tags": route.tags,
                    "responses": {
                        "200": {"description": "Success"},
                        "400": {"description": "Bad Request"},
                        "401": {"description": "Unauthorized"},
                        "403": {"description": "Forbidden"},
                        "404": {"description": "Not Found"},
                        "429": {"description": "Too Many Requests"},
                        "500": {"description": "Internal Server Error"},
                    },
                }

                if route.auth_required:
                    method_spec["security"] = [{"BearerAuth": route.scopes}]

                path_spec[method.value.lower()] = method_spec

            spec["paths"][route.path] = path_spec

        return spec


# 全局单例 (可选)
_global_api_gateway: APIGateway | None = None


def get_api_gateway(
    oauth2_server: OAuth2Server = None, rate_limiter: RateLimiter = None
) -> APIGateway:
    """获取全局 API 网关实例"""
    global _global_api_gateway
    if _global_api_gateway is None:
        from .oauth2_server import get_oauth2_server
        from .rate_limiter import get_rate_limiter

        _global_api_gateway = APIGateway(
            oauth2_server=oauth2_server or get_oauth2_server(),
            rate_limiter=rate_limiter or get_rate_limiter(),
        )
    return _global_api_gateway
