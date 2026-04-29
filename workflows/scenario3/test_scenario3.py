# ---
# domain: workflows
# layer: tool
# status: active
# ---
"""场景三单元测试。"""
from __future__ import annotations

import importlib
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture
def sample_facts():
    return [
        {"sub": "Rust", "pred": "use_case", "obj": "系统编程", "source": "notes", "confidence": 0.9},
        {"sub": "Rust", "pred": "use_case", "obj": "WebAssembly", "source": "web", "confidence": 0.6},
        {"sub": "Go", "pred": "use_case", "obj": "并发编程", "source": "notes", "confidence": 0.8},
        {"sub": "Python", "pred": "use_case", "obj": "数据科学", "source": "bookmarks", "confidence": 0.85},
    ]


class TestTaskDecomposer:
    def setup_method(self):
        self.td = importlib.import_module("workflows.scenario3.task_decomposer")

    def test_decompose_deterministic(self):
        result = self.td.decompose("分析我的Rust学习进展")
        assert result.method == "deterministic"
        assert len(result.tasks) >= 3

    def test_decompose_empty_question(self):
        result = self.td.decompose("")
        assert len(result.tasks) >= 1

    def test_decompose_phases(self):
        result = self.td.decompose("比较Rust和Go的并发模型")
        assert len(result.tasks) >= 3
        phases = [t.phase for t in result.tasks]
        assert "P0" in phases or "P1" in phases

    def test_format_decomposition(self):
        result = self.td.decompose("测试问题")
        output = self.td.format_decomposition(result)
        assert "任务拆解结果" in output
        assert result.original_question in output

    def test_dataclass_types(self):
        task = self.td.DecomposedTask(task_id="T-001", description="test", phase="P1")
        assert task.task_id == "T-001"
        assert task.phase == "P1"
        result = self.td.DecompositionResult(original_question="q", tasks=[task])
        assert len(result.tasks) == 1


class TestKnowledgeRetriever:
    def setup_method(self):
        self.kr = importlib.import_module("workflows.scenario3.knowledge_retriever")

    def test_query_factgraph(self, sample_facts):
        fd, path = tempfile.mkstemp(suffix=".db")
        conn = sqlite3.connect(path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS fact_triples (
                id TEXT PRIMARY KEY, sub TEXT, pred TEXT, obj TEXT,
                metadata TEXT DEFAULT '{}', source_node_id TEXT DEFAULT 'local_prime',
                timestamp TEXT
            )
        """)
        for i, f in enumerate(sample_facts):
            meta = json.dumps({"source": f["source"], "confidence": f["confidence"]})
            conn.execute(
                "INSERT INTO fact_triples (id, sub, pred, obj, metadata) VALUES (?,?,?,?,?)",
                (str(i), f["sub"], f["pred"], f["obj"], meta),
            )
        conn.commit()

        results = self.kr.query_factgraph(conn, ["Rust", "Go"])
        assert len(results) >= 2
        conn.close()
        Path(path).unlink()

    def test_retrieve_basic(self):
        result = self.kr.retrieve("测试检索")
        assert "question" in result
        assert "total_graph_hits" in result
        assert "entities" in result


class TestInsightGenerator:
    def setup_method(self):
        self.ig = importlib.import_module("workflows.scenario3.insight_generator")

    def test_analyze_facts(self, sample_facts):
        facts = []
        for f in sample_facts:
            facts.append({
                "id": "test", "sub": f["sub"], "pred": f["pred"], "obj": f["obj"],
                "source": f["source"], "confidence": f["confidence"],
            })
        insight = self.ig.analyze_facts(facts, "测试问题")
        assert insight["total_facts_analyzed"] == 4
        assert len(insight["unique_entities"]) == 3
        assert insight["high_confidence_count"] >= 2

    def test_analyze_empty_facts(self):
        insight = self.ig.analyze_facts([], "空测试")
        assert insight["total_facts_analyzed"] == 0

    def test_update_graph(self, sample_facts):
        fd, path = tempfile.mkstemp(suffix=".db")
        conn = sqlite3.connect(path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS fact_triples (
                id TEXT PRIMARY KEY, sub TEXT, pred TEXT, obj TEXT,
                metadata TEXT DEFAULT '{}', source_node_id TEXT DEFAULT 'local_prime',
                timestamp TEXT
            )
        """)
        conn.commit()
        conn.close()

        insight = {
            "relationships": [
                {"source": "Rust", "target": "系统编程", "relation": "related_to", "evidence": "证据"},
            ]
        }
        stats = self.ig.update_graph(insight, db_path=path)
        assert stats["relations_added"] == 1
        Path(path).unlink()

    def test_generate_report(self):
        insight = {
            "question": "测试",
            "total_facts_analyzed": 5,
            "unique_entities": ["Rust", "Go"],
            "unique_sources": ["notes", "web"],
            "avg_confidence": 0.8,
            "high_confidence_count": 3,
            "low_confidence_count": 1,
            "conflict_pairs": 1,
            "topic_clusters": ["Rust", "Go"],
            "relationships": [],
            "insights": "测试洞察",
        }
        report = self.ig.generate_report(insight, {"relations_added": 2, "skipped": 0})
        assert "洞察分析报告" in report
        assert "Rust" in report


