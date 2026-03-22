"""示例单元测试 - 验证测试框架正常工作"""


class TestDKnowledgeIntegration:
    """测试D_KnowledgeIntegration基础功能"""

    def test_module_import(self):
        """测试模块可以正常导入"""
        from organs.D_KnowledgeIntegration import api, core, services

        assert core is not None
        assert services is not None
        assert api is not None

    def test_fixtures(self, temp_dir, mock_factgraph):
        """测试pytest fixtures正常工作"""
        # 测试temp_dir fixture
        assert temp_dir.exists()
        assert temp_dir.is_dir()

        # 测试mock_factgraph fixture
        mock_factgraph.add_fact("test", "predicate", "object")
        results = mock_factgraph.query(sub="test")
        assert len(results) == 1
        assert results[0]["sub"] == "test"

    def test_temp_db_fixture(self, temp_db):
        """测试temp_db fixture"""
        assert temp_db.exists()
        assert temp_db.suffix == ".db"
        assert "test.db" == temp_db.name

    def test_sample_knowledge_fixture(self, sample_knowledge):
        """测试示例知识数据fixture"""
        assert len(sample_knowledge) == 2
        assert sample_knowledge[0]["title"] == "Test Article 1"
        assert sample_knowledge[1]["quality_score"] == 0.9
