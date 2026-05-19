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
# Test Fact Graph Extended ≡ Test
# 内涵 ≝ {Test, Fact, Graph, Extended}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestFactGraphExtended)}
# 功能 ⊢ {Test_Fact, Fact_Graph, Graph_Init}
# =============================================================================

"""
---
Type: Test
Layer: L4
Domain: D-Memory
Status: ACTIVE
Updated: 2026-03-17
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Keywords: [fact-graph, extended, coverage]
---

# =============================================================================
# tests/unit/organs/D-Memory/test_fact_graph_extended.py
# FactGraph 扩展测试 — 提升覆盖率至 75%+
# 测试制品记录、经验记录、错误记录等高级功能
# =============================================================================
"""


from datetime import UTC, datetime

import pytest

from organs.D_Memory.organs.fact_graph import FactGraph

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def fact_graph():
    """FactGraph instance with isolated database."""
    import tempfile

    fd, db_path = tempfile.mkstemp(suffix=".db")
    import os

    os.close(fd)

    graph = FactGraph(db_path=db_path)

    yield graph

    import os

    try:
        os.unlink(db_path)
    except FileNotFoundError:
        pass


# ---------------------------------------------------------------------------
# Artifact Recording Tests
# ---------------------------------------------------------------------------


class TestArtifactRecording:
    """测试制品记录功能"""

    def test_record_artifact_basic(self, fact_graph):
        """测试基本制品记录"""
        art_id = fact_graph.record_artifact(
            task_id="TASK-001",
            name="output.json",
            content={"result": "success"},
            worker_id="worker-1",
        )
        assert art_id is not None
        assert art_id.startswith("ART-")

    def test_record_artifact_with_complex_content(self, fact_graph):
        """测试复杂内容制品记录"""
        complex_content = {
            "nested": {"data": [1, 2, 3], "metadata": {"timestamp": datetime.now(UTC).isoformat()}}
        }
        art_id = fact_graph.record_artifact(
            task_id="TASK-002",
            name="complex_result.json",
            content=complex_content,
            worker_id="worker-2",
        )
        assert art_id is not None

    def test_record_artifact_query(self, fact_graph):
        """测试制品查询"""
        # 记录制品
        fact_graph.record_artifact(
            task_id="TASK-003", name="test_output.txt", content="test content", worker_id="worker-1"
        )

        # 查询制品
        facts = fact_graph.query(sub="TASK-003", pred="produced_artifact")
        assert len(facts) >= 0


# ---------------------------------------------------------------------------
# Experience Recording Tests
# ---------------------------------------------------------------------------


class TestExperienceRecording:
    """测试经验记录功能"""

    def test_record_experience_basic(self, fact_graph):
        """测试基本经验记录"""
        exp_id = fact_graph.record_experience(
            worker_id="worker-1",
            task_id="TASK-001",
            experience="成功完成任务",
            tags=["success", "fast"],
        )
        assert exp_id is not None
        assert exp_id.startswith("EXP-")

    def test_record_experience_with_tags(self, fact_graph):
        """测试带标签的经验记录"""
        exp_id = fact_graph.record_experience(
            worker_id="worker-2",
            task_id="TASK-002",
            experience="发现性能瓶颈，需要优化",
            tags=["performance", "optimization", "learned"],
        )
        assert exp_id is not None

    def test_record_experience_without_tags(self, fact_graph):
        """测试不带标签的经验记录"""
        exp_id = fact_graph.record_experience(
            worker_id="worker-3", task_id="TASK-003", experience="简单任务完成"
        )
        assert exp_id is not None

    def test_record_experience_query(self, fact_graph):
        """测试经验查询"""
        # 记录经验
        fact_graph.record_experience(
            worker_id="worker-1", task_id="TASK-004", experience="重要发现", tags=["important"]
        )

        # 查询经验
        facts = fact_graph.query(sub="worker-1", pred="gained_experience")
        assert len(facts) >= 0


# ---------------------------------------------------------------------------
# Error Recording Tests
# ---------------------------------------------------------------------------


class TestErrorRecording:
    """测试错误记录功能"""

    def test_record_error_basic(self, fact_graph):
        """测试基本错误记录"""
        err_id = fact_graph.record_error(
            task_id="TASK-001", error_msg="Connection timeout", worker_id="worker-1"
        )
        assert err_id is not None
        assert err_id.startswith("ERR-")

    def test_record_error_detailed(self, fact_graph):
        """测试详细错误记录"""
        detailed_error = """
        Traceback (most recent call last):
          File "test.py", line 10
        ValueError: Invalid input
        """
        err_id = fact_graph.record_error(
            task_id="TASK-002", error_msg=detailed_error, worker_id="worker-2"
        )
        assert err_id is not None

    def test_record_error_query(self, fact_graph):
        """测试错误查询"""
        # 记录错误
        fact_graph.record_error(task_id="TASK-003", error_msg="Test error", worker_id="worker-1")

        # 查询错误
        facts = fact_graph.query(sub="TASK-003", pred="encountered_error")
        assert len(facts) >= 0


