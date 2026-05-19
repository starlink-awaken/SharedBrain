from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Unit tests for Symphony StructuralMerger multi-agent conflict resolution
Owner: SharedBrain
Version: 2.0.0
Authority: organs/D-Execution/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Structural Merger ≡ Test
# 内涵 ≝ {Test, Structural, Merger}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestStructuralMerger)}
# 功能 ⊢ {Test_Merger, Test_Conflict, Test_Resolution}
# =============================================================================
import logging
import tempfile
from pathlib import Path

from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from organs.D_Execution.organs.structural_merger import (
    AgentDiff,
    MergeResult,
    MergeStrategy,
    StructuralMerger,
    three_way_merge,
)

_log = logging.getLogger(__name__)


class TestStructuralMergerInitialization:
    """测试 StructuralMerger 初始化"""

    def test_initialization(self) -> None:
        """测试基本初始化"""
        merger = StructuralMerger()
        assert merger.master_root is not None
        assert merger._merge_stats["total_merges"] == 0

    def test_initialization_with_custom_root(self) -> None:
        """测试自定义根目录初始化"""
        with tempfile.TemporaryDirectory() as tmpdir:
            custom_root = Path(tmpdir)
            merger = StructuralMerger(master_root=custom_root)
            assert merger.master_root == custom_root


class TestASTMerge:
    """测试 AST 合并功能"""

    def test_simple_function_merge(self) -> None:
        """测试简单函数合并"""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)

            # 创建基础文件
            base_file = tmpdir / "test_module.py"
            base_content = '''"""Base module."""
def base_function():
    """Base docstring."""
    return 1
'''
            base_file.write_text(base_content)

            # 创建新版本（新增函数）
            new_file = tmpdir / "test_module_new.py"
            new_content = '''"""Base module."""
def base_function():
    """Base docstring."""
    return 1

def new_function():
    """New function with detailed docs."""
    return 2
'''
            new_file.write_text(new_content)

            merger = StructuralMerger(master_root=tmpdir)
            result = merger._ast_merge(base_file, new_file)

            assert result["success"] is True
            assert "new_function" in result["content"]
            assert "base_function" in result["content"]

    def test_function_replacement_with_detail_preference(self) -> None:
        """测试详细版本优先替换"""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)

            # 基础版本（简单）
            base_file = tmpdir / "simple.py"
            base_content = """def process(data):
    return data
"""
            base_file.write_text(base_content)

            # 新版本（详细）
            new_file = tmpdir / "detailed.py"
            new_content = '''def process(data: list[str]) -> dict[str, int]:
    """
    Process input data and return statistics.

    Args:
        data: List of strings to process

    Returns:
        Dictionary with statistics
    """
    try:
        return {"count": len(data)}
    except Exception as e:
        _log.error("Processing failed: %s", e)
        return {}
'''
            new_file.write_text(new_content)

            merger = StructuralMerger(master_root=tmpdir)
            result = merger._ast_merge(base_file, new_file)

            assert result["success"] is True
            # 确保保留了详细版本
            assert "Args:" in result["content"] or "list[str]" in result["content"]

    def test_syntax_error_handling(self) -> None:
        """测试语法错误处理"""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)

            base_file = tmpdir / "valid.py"
            base_file.write_text("def foo(): return 1")

            new_file = tmpdir / "invalid.py"
            new_file.write_text("def bar(: return 2")  # 语法错误

            merger = StructuralMerger(master_root=tmpdir)
            result = merger._ast_merge(base_file, new_file)

            assert result["success"] is False
            assert "reason" in result


class TestAgentChainMerge:
    """测试多 Agent 链合并"""

    def test_single_agent_merge(self) -> None:
        """测试单 Agent 合并"""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            merger = StructuralMerger(master_root=tmpdir)

            # 创建测试文件
            test_file = tmpdir / "agent1_file.py"
            test_file.write_text("def agent1_func(): return 1")

            diff = AgentDiff(
                agent_id="agent1",
                task_id="task1",
                patch_content="",
                added_files=["agent1_file.py"],
            )

            result = merger.merge_agent_chain([diff])

            assert result.success is True
            assert len(result.merged_files) == 1

    def test_three_agent_conflict_detection(self) -> None:
        """测试三 Agent 冲突检测"""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            merger = StructuralMerger(master_root=tmpdir)

            # 创建同一文件的三个不同版本
            shared_file = tmpdir / "shared.py"
            shared_file.write_text("original")

            diffs = [
                AgentDiff(
                    agent_id="agent1",
                    task_id="task1",
                    patch_content="version1",
                    modified_files=["shared.py"],
                ),
                AgentDiff(
                    agent_id="agent2",
                    task_id="task1",
                    patch_content="version2",
                    modified_files=["shared.py"],
                ),
                AgentDiff(
                    agent_id="agent3",
                    task_id="task1",
                    patch_content="version3",
                    modified_files=["shared.py"],
                ),
            ]

            result = merger.merge_agent_chain(diffs)

            # 应该检测到冲突
            assert len(result.conflicts) >= 1

    def test_prefer_detailed_strategy(self) -> None:
        """测试 PREFER_DETAILED 策略"""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            merger = StructuralMerger(master_root=tmpdir)

            # 创建简单版本和详细版本
            simple_file = tmpdir / "simple.py"
            simple_file.write_text("def func(): return 1")

            # 详细版本需要通过其他方式模拟
            # 这里简化测试

            diff = AgentDiff(
                agent_id="detailed_agent",
                task_id="task1",
                patch_content="",
                added_files=["detailed.py"],
            )

            result = merger.merge_agent_chain([diff], strategy=MergeStrategy.PREFER_DETAILED)

            assert result.metadata["strategy"] == "PREFER_DETAILED"


