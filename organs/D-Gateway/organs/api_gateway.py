# =============================================================================
# D-Gateway API Gateway
# =============================================================================
# RESTful API Gateway with authentication, rate limiting, and CORS
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'D-Gateway RESTful API Gateway'
---
"""

from aiohttp import web
from typing import Dict, List, Optional, Callable, Any, Set
from dataclasses import dataclass, field
from enum import Enum
import re
import logging
import json

from .oauth2_server import OAuth2Server
from .rate_limiter import RateLimiter, RateLimitConfig
from .auth_models import AuthenticatedUser, AuthenticationError

logger = logging.getLogger(__name__)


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
    methods: List[HTTPMethod]
    handler: Callable
    auth_required: bool = True
    scopes: Set[str] = field(default_factory=set)
    rate_limit: Optional[RateLimitConfig] = None
    tags: List[str] = field(default_factory=list)
    description: str = ""

    def __post_init__(self):
        # 编译路径正则表达式
        self._path_pattern = re.sub(
            r'\{(\w+)\}',
            r'(?P<\1>[^/]+)',
            self.path
        )
        self._compiled_pattern = re.compile(f'^{self._path_pattern}$')

    def match(self, path: str) -> Optional[Dict[str, str]]:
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
    headers: Dict[str, str]
    query_params: Dict[str, str] = field(default_factory=dict)
    body: Optional[Dict] = None
    client_ip: str = ""
    authenticated_user: Optional[AuthenticatedUser] = None
    path_params: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_aiohttp(cls, request: web.Request) -> 'APIRequest':
        """从 aiohttp 请求创建"""
        return cls(
            method=HTTPMethod[request.method],
            path=request.path,
            headers=dict(request.headers),
            query_params=dict(request.query),
            client_ip=request.remote or "",
            authenticated_user=request.get('user'),
            path_params=request.get('path_params', {})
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
    headers: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def ok(cls, data: Any, status_code: int = 200, message: str = "OK") -> 'APIResponse':
        """成功响应"""
        return cls(
            status_code=status_code,
            body={
                'success': True,
                'message': message,
                'data': data
            }
        )

    @classmethod
    def error(
        cls,
        message: str,
        status_code: int = 400,
        code: str = None,
        details: Dict = None
    ) -> 'APIResponse':
        """错误响应"""
        body = {
            'success': False,
            'message': message,
        }
        if code:
            body['code'] = code
        if details:
            body['details'] = details

        return cls(status_code=status_code, body=body)

    def to_aiohttp_response(self) -> web.Response:
        """转换为 aiohttp 响应"""
        return web.json_response(
            self.body,
            status=self.status_code,
            headers=self.headers
        )


class APIGateway:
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
        cors_origins: List[str] = None,
        enable_trailing_slash: bool = True
    ):
        """
        初始化 API 网关

        Args:
            oauth2_server: OAuth2 服务器实例
            rate_limiter: 限流器实例
            cors_origins: 允许的 CORS 源列表
            enable_trailing_slash: 是否启用尾随斜杠重定向
        """
        self._oauth2_server = oauth2_server
        self._rate_limiter = rate_limiter
        self._routes: Dict[str, APIRoute] = {}
        self._cors_origins = cors_origins or ['*']
        self._enable_trailing_slash = enable_trailing_slash
        self._app = web.Application()
        self._setup_middleware()

    def register_route(self, route: APIRoute):
        """
        注册 API 路由

        Args:
            route: API 路由对象
        """
        self._routes[route.path] = route

        # 为 aiohttp 注册路由处理器
        for method in route.methods:
            self._app.router.add_route(
                method.value,
                route.path,
                self._create_handler(route)
            )

    def _create_handler(self, route: APIRoute) -> Callable:
        """创建 aiohttp 处理器"""
        async def handler(request: web.Request) -> web.Response:
            # 1. 限流检查
            if route.rate_limit:
                client_ip = request.remote or "unknown"
                allowed = self._rate_limiter.is_allowed(
                    client_ip=client_ip,
                    route_path=route.path,
                    config=route.rate_limit
                )

                if not allowed:
                    return APIResponse.error(
                        "Too Many Requests",
                        status_code=429,
                        code='rate_limit_exceeded'
                    ).to_aiohttp_response()

            # 2. 认证检查
            if route.auth_required:
                token = self._extract_token(request)
                if not token:
                    return APIResponse.error(
                        "Unauthorized",
                        status_code=401,
                        code='missing_token',
                        details={'message': 'Missing authentication token'}
                    ).to_aiohttp_response()

                try:
                    user = self._oauth2_server.validate_token(token)
                    request['user'] = user

                    # 3. 范围检查
                    if route.scopes and not route.scopes.issubset(user.scopes):
                        return APIResponse.error(
                            "Forbidden",
                            status_code=403,
                            code='insufficient_scope',
                            details={'message': 'Insufficient scope'}
                        ).to_aiohttp_response()

                except AuthenticationError as e:
                    return APIResponse.error(
                        "Unauthorized",
                        status_code=401,
                        code=e.code or 'authentication_failed',
                        details={'message': str(e)}
                    ).to_aiohttp_response()

            # 4. 提取路径参数
            path_params = route.match(request.path) or {}
            request['path_params'] = path_params

            # 5. 解析请求体
            body = None
            if request.method in ['POST', 'PUT', 'PATCH']:
                try:
                    body = await request.json()
                except json.JSONDecodeError:
                    try:
                        text = await request.text()
                        body = {'raw': text}
                    except Exception:
                        body = {}

            # 6. 创建 API 请求对象
            api_request = APIRequest.from_aiohttp(request)
            api_request.body = body

            # 7. 调用路由处理器
            try:
                result = await route.handler(api_request)

                # 如果是 APIResponse，直接转换
                if isinstance(result, APIResponse):
                    return result.to_aiohttp_response()

                # 否则包装为标准响应
                return APIResponse.ok(result).to_aiohttp_response()

            except web.HTTPException:
                raise
            except Exception as e:
                logger.exception(f"Handler exception: {e}")
                return APIResponse.error(
                    "Internal Server Error",
                    status_code=500,
                    code='internal_error',
                    details={'message': str(e)}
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
                    code='internal_error',
                    details={'message': str(e)}
                ).to_aiohttp_response()

        @web.middleware
        async def cors_middleware(request: web.Request, handler):
            """CORS 中间件"""
            if request.method == 'OPTIONS':
                return web.Response(
                    headers=self._get_cors_headers()
                )

            response = await handler(request)
            for key, value in self._get_cors_headers().items():
                response.headers[key] = value

            return response

        @web.middleware
        async def request_logging_middleware(request: web.Request, handler):
            """请求日志中间件"""
            start_time = aiohttp.web.time.time() if hasattr(aiohttp.web, 'time') else time.time()

            try:
                response = await handler(request)

                elapsed = (time.time() - start_time) * 1000  # ms
                logger.info(
                    f"{request.method} {request.path} - "
                    f"{response.status} - {elapsed:.2f}ms"
                )

                return response
            except Exception as e:
                logger.exception(f"Request failed: {request.method} {request.path}")
                raise

        import aiohttp
        import time

        self._app.middlewares.extend([
            error_middleware,
            cors_middleware,
            request_logging_middleware
        ])

    def _find_route(self, path: str, method: str) -> Optional[APIRoute]:
        """查找匹配的路由"""
        for route in self._routes.values():
            if method in [m.value for m in route.methods]:
                params = route.match(path)
                if params:
                    return route
        return None

    def _extract_token(self, request: web.Request) -> Optional[str]:
        """从请求头提取令牌"""
        auth_header = request.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            return auth_header[7:]
        return None

    def _get_cors_headers(self) -> Dict[str, str]:
        """获取 CORS 头"""
        return {
            'Access-Control-Allow-Origin': self._cors_origins[0] if len(self._cors_origins) == 1 else '*',
            'Access-Control-Allow-Methods': 'GET, POST, PUT, PATCH, DELETE, OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type, Authorization, X-Requested-With',
            'Access-Control-Max-Age': '86400',
        }

    async def start(self, host: str = '0.0.0.0', port: int = 8080):
        """
        启动 API 网关

        Args:
            host: 监听地址
            port: 监听端口
        """
        from aiohttp import web

        runner = web.AppRunner(self._app)
        await runner.setup()
        site = web.TCPSite(runner, host, port)
        await site.start()
        logger.info(f"API Gateway started on http://{host}:{port}")

    async def stop(self):
        """停止 API 网关"""
        await self._app.shutdown()

    def get_app(self) -> web.Application:
        """获取底层 aiohttp 应用"""
        return self._app

    def get_openapi_spec(self) -> Dict:
        """
        获取 OpenAPI 3.0 规范

        Returns:
            OpenAPI 规范字典
        """
        spec = {
            'openapi': '3.0.0',
            'info': {
                'title': 'SharedBrain Gateway API',
                'version': '1.0.0',
                'description': 'D-Gateway RESTful API'
            },
            'servers': [
                {'url': '/api/v1'}
            ],
            'paths': {},
            'components': {
                'securitySchemes': {
                    'BearerAuth': {
                        'type': 'http',
                        'scheme': 'bearer',
                        'bearerFormat': 'JWT'
                    }
                }
            }
        }

        # 添加路径
        for route in self._routes.values():
            path_spec = {}

            for method in route.methods:
                method_spec = {
                    'summary': route.description or f'{method.value} {route.path}',
                    'tags': route.tags,
                    'responses': {
                        '200': {'description': 'Success'},
                        '400': {'description': 'Bad Request'},
                        '401': {'description': 'Unauthorized'},
                        '403': {'description': 'Forbidden'},
                        '404': {'description': 'Not Found'},
                        '429': {'description': 'Too Many Requests'},
                        '500': {'description': 'Internal Server Error'}
                    }
                }

                if route.auth_required:
                    method_spec['security'] = [{'BearerAuth': route.scopes}]

                path_spec[method.value.lower()] = method_spec

            spec['paths'][route.path] = path_spec

        return spec


# 全局单例 (可选)
_global_api_gateway: Optional[APIGateway] = None


def get_api_gateway(
    oauth2_server: OAuth2Server = None,
    rate_limiter: RateLimiter = None
) -> APIGateway:
    """获取全局 API 网关实例"""
    global _global_api_gateway
    if _global_api_gateway is None:
        from .oauth2_server import get_oauth2_server
        from .rate_limiter import get_rate_limiter

        _global_api_gateway = APIGateway(
            oauth2_server=oauth2_server or get_oauth2_server(),
            rate_limiter=rate_limiter or get_rate_limiter()
        )
    return _global_api_gateway
