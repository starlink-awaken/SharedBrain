from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Domain Api ≡ Test
# 内涵 ≝ {Test, Domain, Api}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDomainApi)}
# 功能 ⊢ {Test_Domain, Domain_Api, Api_Init}
# =============================================================================

"""
Tests for Domain API Gateway
"""

import pytest
import yaml

from nucleus.Z_Microkernel.organs.domain.domain_api import (
    APIEndpoint,
    APIMethod,
    APIParameter,
    APISpec,
    DomainAPI,
)


class TestAPIParameter:
    """APIParameter 测试"""

    def test_parameter_creation(self):
        """测试参数创建"""
        param = APIParameter(
            name="user_id",
            type="string",
            required=True,
            description="User ID",
            default="default_user",
        )

        assert param.name == "user_id"
        assert param.type == "string"
        assert param.required is True
        assert param.description == "User ID"
        assert param.default == "default_user"

    def test_parameter_to_dict(self):
        """测试参数转换为字典"""
        param = APIParameter(name="key", type="string")
        result = param.to_dict()

        assert result["name"] == "key"
        assert result["type"] == "string"
        assert result["required"] is True

    def test_parameter_default_values(self):
        """测试参数默认值"""
        param = APIParameter(name="test", type="any")

        assert param.required is True
        assert param.description == ""
        assert param.default is None


class TestAPIEndpoint:
    """APIEndpoint 测试"""

    def test_endpoint_creation(self):
        """测试端点创建"""

        def handler(x):
            return x

        endpoint = APIEndpoint(
            path="/users",
            method=APIMethod.POST,
            handler=handler,
            description="Create user",
            tags=["users", "crud"],
        )

        assert endpoint.path == "/users"
        assert endpoint.method == APIMethod.POST
        assert endpoint.handler == handler
        assert endpoint.description == "Create user"
        assert endpoint.tags == ["users", "crud"]

    def test_endpoint_default_values(self):
        """测试端点默认值"""
        endpoint = APIEndpoint(path="/test")

        assert endpoint.method == APIMethod.GET
        assert endpoint.handler is None
        assert endpoint.description == ""
        assert endpoint.tags == []

    def test_endpoint_to_dict(self):
        """测试端点转换为字典"""
        endpoint = APIEndpoint(
            path="/users",
            method=APIMethod.GET,
            description="Get users",
            parameters=[
                APIParameter("limit", "integer", required=False),
            ],
        )

        result = endpoint.to_dict()

        assert result["path"] == "/users"
        assert result["method"] == "GET"
        assert result["description"] == "Get users"
        assert len(result["parameters"]) == 1


class TestAPISpec:
    """APISpec 测试"""

    def test_spec_creation(self):
        """测试 API 规范创建"""
        spec = APISpec(
            domain="memory",
            version="1.0.0",
            description="Memory API",
            contact="team@example.com",
            license="MIT",
        )

        assert spec.domain == "memory"
        assert spec.version == "1.0.0"
        assert spec.description == "Memory API"
        assert spec.contact == "team@example.com"

    def test_add_endpoint(self):
        """测试添加端点"""
        spec = APISpec(domain="test", version="1.0.0")

        endpoint = APIEndpoint(path="/get", method=APIMethod.GET)
        spec.add_endpoint(endpoint)

        assert len(spec.endpoints) == 1
        assert spec.endpoints[0].path == "/get"

    def test_to_openapi(self):
        """测试导出为 OpenAPI"""
        spec = APISpec(
            domain="memory",
            version="1.0.0",
            description="Memory API",
            endpoints=[
                APIEndpoint(
                    path="/store",
                    method=APIMethod.POST,
                    description="Store data",
                    parameters=[
                        APIParameter("key", "string"),
                        APIParameter("value", "any"),
                    ],
                    tags=["storage"],
                )
            ],
        )

        openapi = spec.to_openapi()

        assert openapi["openapi"] == "3.0.0"
        assert openapi["info"]["title"] == "memory API"
        assert openapi["info"]["version"] == "1.0.0"
        assert "/store" in openapi["paths"]
        assert "post" in openapi["paths"]["/store"]

    def test_to_yaml(self):
        """测试导出为 YAML"""
        spec = APISpec(
            domain="memory",
            version="1.0.0",
            endpoints=[
                APIEndpoint(path="/test", method=APIMethod.GET),
            ],
        )

        yaml_str = spec.to_yaml()
        assert isinstance(yaml_str, str)

        # 验证可以解析
        data = yaml.safe_load(yaml_str)
        assert data["openapi"] == "3.0.0"

    def test_to_dict(self):
        """测试转换为字典"""
        spec = APISpec(
            domain="memory",
            version="1.0.0",
            description="Test API",
        )

        result = spec.to_dict()

        assert result["domain"] == "memory"
        assert result["version"] == "1.0.0"
        assert result["description"] == "Test API"
        assert result["endpoints"] == []


