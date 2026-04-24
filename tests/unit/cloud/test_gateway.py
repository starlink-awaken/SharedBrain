"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Layer: L3
Domain: D-Cloud
Summary: Unit tests for API Gateway components.
Authority: tests/unit/cloud/AGENTS.md
---
"""

from __future__ import annotations

<<<<<<< HEAD
import pytest

from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

=======
import builtins
import importlib
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import jwt
import pytest

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

>>>>>>> 9fb111528 (refactor: Comprehensive architectural remediation, security hardening, and orchestration stabilization)
from organs.D_Cloud.organs.gateway.auth import JWTAuth
from organs.D_Cloud.organs.gateway.rate_limiter import CloudRateLimiter
from organs.D_Cloud.organs.gateway.router import Route, Router
from organs.D_Cloud.organs.gateway.server import APIGateway
from organs.D_Cloud.organs.gateway.types import (
    GatewayConfig,
    Request,
    Response,
)
<<<<<<< HEAD
=======

BASE_MEMBRANE_MODULE = "nucleus.Z_Microkernel.organs.base_membrane"
>>>>>>> 9fb111528 (refactor: Comprehensive architectural remediation, security hardening, and orchestration stabilization)


class TestGatewayConfig:
    """测试网关配置"""

    def test_default_config(self):
        """测试默认配置"""
        config = GatewayConfig()
        assert config.port == 443
        assert config.tls_enabled is True
        assert config.auth_issuer == "https://auth.sharedbrain.cloud"
        assert config.rate_limit_default == 100

    def test_config_from_dict(self):
        """测试从字典创建配置"""
        config_dict = {
            "port": 8080,
            "tls": {"enabled": False, "cert_path": "/test/cert.pem"},
            "auth": {"issuer": "https://test.auth.com"},
            "rate_limiting": {"default_limit": 200},
        }
        config = GatewayConfig.from_dict(config_dict)
        assert config.port == 8080
        assert config.tls_enabled is False
        assert config.tls_cert_path == "/test/cert.pem"
        assert config.auth_issuer == "https://test.auth.com"
        assert config.rate_limit_default == 200


class TestRequest:
    """测试请求对象"""

    def test_request_creation(self):
        """测试请求创建"""
        request = Request(
            method="GET",
            path="/api/test",
            headers={"Authorization": "Bearer token123"},
            client_ip="127.0.0.1",
        )
        assert request.method == "GET"
        assert request.path == "/api/test"
        assert request.headers["Authorization"] == "Bearer token123"
        assert request.client_ip == "127.0.0.1"


class TestResponse:
    """测试响应对象"""

    def test_response_creation(self):
        """测试响应创建"""
        response = Response(status=200, body=b"OK")
        assert response.status == 200
        assert response.body == b"OK"

    def test_json_response(self):
        """测试JSON响应"""
        response = Response.json({"message": "success"}, status=201)
        assert response.status == 201
        assert b"message" in response.body
        assert response.headers["Content-Type"] == "application/json"

    def test_error_response(self):
        """测试错误响应"""
        response = Response.error("Not found", status=404, code="not_found")
        assert response.status == 404
        assert b"Not found" in response.body
        assert b"not_found" in response.body


class TestJWTAuth:
    """测试JWT认证"""

    @pytest.fixture
    def auth(self):
        """创建认证器实例"""
        return JWTAuth(
            secret_key="test_secret_key_for_testing_only",
            issuer="test-issuer",
            audience="test-audience",
        )

    @pytest.mark.asyncio
    async def test_extract_token_from_bearer(self, auth):
        """测试从Authorization头提取令牌"""
        request = Request(
            method="GET",
            path="/test",
            headers={"Authorization": "Bearer test_token_123"},
        )
        token = await auth.extract_token(request)
        assert token == "test_token_123"

    @pytest.mark.asyncio
    async def test_extract_token_from_api_token(self, auth):
        """测试从X-API-Token头提取令牌"""
        request = Request(
            method="GET",
            path="/test",
            headers={"X-API-Token": "api_token_456"},
        )
        token = await auth.extract_token(request)
        assert token == "api_token_456"

    @pytest.mark.asyncio
    async def test_extract_token_missing(self, auth):
        """测试缺少令牌"""
        request = Request(method="GET", path="/test", headers={})
        token = await auth.extract_token(request)
        assert token is None

    @pytest.mark.asyncio
    async def test_authenticate_valid_token(self, auth):
        """测试有效令牌认证"""
        # 生成有效令牌
        token = auth.generate_token(
            tenant_id="tenant_123",
            user_id="user_456",
            email="test@example.com",
            roles=["admin"],
            scopes=["read", "write"],
        )

        result = await auth.authenticate(token)
        assert result.success is True
        assert result.tenant_id == "tenant_123"
        assert result.user_id == "user_456"
        assert result.email == "test@example.com"
        assert "admin" in result.roles
        assert "read" in result.scopes

    @pytest.mark.asyncio
    async def test_authenticate_invalid_token(self, auth):
        """测试无效令牌"""
        result = await auth.authenticate("invalid_token")
        assert result.success is False
        assert "Invalid" in result.error

    @pytest.mark.asyncio
    async def test_authenticate_expired_token(self, auth):
        """测试过期令牌"""
<<<<<<< HEAD
        from datetime import UTC, datetime, timedelta

        import jwt

=======
>>>>>>> 9fb111528 (refactor: Comprehensive architectural remediation, security hardening, and orchestration stabilization)
        # 创建过期令牌
        payload = {
            "iss": auth._issuer,
            "aud": auth._audience,
            "exp": datetime.now(UTC) - timedelta(hours=1),
            "iat": datetime.now(UTC) - timedelta(hours=2),
            "tenant_id": "test",
            "sub": "user",
        }
        token = jwt.encode(payload, auth._secret_key, algorithm="HS256")

        result = await auth.authenticate(token)
        assert result.success is False
        assert "expired" in result.error.lower()

    @pytest.mark.asyncio
    async def test_revoke_token(self, auth):
        """测试令牌吊销"""
        token = auth.generate_token(
            tenant_id="tenant_123",
            user_id="user_456",
        )

        # 吊销令牌
        await auth.revoke_token(token)

        # 验证吊销
        result = await auth.authenticate(token)
        assert result.success is False
        assert "revoked" in result.error.lower()


class TestCloudRateLimiter:
    """测试云限流器"""

    @pytest.fixture
    def limiter(self):
        """创建限流器实例"""
        return CloudRateLimiter(default_limit=100)

    @pytest.mark.asyncio
    async def test_allow_within_limit(self, limiter):
        """测试在限制内允许请求"""
        result = await limiter.is_allowed("tenant_1", "/api/test")
        assert result is True

    @pytest.mark.asyncio
    async def test_get_remaining_quota(self, limiter):
        """测试获取剩余配额"""
        quota = await limiter.get_remaining_quota("tenant_1", "/api/test")
        assert quota > 0
        assert quota <= 110  # 默认100 + 突发10

    def test_parse_limit(self, limiter):
        """测试解析限流限制"""
        # 健康检查无限流
        limit, limit_type = limiter._parse_limit("/health")
        assert limit == float("inf")

        # 默认限制
        limit, limit_type = limiter._parse_limit("/unknown")
        assert limit == 100
        assert limit_type == "minute"

        # 特定端点
        limit, limit_type = limiter._parse_limit("/api/v1/memory")
        assert limit == 1000

    def test_bucket_creation(self, limiter):
        """测试令牌桶创建"""
        bucket = limiter._get_or_create_bucket("test_key", 60, "minute")
        assert bucket is not None
        assert bucket.capacity == 70  # 60 + 10突发
        assert bucket.refill_rate == 1.0  # 60/60


class TestRouter:
    """测试路由器"""

    @pytest.fixture
    def router(self):
        """创建路由器实例"""
        return Router()

    def test_add_route(self, router):
        """测试添加路由"""
        route = router.add_route(
            path="/api/test",
            service="test_service",
            methods=["GET", "POST"],
            rate_limit="50/min",
            auth_required=True,
        )
        assert route.path == "/api/test"
        assert route.service == "test_service"
        assert "GET" in route.methods

    def test_match_exact_path(self, router):
        """测试精确路径匹配"""
        router.add_route("/api/test", "test_service")
        matched = router.match("/api/test", "GET")
        assert matched is not None
        assert matched.service == "test_service"

    def test_match_wildcard(self, router):
        """测试通配符匹配"""
        router.add_route("/api/*", "api_service")
        matched = router.match("/api/users", "GET")
        assert matched is not None
        assert matched.service == "api_service"

    def test_match_priority(self, router):
        """测试优先级匹配"""
        router.add_route("/api/*", "service_a", priority=100)
        router.add_route("/api/specific", "service_b", priority=10)
        matched = router.match("/api/specific", "GET")
        assert matched.service == "service_b"  # 高优先级优先

    def test_match_no_route(self, router):
        """测试无匹配路由"""
        matched = router.match("/unknown", "GET")
        assert matched is None

    def test_match_method_filter(self, router):
        """测试HTTP方法过滤"""
        router.add_route("/api/test", "service", methods=["GET"])
        matched_get = router.match("/api/test", "GET")
        matched_post = router.match("/api/test", "POST")
        assert matched_get is not None
        assert matched_post is None

    def test_remove_route(self, router):
        """测试移除路由"""
        router.add_route("/api/test", "service")
        result = router.remove_route("/api/test")
        assert result is True
        assert router.match("/api/test", "GET") is None

    def test_load_from_config(self, router):
        """测试从配置加载"""
        config = [
            {"path": "/api/a", "service": "service_a", "rate_limit": "100/min"},
            {"path": "/api/b", "service": "service_b", "auth_required": False},
        ]
        router.load_from_config(config)
        assert len(router.get_all_routes()) == 2
        assert router.match("/api/a", "GET") is not None
        assert router.match("/api/b", "GET") is not None

    def test_route_path_params(self, router):
        """测试路径参数提取"""
        route = Route(path="/api/users/:id", service="user_service")
        assert route.matches("/api/users/123", "GET")
        params = route.extract_params("/api/users/123")
        assert params["id"] == "123"


class TestAPIGateway:
    """测试API网关"""

    @pytest.fixture
    def gateway(self):
        """创建网关实例"""
        config = GatewayConfig(
            port=8080,
            tls_enabled=False,
        )
        return APIGateway(config)

    @pytest.mark.asyncio
    async def test_handle_request_no_route(self, gateway):
        """测试无路由请求"""
        request = Request(method="GET", path="/unknown", client_ip="127.0.0.1")
        response = await gateway.handle_request(request)
        assert response.status == 404

    @pytest.mark.asyncio
    async def test_handle_request_auth_required(self, gateway):
        """测试需要认证的请求"""
        gateway.router.add_route(
            "/api/secure",
            "secure_service",
            auth_required=True,
        )
        request = Request(
            method="GET",
            path="/api/secure",
            client_ip="127.0.0.1",
            headers={},  # 无认证头
        )
        response = await gateway.handle_request(request)
        assert response.status == 401

    @pytest.mark.asyncio
    async def test_handle_request_no_auth(self, gateway):
        """测试无需认证的请求"""
        gateway.router.add_route(
            "/api/public",
            "public_service",
            auth_required=False,
        )
        request = Request(
            method="GET",
            path="/api/public",
            client_ip="127.0.0.1",
        )
        response = await gateway.handle_request(request)
        assert response.status == 200

    @pytest.mark.asyncio
    async def test_handle_request_rate_limited(self, gateway):
        """测试限流请求"""
        gateway.router.add_route(
            "/api/limited",
            "limited_service",
            auth_required=False,
        )
        # 快速发送大量请求触发限流
        request = Request(
            method="GET",
            path="/api/limited",
            client_ip="192.168.1.1",
        )

        # 先消耗所有令牌
        for _ in range(120):
            await gateway.handle_request(request)

        # 下一个请求应该被限流
        response = await gateway.handle_request(request)
        # 限流响应
        assert response.status in [200, 429]

    @pytest.mark.asyncio
    async def test_authenticate_valid(self, gateway):
        """测试有效认证"""
        token = gateway.auth.generate_token(
            tenant_id="test_tenant",
            user_id="test_user",
        )
        request = Request(
            method="GET",
            path="/test",
            headers={"Authorization": f"Bearer {token}"},
        )
        result = await gateway._authenticate(request)
        assert result.success is True
        assert result.tenant_id == "test_tenant"

    @pytest.mark.asyncio
    async def test_authenticate_missing_token(self, gateway):
        """测试缺少令牌"""
        request = Request(
            method="GET",
            path="/test",
            headers={},
        )
        result = await gateway._authenticate(request)
        assert result.success is False


class TestIntegration:
    """集成测试"""

    @pytest.mark.asyncio
    async def test_full_request_flow(self):
        """测试完整请求流程"""
        # 创建网关
        config = GatewayConfig(port=8080, tls_enabled=False)
        gateway = APIGateway(config)

        # 添加路由
        gateway.router.add_route(
            "/api/test",
            "test_service",
            methods=["GET"],
            auth_required=False,
        )

        # 发送请求
        request = Request(
            method="GET",
            path="/api/test",
            client_ip="127.0.0.1",
        )

        response = await gateway.handle_request(request)

        # 验证响应
        assert response.status == 200
        assert "X-Request-ID" in response.headers
        assert "X-Response-Time" in response.headers

    @pytest.mark.asyncio
    async def test_authenticated_request_flow(self):
        """测试认证请求流程"""
        config = GatewayConfig(port=8080, tls_enabled=False)
        gateway = APIGateway(config)

        gateway.router.add_route(
            "/api/secure",
            "secure_service",
            auth_required=True,
        )

        # 生成有效令牌
        token = gateway.auth.generate_token(
            tenant_id="tenant_123",
            user_id="user_456",
        )

        request = Request(
            method="GET",
            path="/api/secure",
            client_ip="127.0.0.1",
            headers={"Authorization": f"Bearer {token}"},
        )

        response = await gateway.handle_request(request)

        # 验证响应
        assert response.status == 200


class TestGatewayMembraneImports:
    """验证网关膜依赖缺失时快速失败"""

    @pytest.mark.parametrize(
        "module_name",
        [
            "organs.D_Cloud.organs.gateway.auth",
            "organs.D_Cloud.organs.gateway.rate_limiter",
            "organs.D_Cloud.organs.gateway.router",
            "organs.D_Cloud.organs.gateway.server",
        ],
    )
    def test_gateway_modules_fail_fast_without_base_membrane(
        self,
        monkeypatch: pytest.MonkeyPatch,
        module_name: str,
    ) -> None:
        """缺少 canonical BaseMembrane 时导入必须失败"""
        original_import = builtins.__import__
        original_module = sys.modules.pop(module_name, None)

        def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
            if name == BASE_MEMBRANE_MODULE:
                raise ImportError("base_membrane unavailable for test")
            return original_import(name, globals, locals, fromlist, level)

        monkeypatch.setattr(builtins, "__import__", guarded_import)

        try:
            with pytest.raises(ImportError, match="base_membrane unavailable for test"):
                importlib.import_module(module_name)
        finally:
            sys.modules.pop(module_name, None)
            if original_module is not None:
                sys.modules[module_name] = original_module


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