class TestEnhancedDecomposition:
    def setup_method(self):
        self.td = importlib.import_module("workflows.scenario3.task_decomposer")

    def _make_tasks(self):
        D = self.td.DecomposedTask
        return [
            D(task_id="T0", description="analysis task", phase="P0",
              dependencies=[], capability_hint="analysis.research.something"),
            D(task_id="T1", description="planning task", phase="P1",
              dependencies=[], capability_hint="planning.task"),
            D(task_id="T2", description="execution task", phase="P2",
              dependencies=[], capability_hint="general.task.*"),
        ]

    def test_topological_sort(self):
        tasks = self._make_tasks()
        graph = self.td.DependencyGraph(tasks)
        order = graph.topological_sort()
        assert len(order) == 3
        assert order.index("T0") < order.index("T1")
        assert order.index("T1") < order.index("T2")

    def test_missing_dependency_id_is_rejected(self):
        D = self.td.DecomposedTask
        tasks = [
            D(task_id="T0", description="orphan task", phase="PX", dependencies=["MISSING"]),
        ]
        with pytest.raises(ValueError, match="Unknown dependency"):
            self.td.DependencyGraph(tasks)

    def test_critical_path(self):
        tasks = self._make_tasks()
        graph = self.td.DependencyGraph(tasks)
        path = graph.critical_path()
        assert len(path) >= 2
        assert path[0] == "T0"

    def test_parallel_groups(self):
        tasks = self._make_tasks()
        graph = self.td.DependencyGraph(tasks)
        groups = graph.parallel_groups()
        assert len(groups) == 3
        assert groups[0] == ["T0"]
        assert groups[1] == ["T1"]
        assert groups[2] == ["T2"]

    def test_mermaid_output(self):
        tasks = self._make_tasks()
        graph = self.td.DependencyGraph(tasks)
        output = graph.to_mermaid()
        assert isinstance(output, str)
        assert len(output) > 0
        assert "graph" in output.lower()

    def test_ascii_output(self):
        tasks = self._make_tasks()
        graph = self.td.DependencyGraph(tasks)
        output = graph.to_ascii()
        assert isinstance(output, str)
        assert len(output) > 0

    def test_timeline_estimation(self):
        tasks = self._make_tasks()
        for t in tasks:
            est = self.td.TimelineEstimator.estimate(t)
            assert 0.1 <= est <= 5.0, f"Unexpected estimate {est} for {t.task_id}"

    def test_local_planner_wiring(self):
        result = self.td._wire_local_planner("test goal")
        assert result is None