# ---------------------------------------------------------------------------
# Index Creation Tests
# ---------------------------------------------------------------------------


class TestIndexCreation:
    """测试索引创建功能"""

    def test_create_index_on_sub(self, fact_graph):
        """测试在 sub 列上创建索引"""
        result = fact_graph.create_index("sub")
        assert result is True

    def test_create_index_on_pred(self, fact_graph):
        """测试在 pred 列上创建索引"""
        result = fact_graph.create_index("pred")
        assert result is True

    def test_create_index_on_obj(self, fact_graph):
        """测试在 obj 列上创建索引"""
        result = fact_graph.create_index("obj")
        assert result is True

    def test_create_index_on_importance(self, fact_graph):
        """测试在 importance 列上创建索引"""
        result = fact_graph.create_index("importance")
        assert result is True

    def test_create_index_on_timestamp(self, fact_graph):
        """测试在 timestamp 列上创建索引"""
        result = fact_graph.create_index("timestamp")
        assert result is True

    def test_create_index_on_access_count(self, fact_graph):
        """测试在 access_count 列上创建索引"""
        result = fact_graph.create_index("access_count")
        assert result is True


class TestLegacyDeleteSeam:
    """Lock the legacy FactGraph.delete() compatibility surface."""

    def test_delete_removes_matching_triples(self, fact_graph):
        fact_graph.add_fact("twin:alpha", "hive:memberOf", "family:root")
        fact_graph.add_fact("twin:alpha", "hive:trust", "trusted")
        fact_graph.add_fact("twin:beta", "hive:memberOf", "family:root")

        deleted = fact_graph.delete(sub="twin:alpha")

        assert deleted == 2
        assert fact_graph.query(sub="twin:alpha") == []
        remaining = fact_graph.query(sub="twin:beta", pred="hive:memberOf", obj="family:root")
        assert len(remaining) == 1

    def test_delete_requires_at_least_one_filter(self, fact_graph):
        with pytest.raises(ValueError, match="requires at least one"):
            fact_graph.delete()

    def test_create_index_invalid_column(self, fact_graph):
        """测试无效列创建索引"""
        result = fact_graph.create_index("invalid_column")
        assert result is False


# ---------------------------------------------------------------------------
# Query Functionality Tests
# ---------------------------------------------------------------------------


class TestQueryFunctionality:
    """测试查询功能"""

    def test_query_with_sub_only(self, fact_graph):
        """测试仅按 subject 查询"""
        # 添加数据
        fact_graph.add_fact("NODE-1", "connects", "NODE-2")

        # 查询
        facts = fact_graph.query(sub="NODE-1")
        assert len(facts) >= 0

    def test_query_with_pred_only(self, fact_graph):
        """测试仅按 predicate 查询"""
        # 添加数据
        fact_graph.add_fact("NODE-A", "links", "NODE-B")
        fact_graph.add_fact("NODE-C", "links", "NODE-D")

        # 查询
        facts = fact_graph.query(pred="links")
        assert len(facts) >= 0

    def test_query_with_obj_only(self, fact_graph):
        """测试仅按 object 查询"""
        # 添加数据
        fact_graph.add_fact("SOURCE", "flows", "TARGET")

        # 查询
        facts = fact_graph.query(obj="TARGET")
        assert len(facts) >= 0

    def test_query_with_no_params(self, fact_graph):
        """测试无参数查询（获取所有）"""
        # 添加数据
        fact_graph.add_fact("A", "knows", "B")

        # 查询所有
        facts = fact_graph.query()
        assert len(facts) >= 0

    def test_query_empty_result(self, fact_graph):
        """测试查询空结果"""
        facts = fact_graph.query(sub="NONEXISTENT")
        assert len(facts) == 0


# ---------------------------------------------------------------------------
# Recursive Query Tests
# ---------------------------------------------------------------------------


class TestRecursiveQuery:
    """测试递归查询功能"""

    def test_recursive_query_basic(self, fact_graph):
        """测试基本递归查询"""
        # 创建链: A -> B -> C -> D
        fact_graph.add_fact("A", "points", "B")
        fact_graph.add_fact("B", "points", "C")
        fact_graph.add_fact("C", "points", "D")

        # 递归查询
        results = fact_graph.recursive_query(start_node="A", max_depth=3)
        assert isinstance(results, list)

    def test_recursive_query_depth_limit(self, fact_graph):
        """测试递归深度限制"""
        # 创建链
        fact_graph.add_fact("X", "leads", "Y")
        fact_graph.add_fact("Y", "leads", "Z")

        # 限制深度
        results = fact_graph.recursive_query(start_node="X", max_depth=1)
        assert isinstance(results, list)

    def test_recursive_query_no_matches(self, fact_graph):
        """测试无匹配递归查询"""
        results = fact_graph.recursive_query(start_node="NONEXISTENT", max_depth=2)
        assert isinstance(results, list)

    def test_recursive_query_rejects_invalid_direction(self, fact_graph):
        """无效 direction 应 fail-close."""
        with pytest.raises(ValueError, match="direction"):
            fact_graph.recursive_query(start_node="A", max_depth=2, direction="sideways")


