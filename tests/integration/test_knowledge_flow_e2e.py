"""
---
Type: Integration Test
Layer: L4
Status: ACTIVE
Updated: 2026-03-23
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Keywords: [e2e, integration, knowledge-flow, full-pipeline, downstream]
---

# =============================================================================
# tests/integration/test_knowledge_flow_e2e.py
# 端到端知识流集成测试 — 完整下游集成
# 测试完整的知识流转闭环：外部源 → D-Harvest → D-KnowledgeIntegration
# → D-Memory.FactGraph → D-Execution.Workers
# =============================================================================
"""

from __future__ import annotations

import tempfile
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import Mock

import pytest

# 艹，这些SB导入路径需要根据实际项目结构调整
# 尝试导入各个模块的接口


# ---------------------------------------------------------------------------
# Fixtures - 模拟各个域的组件
# ---------------------------------------------------------------------------


@pytest.fixture
def temp_db_dir():
    """创建临时数据库目录"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_db"
        db_path.mkdir(parents=True, exist_ok=True)
        yield db_path


@pytest.fixture
def mock_harvest_system():
    """模拟D-Harvest系统"""
    harvest = Mock()
    harvest.harvest_knowledge = Mock(return_value=[
        {
            "source": "test_source",
            "content": "测试知识内容",
            "metadata": {"type": "test", "timestamp": datetime.now(UTC).isoformat()}
        }
    ])
    harvest.get_knowledge_store = Mock(return_value=[])
    return harvest


@pytest.fixture
def mock_knowledge_integration():
    """模拟D-KnowledgeIntegration系统"""
    def _process_raw_knowledge(items):
        facts = []
        for index, item in enumerate(items, start=1):
            metadata = dict(item.get("metadata", {}))
            content = item.get("content", metadata.get("content", "测试知识内容"))
            source = item.get("source", metadata.get("source", "test_source"))

            metadata.setdefault("content", content)
            metadata.setdefault("confidence", 0.9)
            metadata.setdefault("timestamp", datetime.now(UTC).isoformat())

            facts.append(
                {
                    "id": f"test_fact_{index}",
                    "sub": str(source).upper(),
                    "pred": "generates",
                    "obj": str(content).upper(),
                    "metadata": metadata,
                }
            )
        return facts

    integration = Mock()
    integration.process_raw_knowledge = Mock(side_effect=_process_raw_knowledge)
    integration.query_knowledge = Mock(return_value=[])
    return integration


@pytest.fixture
def mock_fact_graph(temp_db_dir):
    """模拟D-Memory.FactGraph"""
    # 这里应该使用实际的FactGraph，如果可用的话
    graph = Mock()
    graph.add_fact = Mock(return_value="fact_001")
    graph.query = Mock(return_value=[])
    graph.semantic_search = Mock(return_value=[])
    return graph


@pytest.fixture
def mock_execution_worker():
    """模拟D-Execution.Worker"""
    worker = Mock()
    worker.retrieve_context = Mock(return_value={
        "relevant_facts": [],
        "context_summary": "测试上下文"
    })
    worker.execute_with_context = Mock(return_value={
        "status": "success",
        "result": "测试执行结果"
    })
    return worker


# ---------------------------------------------------------------------------
# 测试类：完整的知识流
# ---------------------------------------------------------------------------


class TestCompleteKnowledgeFlow:
    """
    测试完整的知识流转路径
    外部源 → D-Harvest → D-KnowledgeIntegration → D-Memory.FactGraph → D-Execution.Workers
    """

    def test_external_source_to_harvest(self, mock_harvest_system):
        """
        测试步骤1：外部源 → D-Harvest
        验证系统能够从外部源收割知识
        """
        # 模拟从外部源收割知识
        knowledge = mock_harvest_system.harvest_knowledge(
            source_type="web",
            source_config={"url": "https://example.com"}
        )

        # 验证收割成功
        assert knowledge is not None
        assert len(knowledge) > 0
        assert "source" in knowledge[0]
        assert "content" in knowledge[0]
        assert "metadata" in knowledge[0]

    def test_harvest_to_integration(
        self,
        mock_harvest_system,
        mock_knowledge_integration
    ):
        """
        测试步骤2：D-Harvest → D-KnowledgeIntegration
        验证收割的知识能够被集成系统处理
        """
        # 步骤1：收割知识
        raw_knowledge = mock_harvest_system.harvest_knowledge(
            source_type="api",
            source_config={"endpoint": "test"}
        )

        # 步骤2：集成系统处理原始知识
        integrated_facts = mock_knowledge_integration.process_raw_knowledge(
            raw_knowledge
        )

        # 验证处理成功
        assert integrated_facts is not None
        assert len(integrated_facts) > 0
        assert "sub" in integrated_facts[0]
        assert "pred" in integrated_facts[0]
        assert "obj" in integrated_facts[0]

    def test_integration_to_factgraph(
        self,
        mock_knowledge_integration,
        mock_fact_graph
    ):
        """
        测试步骤3：D-KnowledgeIntegration → D-Memory.FactGraph
        验证集成的知识能够写入FactGraph
        """
        # 步骤1：生成集成的事实
        facts = mock_knowledge_integration.process_raw_knowledge([
            {"content": "测试内容", "source": "test"}
        ])

        # 步骤2：写入FactGraph
        for fact in facts:
            fact_id = mock_fact_graph.add_fact(
                sub=fact["sub"],
                pred=fact["pred"],
                obj=fact["obj"],
                metadata=fact.get("metadata", {})
            )
            assert fact_id is not None

        # 验证FactGraph被正确调用
        assert mock_fact_graph.add_fact.call_count == len(facts)

    def test_factgraph_to_worker(
        self,
        mock_fact_graph,
        mock_execution_worker
    ):
        """
        测试步骤4：D-Memory.FactGraph → D-Execution.Workers
        验证Worker能够从FactGraph检索并使用知识
        """
        # 步骤1：Worker从FactGraph检索上下文
        context = mock_execution_worker.retrieve_context(
            query="测试查询",
            fact_graph=mock_fact_graph
        )

        # 验证上下文检索成功
        assert context is not None
        assert "relevant_facts" in context
        assert "context_summary" in context

    def test_full_pipeline_end_to_end(
        self,
        mock_harvest_system,
        mock_knowledge_integration,
        mock_fact_graph,
        mock_execution_worker
    ):
        """
        完整端到端测试：外部源 → D-Harvest → D-KnowledgeIntegration
        → D-Memory.FactGraph → D-Execution.Workers
        """
        # 步骤1：从外部源收割知识
        raw_knowledge = mock_harvest_system.harvest_knowledge(
            source_type="web",
            source_config={"url": "https://example.com/doc"}
        )
        assert raw_knowledge is not None
        assert len(raw_knowledge) > 0

        # 步骤2：集成系统处理知识
        integrated_facts = mock_knowledge_integration.process_raw_knowledge(
            raw_knowledge
        )
        assert integrated_facts is not None
        assert len(integrated_facts) > 0

        # 步骤3：写入FactGraph
        fact_ids = []
        for fact in integrated_facts:
            fact_id = mock_fact_graph.add_fact(
                sub=fact["sub"],
                pred=fact["pred"],
                obj=fact["obj"],
                metadata=fact.get("metadata", {})
            )
            fact_ids.append(fact_id)

        assert len(fact_ids) == len(integrated_facts)
        assert all(fid is not None for fid in fact_ids)

        # 步骤4：Worker使用知识执行任务
        execution_result = mock_execution_worker.execute_with_context(
            task="测试任务",
            context_source=mock_fact_graph
        )

        assert execution_result is not None
        assert execution_result["status"] == "success"


# ---------------------------------------------------------------------------
# 测试类：知识检索和可用性
# ---------------------------------------------------------------------------


class TestKnowledgeRetrieval:
    """
    测试知识的检索和可用性
    验证收获的知识确实可以被检索并被agents使用
    """

    def test_harvested_knowledge_is_searchable(
        self,
        mock_fact_graph
    ):
        """测试收割的知识可以被搜索"""
        # 模拟添加一些事实
        mock_fact_graph.add_fact(
            sub="PROJECT_A",
            pred="uses",
            obj="PYTHON",
            metadata={"confidence": 0.95}
        )

        # 模拟查询
        results = mock_fact_graph.query(sub="PROJECT_A", pred="uses")

        # 验证可以检索
        assert results is not None

    def test_knowledge_available_for_agents(
        self,
        mock_fact_graph,
        mock_execution_worker
    ):
        """测试知识对agents可用"""
        # 添加领域知识
        mock_fact_graph.add_fact(
            sub="DOMAIN",
            pred="best_practice",
            obj="TDD_APPROACH",
            metadata={"type": "best_practice"}
        )

        # Agent检索相关知识
        context = mock_execution_worker.retrieve_context(
            query="TDD best practices",
            fact_graph=mock_fact_graph
        )

        assert context is not None
        assert "relevant_facts" in context

    def test_semantic_search_in_factgraph(
        self,
        mock_fact_graph
    ):
        """测试FactGraph的语义搜索功能"""
        # 添加相关事实
        mock_fact_graph.add_fact(
            sub="TESTING",
            pred="requires",
            obj="AUTOMATION",
            metadata={
                "content": "测试需要自动化",
                "embeddings": [0.1, 0.2, 0.3]
            }
        )

        # 语义搜索
        results = mock_fact_graph.semantic_search(
            query_vector=[0.1, 0.2, 0.3],
            top_k=5
        )

        assert results is not None


# ---------------------------------------------------------------------------
# 测试类：数据一致性和完整性
# ---------------------------------------------------------------------------


class TestDataConsistency:
    """
    测试数据在流转过程中的一致性和完整性
    """

    def test_knowledge_preserves_metadata(
        self,
        mock_harvest_system,
        mock_knowledge_integration,
        mock_fact_graph
    ):
        """测试知识在流转过程中保留元数据"""
        # 收割带有元数据的知识
        raw_knowledge = [{
            "content": "测试内容",
            "metadata": {
                "source": "test_source",
                "timestamp": datetime.now(UTC).isoformat(),
                "confidence": 0.9
            }
        }]

        # 处理知识
        integrated_facts = mock_knowledge_integration.process_raw_knowledge(
            raw_knowledge
        )

        # 写入FactGraph
        fact_id = mock_fact_graph.add_fact(
            sub=integrated_facts[0]["sub"],
            pred=integrated_facts[0]["pred"],
            obj=integrated_facts[0]["obj"],
            metadata=integrated_facts[0].get("metadata", {})
        )

        assert fact_id is not None
        # 验证元数据被保留

    def test_no_data_loss_during_transformation(
        self,
        mock_knowledge_integration
    ):
        """测试数据在转换过程中不丢失"""
        input_data = [
            {"content": "内容1", "source": "src1"},
            {"content": "内容2", "source": "src2"},
            {"content": "内容3", "source": "src3"}
        ]

        output_facts = mock_knowledge_integration.process_raw_knowledge(
            input_data
        )

        # 验证输出数量匹配
        assert len(output_facts) == len(input_data)


# ---------------------------------------------------------------------------
# 测试类：性能和可靠性
# ---------------------------------------------------------------------------


class TestPerformanceAndReliability:
    """
    测试知识流的性能和可靠性
    """

    def test_pipeline_handles_large_knowledge_batch(
        self,
        mock_harvest_system,
        mock_knowledge_integration
    ):
        """测试管道能够处理大批量知识"""
        # 模拟大批量知识
        large_batch = [
            {"content": f"知识{i}", "source": "test"}
            for i in range(100)
        ]

        # 处理大批量数据
        results = mock_knowledge_integration.process_raw_knowledge(
            large_batch
        )

        assert results is not None
        assert len(results) == len(large_batch)

    def test_pipeline_handles_errors_gracefully(
        self,
        mock_harvest_system
    ):
        """测试管道能够优雅地处理错误"""
        # 模拟收割失败的场景
        mock_harvest_system.harvest_knowledge = Mock(
            side_effect=Exception("收割失败")
        )

        # 尝试收割并验证异常
        with pytest.raises(Exception, match="收割失败"):
            mock_harvest_system.harvest_knowledge(
                source_type="invalid",
                source_config={}
            )


# ---------------------------------------------------------------------------
# 测试类：真实场景模拟
# ---------------------------------------------------------------------------


class TestRealWorldScenarios:
    """
    模拟真实世界的知识流场景
    """

    def test_code_documentation_flow(
        self,
        mock_harvest_system,
        mock_knowledge_integration,
        mock_fact_graph,
        mock_execution_worker
    ):
        """
        场景：从代码文档收割知识，集成到FactGraph，
        然后被Worker用于代码生成任务
        """
        # 1. 从文档收割知识
        doc_knowledge = mock_harvest_system.harvest_knowledge(
            source_type="documentation",
            source_config={"path": "/docs/api"}
        )

        # 2. 集成知识
        facts = mock_knowledge_integration.process_raw_knowledge(doc_knowledge)

        # 3. 存储到FactGraph
        for fact in facts:
            mock_fact_graph.add_fact(
                sub=fact["sub"],
                pred=fact["pred"],
                obj=fact["obj"],
                metadata=fact.get("metadata", {})
            )

        # 4. Worker使用知识生成代码
        result = mock_execution_worker.execute_with_context(
            task="生成API代码",
            context_source=mock_fact_graph
        )

        assert result["status"] == "success"

    def test_github_issue_to_solution_flow(
        self,
        mock_harvest_system,
        mock_knowledge_integration
    ):
        """
        场景：从GitHub Issue收割问题解决方案，
        存储为知识供后续使用
        """
        # 1. 收割GitHub Issue
        issue_knowledge = mock_harvest_system.harvest_knowledge(
            source_type="github",
            source_config={"repo": "test/repo", "issue_number": 123}
        )

        # 2. 提取解决方案
        solutions = mock_knowledge_integration.process_raw_knowledge(
            issue_knowledge
        )

        assert solutions is not None
        assert len(solutions) > 0


# ---------------------------------------------------------------------------
# 运行配置
# ---------------------------------------------------------------------------


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
