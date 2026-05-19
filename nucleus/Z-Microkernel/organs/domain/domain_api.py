from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for domain_api.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Domain Api ≡ API
# 内涵 ≝ {Domain, Api}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, DomainApi)}
# 功能 ⊢ {Domain_Api, Init_Domain, Validate_Api}
# =============================================================================


"""
Domain API Gateway

Manages domain API specifications, versioning, and routing.
"""

import logging
import threading
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

import yaml

_log = logging.getLogger(__name__)


logger = logging.getLogger(__name__)


class APIMethod(Enum):
    """API 方法类型"""

    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"


@dataclass
class APIParameter:
    """API 参数定义"""

    name: str
    type: str
    required: bool = True
    description: str = ""
    default: Any = None

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "name": self.name,
            "type": self.type,
            "required": self.required,
            "description": self.description,
            "default": self.default,
        }


@dataclass
class APIEndpoint:
    """API 端点定义"""

    path: str
    method: APIMethod = APIMethod.GET
    handler: Callable | None = None
    parameters: list[APIParameter] = field(default_factory=list)
    description: str = ""
    tags: list[str] = field(default_factory=list)
    required_permissions: list[str] = field(default_factory=list)
    rate_limit: int | None = None  # 每秒请求数限制

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "path": self.path,
            "method": self.method.value,
            "description": self.description,
            "tags": self.tags,
            "parameters": [p.to_dict() for p in self.parameters],
            "required_permissions": self.required_permissions,
            "rate_limit": self.rate_limit,
        }


@dataclass
class APISpec:
    """API 规范定义"""

    domain: str
    version: str
    endpoints: list[APIEndpoint] = field(default_factory=list)
    description: str = ""
    contact: str = ""
    license: str = ""
    base_path: str = ""

    def add_endpoint(self, endpoint: APIEndpoint) -> APISpec:
        """添加端点"""
        self.endpoints.append(endpoint)
        return self

    def to_openapi(self) -> dict[str, Any]:
        """导出为 OpenAPI 格式"""
        paths = {}
        for endpoint in self.endpoints:
            if endpoint.path not in paths:
                paths[endpoint.path] = {}

            operation = {
                "summary": endpoint.description,
                "tags": endpoint.tags,
            }

            if endpoint.parameters:
                if endpoint.method == APIMethod.GET:
                    operation["parameters"] = [
                        {
                            "name": p.name,
                            "in": "query",
                            "required": p.required,
                            "schema": {"type": p.type},
                            "description": p.description,
                        }
                        for p in endpoint.parameters
                    ]
                else:
                    operation["requestBody"] = {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        p.name: {"type": p.type, "description": p.description}
                                        for p in endpoint.parameters
                                    },
                                }
                            }
                        },
                    }

            paths[endpoint.path][endpoint.method.value.lower()] = operation

        openapi_doc = {
            "openapi": "3.0.0",
            "info": {
                "title": f"{self.domain} API",
                "version": self.version,
                "description": self.description,
                "contact": {"name": self.contact} if self.contact else {},
                "license": {"name": self.license} if self.license else {},
            },
            "paths": paths,
        }

        if self.base_path:
            openapi_doc["servers"] = [{"url": self.base_path}]

        return openapi_doc

    def to_yaml(self) -> str:
        """导出为 YAML 格式"""
        return yaml.dump(self.to_openapi(), default_flow_style=False, sort_keys=False)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "domain": self.domain,
            "version": self.version,
            "description": self.description,
            "contact": self.contact,
            "endpoints": [e.to_dict() for e in self.endpoints],
        }


class IDomainAPI(ABC):
    """域 API 网关接口"""

    @abstractmethod
    def register_api(self, domain: str, spec: APISpec) -> None:
        """注册域 API 规范"""
        pass

    @abstractmethod
    def get_public_api(self, domain: str) -> APISpec | None:
        """获取域的公开 API"""
        pass

    @abstractmethod
    def version_api(self, domain: str, version: str) -> APISpec:
        """获取指定版本的 API"""
        pass

    @abstractmethod
    def list_domains(self) -> list[str]:
        """获取所有注册的域"""
        pass