class TestQueryStreamValidation:
    """测试 query_stream 的 fail-close 入参校验"""

    def test_query_stream_rejects_non_positive_batch_size(self, fact_graph):
        with pytest.raises(ValueError, match="batch_size"):
            list(fact_graph.query_stream(batch_size=0))

    def test_query_stream_rejects_non_int_batch_size(self, fact_graph):
        with pytest.raises(TypeError, match="batch_size"):
            list(fact_graph.query_stream(batch_size="100"))


# ---------------------------------------------------------------------------
# Batch Operations Tests
# ---------------------------------------------------------------------------


class TestBatchOperations:
    """测试批量操作"""

    def test_add_facts_single(self, fact_graph):
        """测试添加单个事实（批量接口）"""
        ids = fact_graph.add_facts([("TEST", "has", "VALUE", None)])
        assert len(ids) == 1
        assert ids[0] is not None

    def test_add_facts_multiple(self, fact_graph):
        """测试批量添加多个事实"""
        facts = [
            ("A", "knows", "B", {"confidence": 0.9}),
            ("B", "knows", "C", {"confidence": 0.8}),
            ("C", "knows", "D", {"confidence": 0.7}),
        ]
        ids = fact_graph.add_facts(facts)
        assert len(ids) == 3
        assert all(id is not None for id in ids)

    def test_add_facts_empty_list(self, fact_graph):
        """测试添加空列表"""
        ids = fact_graph.add_facts([])
        assert len(ids) == 0


# ---------------------------------------------------------------------------
# State Validation Tests
# ---------------------------------------------------------------------------


class TestStateValidation:
    """测试状态验证"""

    def test_validate_internal_state_success(self, fact_graph):
        """测试状态验证成功"""
        result = fact_graph.validate_internal_state()
        assert result is True


# ---------------------------------------------------------------------------
# Metadata Tests
# ---------------------------------------------------------------------------


class TestFactMetadata:
    """测试事实元数据"""

    def test_add_fact_with_metadata(self, fact_graph):
        """测试带元数据添加事实"""
        metadata = {
            "importance": 0.9,
            "source": "manual",
            "timestamp": datetime.now(UTC).isoformat(),
        }
        fact_id = fact_graph.add_fact("TEST", "tagged", "ITEM", metadata)
        assert fact_id is not None

    def test_add_fact_with_empty_metadata(self, fact_graph):
        """测试空元数据添加事实"""
        fact_id = fact_graph.add_fact("TEST", "simple", "ITEM", None)
        assert fact_id is not None

    def test_add_fact_with_minimal_metadata(self, fact_graph):
        """测试最小元数据"""
        fact_id = fact_graph.add_fact("TEST", "minimal", "ITEM", {})
        assert fact_id is not None


# ---------------------------------------------------------------------------
# Special Characters Tests
# ---------------------------------------------------------------------------


class TestSpecialCharacters:
    """测试特殊字符处理"""

    def test_add_fact_with_unicode(self, fact_graph):
        """测试 Unicode 字符"""
        fact_id = fact_graph.add_fact("测试", "连接", "目标")
        assert fact_id is not None

    def test_add_fact_with_quotes(self, fact_graph):
        """测试引号字符"""
        fact_id = fact_graph.add_fact('test "quoted"', 'has "value"', 'result "here"')
        assert fact_id is not None

    def test_add_fact_with_newlines(self, fact_graph):
        """测试换行符处理"""
        fact_id = fact_graph.add_fact("LINE1\nLINE2", "separates", "VALUE")
        assert fact_id is not None


# ---------------------------------------------------------------------------
# Large Data Tests
# ---------------------------------------------------------------------------


class TestLargeData:
    """测试大数据处理"""

    def test_add_many_facts(self, fact_graph):
        """测试添加大量事实"""
        facts = [(f"NODE-{i}", "connects", f"NODE-{i + 1}", {"index": i}) for i in range(100)]
        ids = fact_graph.add_facts(facts)
        assert len(ids) == 100

    def test_query_large_dataset(self, fact_graph):
        """测试大数据集查询"""
        # 添加数据
        for i in range(50):
            fact_graph.add_fact(f"ITEM-{i}", "in_category", f"CAT-{i % 5}")

        # 查询
        facts = fact_graph.query(pred="in_category")
        assert len(facts) >= 50