class TestThreeWayMerge:
    """测试三方合并"""

    def test_no_conflict_merge(self) -> None:
        """测试无冲突合并"""
        base = "line1\nline2\nline3\n"
        left = "line1\nline2 modified\nline3\n"
        right = "line1\nline2\nline3 modified\n"

        success, merged = three_way_merge(base, left, right)

        assert success is True
        assert isinstance(merged, str)

    def test_identical_content(self) -> None:
        """测试内容相同"""
        content = "line1\nline2\nline3\n"

        success, merged = three_way_merge(content, content, content)

        assert success is True
        assert merged == content

    def test_one_side_unchanged(self) -> None:
        """测试一侧未变更"""
        base = "line1\nline2\nline3\n"
        left = "line1\nline2\nline3\n"
        right = "line1\nline2 modified\nline3\n"

        success, merged = three_way_merge(base, left, right)

        assert success is True
        assert "line2 modified" in merged


class TestMergeResult:
    """测试 MergeResult 数据结构"""

    def test_successful_result(self) -> None:
        """测试成功结果"""
        result = MergeResult(
            success=True,
            merged_files=["file1.py", "file2.py"],
            conflicts=[],
            skipped_files=[],
        )

        assert result.success is True
        assert len(result.merged_files) == 2

    def test_result_with_metadata(self) -> None:
        """测试带元数据的结果"""
        result = MergeResult(
            success=False,
            merged_files=[],
            conflicts=[],
            skipped_files=["conflict.py"],
            metadata={
                "strategy": "MANUAL",
                "agent_count": 3,
                "audit_passed": False,
            },
        )

        assert result.success is False
        assert result.metadata["agent_count"] == 3


class TestSymphonyIntegration:
    """测试 Symphony Protocol 集成"""

    def test_truth_baseline_establishment(self) -> None:
        """测试基准真理锁定"""
        merger = StructuralMerger()
        meta = {"added_files": ["test.py"], "modified_files": []}

        baseline = merger._establish_truth_baseline(meta)

        assert "locked_files" in baseline
        assert "protected_patterns" in baseline
        assert "Z-Core" in baseline["protected_patterns"]

    def test_dependency_graph_building(self) -> None:
        """测试依赖图构建"""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            merger = StructuralMerger(master_root=tmpdir)

            # 创建带导入的文件
            test_file = tmpdir / "module.py"
            test_file.write_text("import os\nfrom pathlib import Path\n")

            graph = merger._build_dependency_graph(["module.py"])

            assert "module.py" in graph
            assert "os" in graph["module.py"]
            assert "pathlib" in graph["module.py"]


class TestNodeID:
    """测试节点 ID 生成"""

    def test_function_node_id(self) -> None:
        """测试函数节点 ID"""
        merger = StructuralMerger()
        import ast

        func_node = ast.FunctionDef(name="test_func", args=ast.arguments(), body=[])
        node_id = merger._node_id(func_node)

        assert "FunctionDef:test_func" == node_id

    def test_class_node_id(self) -> None:
        """测试类节点 ID"""
        merger = StructuralMerger()
        import ast

        class_node = ast.ClassDef(name="TestClass", bases=[], body=[])
        node_id = merger._node_id(class_node)

        assert "ClassDef:TestClass" == node_id


class TestMergeStatistics:
    """测试合并统计"""

    def test_statistics_tracking(self) -> None:
        """测试统计跟踪"""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            merger = StructuralMerger(master_root=tmpdir)

            initial_stats = merger._merge_stats.copy()
            assert initial_stats["total_merges"] == 0

            # 执行一次合并
            test_file = tmpdir / "test.py"
            test_file.write_text("def test(): return 1")

            diff = AgentDiff(
                agent_id="agent1",
                task_id="task1",
                patch_content="",
                added_files=["test.py"],
            )

            merger.merge_agent_chain([diff])

            # 检查统计更新
            assert merger._merge_stats["total_merges"] >= 1
