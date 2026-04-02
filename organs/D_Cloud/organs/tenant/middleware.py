"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: "@CloudArchitect"
Layer: L3
Domain: D-Cloud
Summary: "TenantMiddleware — Extracts and validates tenant context from requests."
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# TenantMiddleware ≡ Organ
# 内涵 ≝ {Tenant_Context_Extraction, Tenant_Validation, Request_Isolation}
# 外延 ≝ {e | e ∈ D-Cloud ∧ isolates(e, Tenant)}
# 功能 ⊢ {Extract_Tenant, Validate_Tenant, Attach_Context, Enforce_Isolation}
# =============================================================================

import logging
from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional, Protocol

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs) -> None:
            pass

from organs.D_Cloud.organs.tenant.manager import TenantManager
from organs.D_Cloud.organs.tenant.models import Tenant
from organs.D_Cloud.organs.tenant.quota_enforcer import QuotaEnforcer, RateLimitExceededError

_log = logging.getLogger(__name__)

__all__ = [
    "TenantMiddleware",
    "TenantContext",
    "TenantNotFoundError",
    "TenantInactiveError",
    "RequestProtocol",
]


class TenantNotFoundError(ValueError):
    """租户未找到错误"""
    
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        super().__init__(f"Tenant not found: {tenant_id}")


class TenantInactiveError(PermissionError):
    """租户未激活错误"""
    
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        super().__init__(f"Tenant is inactive: {tenant_id}")


class RequestProtocol(Protocol):
    """请求协议（用于类型提示）
    
    支持常见的Web框架请求对象（FastAPI, Flask, Django等）
    """
    
    @property
    def headers(self) -> Dict[str, str]:
        """请求头"""
        ...
    
    @property
    def query_params(self) -> Dict[str, str]:
        """查询参数"""
        ...
    
    @property
    def path_params(self) -> Dict[str, str]:
        """路径参数"""
        ...


@dataclass(frozen=True)
class TenantContext:
    """租户上下文
    
    附加到请求中的租户信息，用于后续处理。
    
    Attributes:
        tenant_id: 租户ID
        tenant: 租户实例
        request_id: 请求唯一标识
        metadata: 附加元数据
    """
    tenant_id: str
    tenant: Tenant
    request_id: str
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "tenant_id": self.tenant_id,
            "tenant_name": self.tenant.name,
            "tenant_tier": self.tenant.tier.value,
            "request_id": self.request_id,
            "metadata": self.metadata,
        }


