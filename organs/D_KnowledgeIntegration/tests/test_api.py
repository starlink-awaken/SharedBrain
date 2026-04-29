"""
API服务测试 - 验证API框架正常工作
"""

from fastapi.testclient import TestClient

from organs.D_KnowledgeIntegration.api.app import app


class TestAPIFramework:
    """测试API框架基础功能"""

    def test_app_creation(self):
        """测试应用创建"""
        assert app is not None
        assert app.title == "D_KnowledgeIntegration API"

    def test_health_endpoint(self):
        """测试健康检查端点"""
        client = TestClient(app)
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "version" in data

    def test_root_endpoint(self):
        """测试根端点"""
        client = TestClient(app)
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "service" in data
        assert data["service"] == "D_KnowledgeIntegration API"

    def test_knowledge_query_endpoint(self):
        """测试知识查询端点（占位符）"""
        client = TestClient(app)
        response = client.post(
            "/api/v1/docs/knowledge/query",
            json={
                "query": "test",
                "query_type": "semantic",
                "limit": 10,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "triples" in data
        assert "total_count" in data