class TestDomainAPI:
    """DomainAPI 核心功能测试"""

    def test_api_creation(self):
        """测试 API 网关创建"""
        api = DomainAPI()

        assert api.list_domains() == []
        assert api.get_stats()["total_domains"] == 0

    def test_register_api(self):
        """测试注册 API"""
        api = DomainAPI()

        spec = APISpec(
            domain="memory",
            version="1.0.0",
            description="Memory API",
            endpoints=[
                APIEndpoint(
                    path="/store",
                    method=APIMethod.POST,
                    handler=lambda x: {"status": "stored"},
                )
            ],
        )

        api.register_api("memory", spec)

        assert "memory" in api.list_domains()
        assert api.get_public_api("memory") is not None
        assert api.get_stats()["total_domains"] == 1

    def test_get_public_api(self):
        """测试获取公开 API"""
        api = DomainAPI()

        # 注册多个版本
        spec_v1 = APISpec(domain="memory", version="1.0.0")
        spec_v2 = APISpec(domain="memory", version="2.0.0")
        spec_v1_5 = APISpec(domain="memory", version="1.5.0")

        api.register_api("memory", spec_v1)
        api.register_api("memory", spec_v1_5)
        api.register_api("memory", spec_v2)

        # 应该返回最新版本
        latest = api.get_public_api("memory")
        assert latest.version == "2.0.0"

    def test_get_nonexistent_domain(self):
        """测试获取不存在的域"""
        api = DomainAPI()

        result = api.get_public_api("nonexistent")
        assert result is None

    def test_version_api(self):
        """测试获取指定版本的 API"""
        api = DomainAPI()

        spec = APISpec(domain="memory", version="1.0.0")
        api.register_api("memory", spec)

        retrieved = api.version_api("memory", "1.0.0")
        assert retrieved.version == "1.0.0"

        # 测试不存在的版本
        with pytest.raises(ValueError, match="Version 2.0.0 not found"):
            api.version_api("memory", "2.0.0")

        # 测试不存在的域
        with pytest.raises(ValueError, match="Domain nonexistent not found"):
            api.version_api("nonexistent", "1.0.0")

    def test_list_versions(self):
        """测试列出所有版本"""
        api = DomainAPI()

        api.register_api("memory", APISpec(domain="memory", version="1.0.0"))
        api.register_api("memory", APISpec(domain="memory", version="2.0.0"))
        api.register_api("memory", APISpec(domain="memory", version="1.5.0"))

        versions = api.list_versions("memory")
        assert len(versions) == 3
        assert "1.0.0" in versions
        assert "1.5.0" in versions
        assert "2.0.0" in versions

    def test_export_openapi(self):
        """测试导出 OpenAPI"""
        api = DomainAPI()

        spec = APISpec(
            domain="memory",
            version="1.0.0",
            endpoints=[
                APIEndpoint(path="/store", method=APIMethod.POST),
            ],
        )
        api.register_api("memory", spec)

        openapi = api.export_openapi("memory")
        assert openapi["openapi"] == "3.0.0"
        assert "/store" in openapi["paths"]

    def test_export_openapi_yaml(self):
        """测试导出 OpenAPI YAML"""
        api = DomainAPI()

        spec = APISpec(domain="memory", version="1.0.0")
        api.register_api("memory", spec)

        yaml_str = api.export_openapi_yaml("memory")
        assert isinstance(yaml_str, str)

        data = yaml.safe_load(yaml_str)
        assert data["openapi"] == "3.0.0"

    def test_route_request(self):
        """测试路由请求"""
        api = DomainAPI()

        def handler(payload):
            return {"result": "processed", "data": payload}

        spec = APISpec(
            domain="memory",
            version="1.0.0",
            endpoints=[
                APIEndpoint(
                    path="/store",
                    method=APIMethod.POST,
                    handler=handler,
                )
            ],
        )
        api.register_api("memory", spec)

        result = api.route_request("POST", "/store", {"key": "value"})

        assert result["result"] == "processed"
        assert result["data"] == {"key": "value"}

    def test_route_not_found(self):
        """测试路由不存在"""
        api = DomainAPI()

        with pytest.raises(ValueError, match="Route GET:/nonexistent not found"):
            api.route_request("GET", "/nonexistent", {})

    def test_unregister_api(self):
        """测试注销 API"""
        api = DomainAPI()

        spec = APISpec(domain="memory", version="1.0.0")
        api.register_api("memory", spec)

        assert "memory" in api.list_domains()

        result = api.unregister_api("memory")
        assert result is True
        assert "memory" not in api.list_domains()

        # 注销不存在的域
        result = api.unregister_api("nonexistent")
        assert result is False

    def test_unregister_specific_version(self):
        """测试注销指定版本"""
        api = DomainAPI()

        api.register_api("memory", APISpec(domain="memory", version="1.0.0"))
        api.register_api("memory", APISpec(domain="memory", version="2.0.0"))

        # 只注销 1.0.0
        api.unregister_api("memory", version="1.0.0")

        versions = api.list_versions("memory")
        assert len(versions) == 1
        assert "1.0.0" not in versions
        assert "2.0.0" in versions

    def test_get_endpoint(self):
        """测试获取端点"""
        api = DomainAPI()

        endpoint = APIEndpoint(
            path="/store",
            method=APIMethod.POST,
            description="Store data",
        )
        spec = APISpec(
            domain="memory",
            version="1.0.0",
            endpoints=[endpoint],
        )
        api.register_api("memory", spec)

        retrieved = api.get_endpoint("memory", "/store", "POST")
        assert retrieved is not None
        assert retrieved.description == "Store data"

        # 测试不存在的端点
        retrieved = api.get_endpoint("memory", "/nonexistent", "GET")
        assert retrieved is None

    def test_get_stats(self):
        """测试统计信息"""
        api = DomainAPI()

        # 带 handler 的端点会注册路由
        api.register_api(
            "memory",
            APISpec(
                domain="memory",
                version="1.0.0",
                endpoints=[
                    APIEndpoint(path="/store", method=APIMethod.POST, handler=lambda x: x),
                    APIEndpoint(path="/get", method=APIMethod.GET, handler=lambda x: x),
                ],
            ),
        )
        api.register_api(
            "execution",
            APISpec(
                domain="execution",
                version="1.0.0",
                endpoints=[
                    APIEndpoint(path="/run", method=APIMethod.POST, handler=lambda x: x),
                ],
            ),
        )

        stats = api.get_stats()

        assert stats["total_domains"] == 2
        assert stats["total_versions"] == 2
        assert stats["total_endpoints"] == 3
        assert stats["total_routes"] == 3


class TestVersionComparison:
    """版本号比较测试"""

    def test_version_sorting(self):
        """测试版本号排序"""
        api = DomainAPI()

        # 测试内部方法
        versions = ["1.0.0", "2.0.0", "1.5.0", "1.0.1", "0.9.9"]
        latest = api._get_latest_version(versions)
        assert latest == "2.0.0"

    def test_single_version(self):
        """测试单个版本"""
        api = DomainAPI()
        latest = api._get_latest_version(["1.0.0"])
        assert latest == "1.0.0"

    def test_empty_versions(self):
        """测试空版本列表"""
        api = DomainAPI()
        latest = api._get_latest_version([])
        assert latest == ""


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