class TenantMiddleware(BaseMembrane):
    """租户上下文中间件
    
    负责从HTTP请求中提取租户标识，验证租户有效性，
    并将租户上下文附加到请求中。
    
    支持多种租户标识提取方式：
    1. HTTP Header: X-Tenant-ID
    2. Query Parameter: ?tenant_id=xxx
    3. Path Parameter: /api/v1/tenants/{tenant_id}/...
    4. API Key: X-API-Key (映射到租户)
    
    Attributes:
        tenant_manager: 租户管理器
        quota_enforcer: 配额强制执行器
        header_name: 租户ID的请求头名称
        query_param_name: 租户ID的查询参数名称
        require_tenant: 是否要求必须提供租户标识
    """
    
    DEFAULT_HEADER_NAME = "X-Tenant-ID"
    DEFAULT_QUERY_PARAM = "tenant_id"
    DEFAULT_API_KEY_HEADER = "X-API-Key"
    
    def __init__(
        self,
        tenant_manager: Optional[TenantManager] = None,
        quota_enforcer: Optional[QuotaEnforcer] = None,
        header_name: str = DEFAULT_HEADER_NAME,
        query_param_name: str = DEFAULT_QUERY_PARAM,
        api_key_header: str = DEFAULT_API_KEY_HEADER,
        require_tenant: bool = True,
    ):
        """初始化租户中间件
        
        Args:
            tenant_manager: 租户管理器实例
            quota_enforcer: 配额强制执行器实例
            header_name: 租户ID的请求头名称
            query_param_name: 租户ID的查询参数名称
            api_key_header: API Key的请求头名称
            require_tenant: 是否要求必须提供租户标识
        """
        super().__init__(metadata_path="organs/D_Cloud/organs/tenant/middleware.py")
        self._tenant_manager = tenant_manager
        self._quota_enforcer = quota_enforcer
        self._header_name = header_name
        self._query_param_name = query_param_name
        self._api_key_header = api_key_header
        self._require_tenant = require_tenant
        self._initialized = False
        
        # API Key到租户ID的映射（实际应用中应该从数据库或缓存加载）
        self._api_key_map: Dict[str, str] = {}
    
    async def initialize(self) -> None:
        """初始化中间件"""
        if self._initialized:
            return
        
        if self._tenant_manager is None:
            self._tenant_manager = TenantManager()
            await self._tenant_manager.initialize()
        
        if self._quota_enforcer is None:
            self._quota_enforcer = QuotaEnforcer(self._tenant_manager)
            await self._quota_enforcer.initialize()
        
        self._initialized = True
        _log.info("✅ [TenantMiddleware] Initialized")
    
    async def extract_tenant_id(self, request: Any) -> Optional[str]:
        """从请求中提取租户ID
        
        尝试按以下顺序提取：
        1. Header: X-Tenant-ID
        2. Query Parameter: ?tenant_id=xxx
        3. Path Parameter: path_params.tenant_id
        4. API Key: X-API-Key (映射到租户ID)
        
        Args:
            request: 请求对象
            
        Returns:
            租户ID，如果未找到则返回None
        """
        # 尝试从header获取
        tenant_id = self._get_header(request, self._header_name)
        if tenant_id:
            return tenant_id
        
        # 尝试从query param获取
        tenant_id = self._get_query_param(request, self._query_param_name)
        if tenant_id:
            return tenant_id
        
        # 尝试从path param获取
        tenant_id = self._get_path_param(request, "tenant_id")
        if tenant_id:
            return tenant_id
        
        # 尝试从API Key映射
        api_key = self._get_header(request, self._api_key_header)
        if api_key and api_key in self._api_key_map:
            return self._api_key_map[api_key]
        
        return None
    
    def _get_header(self, request: Any, name: str) -> Optional[str]:
        """获取请求头值"""
        # 支持多种请求对象格式
        headers = getattr(request, "headers", None)
        if headers is None:
            return None
        
        # 字典格式
        if isinstance(headers, dict):
            # 尝试原始大小写
            if name in headers:
                return headers[name]
            # 尝试小写
            if name.lower() in headers:
                return headers[name.lower()]
            return None
        
        # 类字典格式（如FastAPI的Headers）
        return headers.get(name) or headers.get(name.lower())
    
    def _get_query_param(self, request: Any, name: str) -> Optional[str]:
        """获取查询参数值"""
        # 尝试query_params
        params = getattr(request, "query_params", None)
        if params:
            if isinstance(params, dict):
                return params.get(name)
            return params.get(name)
        
        # 尝试query_parameters
        params = getattr(request, "query_parameters", None)
        if params:
            if isinstance(params, dict):
                return params.get(name)
            return params.get(name)
        
        # 尝试args (Flask)
        params = getattr(request, "args", None)
        if params:
            return params.get(name)
        
        return None
    
    def _get_path_param(self, request: Any, name: str) -> Optional[str]:
        """获取路径参数值"""
        params = getattr(request, "path_params", None)
        if params:
            if isinstance(params, dict):
                return params.get(name)
            return params.get(name)
        
        # 尝试view_args (Flask)
        params = getattr(request, "view_args", None)
        if params:
            return params.get(name)
        
        return None
    
    async def validate_tenant(self, tenant_id: str) -> Tenant:
        """验证租户有效性
        
        Args:
            tenant_id: 租户ID
            
        Returns:
            租户实例
            
        Raises:
            TenantNotFoundError: 如果租户不存在
            TenantInactiveError: 如果租户未激活
        """
        await self.initialize()
        
        if self._tenant_manager is None:
            raise RuntimeError("Tenant manager not initialized")
        
        tenant = await self._tenant_manager.get_tenant(tenant_id)
        
        if tenant is None:
            raise TenantNotFoundError(tenant_id)
        
        if not tenant.is_active:
            raise TenantInactiveError(tenant_id)
        
        return tenant
    
    async def process_request(
        self,
        request: Any,
        request_id: Optional[str] = None,
    ) -> TenantContext:
        """处理请求，提取并验证租户上下文
        
        Args:
            request: 请求对象
            request_id: 请求唯一标识
            
        Returns:
            租户上下文
            
        Raises:
            TenantNotFoundError: 如果租户不存在
            TenantInactiveError: 如果租户未激活
            ValueError: 如果要求提供租户但未找到
            RateLimitExceededError: 如果超出速率限制
        """
        await self.initialize()
        
        tenant_id = await self.extract_tenant_id(request)
        
        if tenant_id is None:
            if self._require_tenant:
                raise ValueError("Tenant ID is required but not found in request")
            # 返回一个默认上下文（匿名租户）
            return TenantContext(
                tenant_id="anonymous",
                tenant=Tenant.create(name="anonymous"),
                request_id=request_id or self._generate_request_id(),
                metadata={},
            )
        
        # 验证租户
        tenant = await self.validate_tenant(tenant_id)
        
        # 检查速率限制
        if self._quota_enforcer:
            await self._quota_enforcer.check_rate_limit(tenant_id)
        
        # 构建上下文
        context = TenantContext(
            tenant_id=tenant_id,
            tenant=tenant,
            request_id=request_id or self._generate_request_id(),
            metadata={
                "extracted_from": self._get_extraction_source(request, tenant_id),
            },
        )
        
        _log.debug(
            "[TenantMiddleware] Attached context for tenant: %s, request: %s",
            tenant_id, context.request_id
        )
        
        return context
    
    def _generate_request_id(self) -> str:
        """生成请求唯一标识"""
        import uuid
        return str(uuid.uuid4())
    
    def _get_extraction_source(self, request: Any, tenant_id: str) -> str:
        """确定租户ID是从哪里提取的"""
        if self._get_header(request, self._header_name) == tenant_id:
            return f"header:{self._header_name}"
        if self._get_query_param(request, self._query_param_name) == tenant_id:
            return f"query:{self._query_param_name}"
        if self._get_path_param(request, "tenant_id") == tenant_id:
            return "path:tenant_id"
        return "unknown"
    
    # FastAPI 集成
    
    async def fastapi_middleware(self, request: Any, call_next: Callable) -> Any:
        """FastAPI中间件处理器
        
        Args:
            request: FastAPI请求对象
            call_next: 下一个处理器
            
        Returns:
            响应对象
        """
        from fastapi import Request
        
        if isinstance(request, Request):
            try:
                context = await self.process_request(request)
                # 将上下文附加到请求状态
                request.state.tenant_context = context
            except (TenantNotFoundError, TenantInactiveError, RateLimitExceededError) as e:
                from fastapi.responses import JSONResponse
                return JSONResponse(
                    status_code=403 if isinstance(e, TenantInactiveError) else 
                               429 if isinstance(e, RateLimitExceededError) else 404,
                    content={"error": str(e)},
                )
        
        return await call_next(request)
    
    # Flask 集成
    
    def flask_middleware(self) -> Optional[TenantContext]:
        """Flask中间件处理器
        
        在Flask请求上下文中调用。
        
        Returns:
            租户上下文，如果不需要租户则返回None
        """
        import asyncio
        try:
            from flask import request as flask_request
            
            if not flask_request:
                return None
            
            # 使用asyncio运行异步方法
            loop = asyncio.get_event_loop()
            context = loop.run_until_complete(self.process_request(flask_request))
            
            # 附加到Flask g对象
            from flask import g
            g.tenant_context = context
            
            return context
        except ImportError:
            _log.warning("[TenantMiddleware] Flask not installed")
            return None
        except Exception as e:
            _log.error("[TenantMiddleware] Flask middleware error: %s", e)
            raise
    
    # 辅助方法
    
    def register_api_key(self, api_key: str, tenant_id: str) -> None:
        """注册API Key到租户ID的映射
        
        Args:
            api_key: API密钥
            tenant_id: 租户ID
        """
        self._api_key_map[api_key] = tenant_id
        _log.debug("[TenantMiddleware] Registered API key for tenant: %s", tenant_id)
    
    def unregister_api_key(self, api_key: str) -> None:
        """注销API Key映射
        
        Args:
            api_key: API密钥
        """
        if api_key in self._api_key_map:
            del self._api_key_map[api_key]
            _log.debug("[TenantMiddleware] Unregistered API key")
