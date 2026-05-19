from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Domain: D-Cloud
Summary: Common types for API Gateway.
Authority: organs/D-Cloud/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Types ≡ Module
# 内涵 ≝ {Types}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Types)}
# 功能 ⊢ {Init_Types, Execute_Types, Validate_Types}
# =============================================================================



from dataclasses import dataclass, field
from typing import Any

from aiohttp import web


@dataclass
class Request:
    """API请求封装

    Attributes:
        method: HTTP方法
        path: 请求路径
        headers: 请求头
        query_params: 查询参数
        body: 请求体
        client_ip: 客户端IP
    """

    method: str
    path: str
    headers: dict[str, str] = field(default_factory=dict)
    query_params: dict[str, str] = field(default_factory=dict)
    body: bytes = b""
    client_ip: str = ""

    @classmethod
    def from_aiohttp(cls, request: web.Request) -> Request:
        """从aiohttp请求创建"""
        return cls(
            method=request.method,
            path=request.path,
            headers=dict(request.headers),
            query_params=dict(request.query),
            body=b"",  # 需要时异步读取
            client_ip=request.remote or "",
        )


@dataclass
class Response:
    """API响应封装

    Attributes:
        status: HTTP状态码
        body: 响应体
        headers: 响应头
    """

    status: int = 200
    body: bytes = b""
    headers: dict[str, str] = field(default_factory=dict)

    def to_aiohttp(self) -> web.Response:
        """转换为aiohttp响应"""
        return web.Response(
            status=self.status,
            body=self.body,
            headers=self.headers,
        )

    @classmethod
    def json(cls, data: dict, status: int = 200) -> Response:
        """创建JSON响应"""
        import json

        return cls(
            status=status,
            body=json.dumps(data).encode(),
            headers={"Content-Type": "application/json"},
        )

    @classmethod
    def error(cls, message: str, status: int = 400, code: str = "") -> Response:
        """创建错误响应"""
        error_data = {"error": message, "status": status}
        if code:
            error_data["code"] = code
        return cls.json(error_data, status)


@dataclass
class AuthResult:
    """认证结果

    Attributes:
        success: 是否认证成功
        tenant_id: 租户ID
        user_id: 用户ID
        email: 用户邮箱
        roles: 用户角色
        scopes: 授权范围
        claims: 完整JWT声明
        error: 错误信息
    """

    success: bool
    tenant_id: str | None = None
    user_id: str | None = None
    email: str | None = None
    roles: list[str] = field(default_factory=list)
    scopes: list[str] = field(default_factory=list)
    claims: dict[str, Any] = field(default_factory=dict)
    error: str | None = None


@dataclass
class GatewayConfig:
    """API网关配置

    Attributes:
        port: 监听端口
        tls_enabled: 是否启用TLS
        tls_cert_path: TLS证书路径
        tls_key_path: TLS私钥路径
        auth_issuer: JWT签发者
        auth_audience: JWT受众
        rate_limit_default: 默认限流 (请求/分钟)
        cors_origins: 允许的CORS源
    """

    port: int = 443
    tls_enabled: bool = True
    tls_cert_path: str = "/etc/ssl/certs/bos.crt"
    tls_key_path: str = "/etc/ssl/private/bos.key"
    auth_issuer: str = "https://auth.sharedbrain.cloud"
    auth_audience: str = "bos-cloud"
    rate_limit_default: int = 100
    cors_origins: list[str] = field(default_factory=lambda: ["*"])

    @classmethod
    def from_dict(cls, config: dict) -> GatewayConfig:
        """从字典创建配置"""
        return cls(
            port=config.get("port", 443),
            tls_enabled=config.get("tls", {}).get("enabled", True),
            tls_cert_path=config.get("tls", {}).get("cert_path", "/etc/ssl/certs/bos.crt"),
            tls_key_path=config.get("tls", {}).get("key_path", "/etc/ssl/private/bos.key"),
            auth_issuer=config.get("auth", {}).get("issuer", "https://auth.sharedbrain.cloud"),
            auth_audience=config.get("auth", {}).get("audience", "bos-cloud"),
            rate_limit_default=config.get("rate_limiting", {}).get("default_limit", 100),
            cors_origins=config.get("cors_origins", ["*"]),
        )
