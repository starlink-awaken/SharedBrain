"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Layer: L3
Domain: D-Cloud
Summary: API request router for B-OS Cloud Gateway.
Authority: organs/D-Cloud/AGENTS.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Router ≡ Module
# 内涵 ≝ {Route, Path, Service}
# 外延 ≝ {e | e ∈ D-Cloud ∧ implements(e, Router)}
# 功能 ⊢ {Path_Matching, Service_Routing, Load_Balancing}
# =============================================================================
import logging
import re
from collections.abc import Callable
from dataclasses import dataclass, field

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs) -> None:
            pass


_log = logging.getLogger(__name__)


@dataclass
class Route:
    """路由规则

    Attributes:
        path: 路径模式 (支持通配符 *)
        service: 目标服务名称
        methods: 允许的HTTP方法
        rate_limit: 限流配置 (格式: "100/min")
        auth_required: 是否需要认证
        priority: 优先级 (数字越小优先级越高)
        strip_prefix: 是否移除前缀
    """

    path: str
    service: str
    methods: list[str] = field(default_factory=lambda: ["GET", "POST", "PUT", "DELETE"])
    rate_limit: str = "100/min"
    auth_required: bool = True
    priority: int = 100
    strip_prefix: bool = False

    def __post_init__(self):
        """编译路径模式为正则表达式"""
        # 将通配符路径转换为正则表达式
        pattern = self.path
        pattern = pattern.replace("**", "<<<DOUBLESTAR>>>")
        pattern = pattern.replace("*", "[^/]*")
        pattern = pattern.replace("<<<DOUBLESTAR>>>", ".*")
        pattern = pattern.replace("?", "[^/]")
        # 处理路径参数 :param
        pattern = re.sub(r":(\w+)", r"(?P<\1>[^/]+)", pattern)
        self._pattern = re.compile(f"^{pattern}$")

    def matches(self, path: str, method: str = "GET") -> bool:
        """检查路径是否匹配

        Args:
            path: 请求路径
            method: HTTP方法

        Returns:
            是否匹配
        """
        if method not in self.methods:
            return False
        return bool(self._pattern.match(path))

    def extract_params(self, path: str) -> dict[str, str]:
        """提取路径参数

        Args:
            path: 请求路径

        Returns:
            参数字典
        """
        match = self._pattern.match(path)
        if match:
            return match.groupdict()
        return {}


class Router(BaseMembrane):
    """API路由器

    功能:
    1. 路径匹配 - 支持通配符和路径参数
    2. 方法过滤 - 按HTTP方法路由
    3. 优先级排序 - 优先匹配高优先级路由
    4. 服务发现 - 解析目标服务地址
    """

    def __init__(self):
        """初始化路由器"""
        super().__init__(metadata_path="organs/D_Cloud/organs/gateway/router.py")
        self._routes: list[Route] = []
        self._service_registry: dict[str, list[str]] = {}

    def add_route(
        self,
        path: str,
        service: str,
        methods: list[str] | None = None,
        rate_limit: str = "100/min",
        auth_required: bool = True,
        priority: int = 100,
        strip_prefix: bool = False,
    ) -> Route:
        """添加路由规则

        Args:
            path: 路径模式
            service: 目标服务
            methods: 允许的HTTP方法
            rate_limit: 限流配置
            auth_required: 是否需要认证
            priority: 优先级
            strip_prefix: 是否移除前缀

        Returns:
            创建的路由
        """
        route = Route(
            path=path,
            service=service,
            methods=methods or ["GET", "POST", "PUT", "DELETE"],
            rate_limit=rate_limit,
            auth_required=auth_required,
            priority=priority,
            strip_prefix=strip_prefix,
        )
        self._routes.append(route)
        # 按优先级排序
        self._routes.sort(key=lambda r: r.priority)
        _log.debug(f"Added route: {path} -> {service} (priority: {priority})")
        return route

    def match(self, path: str, method: str = "GET") -> Route | None:
        """匹配请求路径

        Args:
            path: 请求路径
            method: HTTP方法

        Returns:
            匹配的路由，如果没有则返回None
        """
        for route in self._routes:
            if route.matches(path, method):
                return route
        return None

    def remove_route(self, path: str, service: str | None = None) -> bool:
        """移除路由规则

        Args:
            path: 路径模式
            service: 目标服务 (可选)

        Returns:
            是否成功移除
        """
        original_count = len(self._routes)
        self._routes = [
            r for r in self._routes
            if not (r.path == path and (service is None or r.service == service))
        ]
        removed = len(self._routes) < original_count
        if removed:
            _log.info(f"Removed route: {path}")
        return removed

    def register_service(self, name: str, endpoints: list[str]) -> None:
        """注册服务

        Args:
            name: 服务名称
            endpoints: 服务端点列表
        """
        self._service_registry[name] = endpoints
        _log.info(f"Registered service: {name} with {len(endpoints)} endpoints")

    def get_service_endpoints(self, name: str) -> list[str]:
        """获取服务端点

        Args:
            name: 服务名称

        Returns:
            端点列表
        """
        return self._service_registry.get(name, [])

    def get_all_routes(self) -> list[Route]:
        """获取所有路由"""
        return list(self._routes)

    def clear_routes(self) -> None:
        """清空所有路由"""
        count = len(self._routes)
        self._routes.clear()
        _log.info(f"Cleared {count} routes")

    def load_from_config(self, config: list[dict]) -> None:
        """从配置加载路由

        Args:
            config: 路由配置列表
        """
        for route_config in config:
            self.add_route(
                path=route_config["path"],
                service=route_config["service"],
                methods=route_config.get("methods", ["GET", "POST", "PUT", "DELETE"]),
                rate_limit=route_config.get("rate_limit", "100/min"),
                auth_required=route_config.get("auth_required", True),
                priority=route_config.get("priority", 100),
            )
        _log.info(f"Loaded {len(config)} routes from config")