class DomainAPI(IDomainAPI):
    """
    域 API 网关实现

    职责:
    1. 管理域的 API 规范注册
    2. 提供 API 版本控制
    3. 生成 OpenAPI 文档
    4. API 路由和分发

    Example:
        >>> api = DomainAPI()
        >>>
        >>> # 定义 API 规范
        >>> spec = APISpec(
        ...     domain="memory",
        ...     version="1.0.0",
        ...     description="Memory domain API",
        ...     endpoints=[
        ...         APIEndpoint(
        ...             path="/store",
        ...             method=APIMethod.POST,
        ...             handler=memory_store_handler,
        ...             parameters=[
        ...                 APIParameter("key", "string"),
        ...                 APIParameter("value", "any")
        ...             ]
        ...         )
        ...     ]
        ... )
        >>> api.register_api("memory", spec)
        >>>
        >>> # 获取 API
        >>> memory_api = api.get_public_api("memory")
        >>>
        >>> # 导出 OpenAPI
        >>> openapi = api.export_openapi("memory")
        >>>
        >>> # 路由请求
        >>> result = api.route_request("POST", "/store", {"key": "test", "value": "data"})
    """

    def __init__(self) -> None:
        self._api_specs: dict[str, dict[str, APISpec]] = {}
        self._routes: dict[str, Callable] = {}
        self._lock = threading.RLock()

    def register_api(self, domain: str, spec: APISpec) -> None:
        """
        注册域 API 规范

        Args:
            domain: 域名称
            spec: API 规范
        """
        with self._lock:
            if domain not in self._api_specs:
                self._api_specs[domain] = {}

            self._api_specs[domain][spec.version] = spec

            # 注册路由
            for endpoint in spec.endpoints:
                if endpoint.handler:
                    route_key = f"{endpoint.method.value}:{endpoint.path}"
                    self._routes[route_key] = endpoint.handler

            logger.info(f"Registered API for domain {domain} v{spec.version}")

    def get_public_api(self, domain: str) -> APISpec | None:
        """
        获取域的公开 API (最新版本)

        Args:
            domain: 域名称

        Returns:
            APISpec: API 规范，如果域不存在则返回 None
        """
        with self._lock:
            if domain not in self._api_specs:
                return None

            versions = self._api_specs[domain]
            if not versions:
                return None

            # 返回最新版本 (按语义化版本号排序)
            latest_version = self._get_latest_version(list(versions.keys()))
            return versions[latest_version]

    def version_api(self, domain: str, version: str) -> APISpec:
        """
        获取指定版本的 API

        Args:
            domain: 域名称
            version: 版本号

        Returns:
            APISpec: 指定版本的 API 规范

        Raises:
            ValueError: 如果域或版本不存在
        """
        with self._lock:
            if domain not in self._api_specs:
                raise ValueError(f"Domain {domain} not found")

            if version not in self._api_specs[domain]:
                raise ValueError(f"Version {version} not found for domain {domain}")

            return self._api_specs[domain][version]

    def list_domains(self) -> list[str]:
        """获取所有注册的域"""
        with self._lock:
            return list(self._api_specs.keys())

    def list_versions(self, domain: str) -> list[str]:
        """
        获取域的所有 API 版本

        Args:
            domain: 域名称

        Returns:
            List[str]: 版本号列表
        """
        with self._lock:
            if domain not in self._api_specs:
                return []
            return list(self._api_specs[domain].keys())

    def export_openapi(self, domain: str, version: str | None = None) -> dict:
        """
        导出域的 OpenAPI 文档

        Args:
            domain: 域名称
            version: 可选的版本号，默认最新版本

        Returns:
            Dict: OpenAPI 文档
        """
        if version:
            spec = self.version_api(domain, version)
        else:
            spec = self.get_public_api(domain)

        if spec is None:
            raise ValueError(f"Domain {domain} not found")

        return spec.to_openapi()

    def export_openapi_yaml(self, domain: str, version: str | None = None) -> str:
        """
        导出域的 OpenAPI YAML 文档

        Args:
            domain: 域名称
            version: 可选的版本号，默认最新版本

        Returns:
            str: OpenAPI YAML 文档
        """
        if version:
            spec = self.version_api(domain, version)
        else:
            spec = self.get_public_api(domain)

        if spec is None:
            raise ValueError(f"Domain {domain} not found")

        return spec.to_yaml()

    def route_request(self, method: str, path: str, payload: dict[str, Any]) -> Any:
        """
        路由请求到对应的处理器

        Args:
            method: HTTP 方法
            path: 请求路径
            payload: 请求载荷

        Returns:
            处理器返回的结果

        Raises:
            ValueError: 如果路由不存在
        """
        route_key = f"{method}:{path}"

        if route_key not in self._routes:
            raise ValueError(f"Route {route_key} not found")

        handler = self._routes[route_key]
        return handler(payload)

    def unregister_api(self, domain: str, version: str | None = None) -> bool:
        """
        注销域 API

        Args:
            domain: 域名称
            version: 可选的版本号，如果为 None 则注销所有版本

        Returns:
            bool: 是否成功注销
        """
        with self._lock:
            if domain not in self._api_specs:
                return False

            if version:
                if version in self._api_specs[domain]:
                    del self._api_specs[domain][version]
                    logger.info(f"Unregistered API for domain {domain} v{version}")
            else:
                # 注销所有版本，清理路由
                for v_spec in self._api_specs[domain].values():
                    for endpoint in v_spec.endpoints:
                        route_key = f"{endpoint.method.value}:{endpoint.path}"
                        self._routes.pop(route_key, None)

                del self._api_specs[domain]
                logger.info(f"Unregistered all APIs for domain {domain}")

            return True

    def get_endpoint(self, domain: str, path: str, method: str) -> APIEndpoint | None:
        """
        获取域的端点定义

        Args:
            domain: 域名称
            path: 端点路径
            method: HTTP 方法

        Returns:
            APIEndpoint: 端点定义，如果不存在则返回 None
        """
        spec = self.get_public_api(domain)
        if spec is None:
            return None

        method_enum = APIMethod(method.upper())
        for endpoint in spec.endpoints:
            if endpoint.path == path and endpoint.method == method_enum:
                return endpoint

        return None

    def _get_latest_version(self, versions: list[str]) -> str:
        """获取最新版本号"""
        if not versions:
            return ""

        def version_key(v):
            try:
                return tuple(int(x) for x in v.split("."))
            except ValueError:
                return (0, 0, 0)

        return max(versions, key=version_key)

    def get_stats(self) -> dict[str, Any]:
        """
        获取 API 网关统计信息

        Returns:
            Dict: 统计信息
        """
        with self._lock:
            total_endpoints = sum(
                len(spec.endpoints)
                for versions in self._api_specs.values()
                for spec in versions.values()
            )

            return {
                "total_domains": len(self._api_specs),
                "total_versions": sum(len(v) for v in self._api_specs.values()),
                "total_endpoints": total_endpoints,
                "total_routes": len(self._routes),
            }
