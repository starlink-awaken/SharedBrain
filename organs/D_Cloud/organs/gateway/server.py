"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Layer: L3
Domain: D-Cloud
Summary: B-OS Cloud API Gateway - unified entry point for all cloud services.
Authority: organs/D-Cloud/AGENTS.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# API Gateway ≡ Gateway
# 内涵 ≝ {API, Gateway, Cloud}
# 外延 ≝ {e | e ∈ D-Cloud ∧ implements(e, APIGateway)}
# 功能 ⊢ {Request_Routing, Auth, Rate_Limiting, Load_Balancing}
# =============================================================================
import logging
import time
from dataclasses import dataclass

from aiohttp import web

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs) -> None:
            pass


from .auth import JWTAuth
from .rate_limiter import CloudRateLimiter
from .router import Route, Router
from .types import AuthResult, GatewayConfig, Request, Response

_log = logging.getLogger(__name__)


class APIGateway(BaseMembrane):
    """B-OS Cloud API Gateway

    功能:
    1. 统一入口 - 所有云服务的单一入口点
    2. JWT认证 - 基于JWT的身份验证
    3. 请求限流 - 多租户限流控制
    4. 路由分发 - 智能请求路由
    5. 负载均衡 - 服务实例负载均衡
    6. 健康检查 - 服务端点健康监控
    """

    def __init__(self, config: GatewayConfig | None = None):
        """初始化API网关

        Args:
            config: 网关配置
        """
        super().__init__(metadata_path="organs/D_Cloud/organs/gateway/server.py")
        self.config = config or GatewayConfig()
        self.router = Router()
        self.auth = JWTAuth(
            issuer=self.config.auth_issuer,
            audience=self.config.auth_audience,
        )
        self.rate_limiter = CloudRateLimiter(
            default_limit=self.config.rate_limit_default
        )
        self._app = web.Application()
        self._setup_routes()

    def _setup_routes(self) -> None:
        """设置路由处理器"""
        self._app.router.add_route("*", "/{path_info:.*}", self._handle_request)

    async def handle_request(self, request: Request) -> Response:
        """处理API请求

        流程:
        1. 认证
        2. 限流检查
        3. 路由
        4. 转发
        5. 返回响应

        Args:
            request: API请求

        Returns:
            API响应
        """
        start_time = time.time()
        _log.debug(f"Handling request: {request.method} {request.path}")

        # 1. 查找路由
        route = self.router.match(request.path)
        if not route:
            _log.warning(f"No route found for: {request.path}")
            return Response.error("Not found", status=404, code="route_not_found")

        # 2. 认证检查 (如果路由需要)
        tenant_id: str | None = None
        if route.auth_required:
            auth_result = await self._authenticate(request)
            if not auth_result.success:
                _log.warning(f"Authentication failed: {auth_result.error}")
                return Response.error(
                    auth_result.error or "Unauthorized",
                    status=401,
                    code="authentication_failed",
                )
            tenant_id = auth_result.tenant_id

        # 3. 限流检查
        limit_key = tenant_id or request.client_ip
        if not await self.rate_limiter.is_allowed(limit_key, request.path):
            _log.warning(f"Rate limit exceeded for: {limit_key}")
            return Response.error(
                "Rate limit exceeded",
                status=429,
                code="rate_limit_exceeded",
            )

        # 4. 转发请求到目标服务
        try:
            response = await self._forward_request(request, route, tenant_id)
        except (OSError, ConnectionError, TimeoutError) as e:
            _log.error(f"Error forwarding request: {e}")
            return Response.error(
                "Internal server error",
                status=500,
                code="internal_error",
            )

        # 5. 添加响应头
        response.headers["X-Request-ID"] = self._generate_request_id()
        response.headers["X-Response-Time"] = f"{(time.time() - start_time) * 1000:.2f}ms"

        return response

    async def _authenticate(self, request: Request) -> AuthResult:
        """认证请求

        Args:
            request: API请求

        Returns:
            认证结果
        """
        token = await self.auth.extract_token(request)
        if not token:
            return AuthResult(success=False, error="Missing authentication token")
        return await self.auth.authenticate(token)

    async def _forward_request(
        self,
        request: Request,
        route: Route,
        tenant_id: str | None = None,
    ) -> Response:
        """转发请求到目标服务

        Args:
            request: 原始请求
            route: 路由规则
            tenant_id: 租户ID

        Returns:
            服务响应
        """
        # 构建目标URL
        target_url = self._build_target_url(route, request)

        # 添加租户上下文头
        headers = dict(request.headers)
        if tenant_id:
            headers["X-Tenant-ID"] = tenant_id

        # 这里简化处理，实际实现会使用HTTP客户端转发请求
        # 返回模拟响应
        return Response.json(
            {
                "service": route.service,
                "path": request.path,
                "forwarded_to": target_url,
                "tenant_id": tenant_id,
            }
        )

    def _build_target_url(self, route: Route, request: Request) -> str:
        """构建目标服务URL

        Args:
            route: 路由规则
            request: 原始请求

        Returns:
            目标URL
        """
        # 简化的服务发现逻辑
        service_ports = {
            "D_Execution": 8081,
            "D_Memory": 8082,
            "D_Gateway": 8083,
        }
        port = service_ports.get(route.service, 8080)
        return f"http://localhost:{port}{request.path}"

    def _generate_request_id(self) -> str:
        """生成请求ID"""
        import uuid

        return str(uuid.uuid4())[:8]

    async def _handle_request(self, aiohttp_request: web.Request) -> web.Response:
        """aiohttp请求处理器"""
        request = Request.from_aiohttp(aiohttp_request)
        response = await self.handle_request(request)
        return response.to_aiohttp()

    async def start(self, host: str = "0.0.0.0") -> None:
        """启动网关服务器

        Args:
            host: 监听主机
        """
        runner = web.AppRunner(self._app)
        await runner.setup()
        site = web.TCPSite(runner, host, self.config.port)
        await site.start()
        _log.info(f"API Gateway started on {host}:{self.config.port}")

    async def stop(self) -> None:
        """停止网关服务器"""
        await self._app.shutdown()
        _log.info("API Gateway stopped")
