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
# Test Nks Task Planner ≡ Test
# 内涵 ≝ {Test, Nks, Task, Planner}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestNksTaskPlanner)}
# 功能 ⊢ {Test_Nks, Nks_Task, Task_Init}
# =============================================================================
import logging
import os
import tempfile
import unittest

_log = logging.getLogger(__name__)

from organs.D_Execution.organs.nks_task_planner import (
    AgentContext,
    ExecutionStrategy,
    NKSTaskPlanner,
    TaskAnalysis,
    get_global_planner,
    reset_global_planner,
)
from organs.D_Execution.organs.symphony.models import AgentProfile
from organs.D_Memory.organs.nks.graph_store import Entity, GraphStore, Relation
from organs.D_Memory.organs.nks.impact_analyzer import ImpactAnalyzer, ImpactReport
from organs.D_Memory.organs.nks.query_engine import GraphQueryEngine


class TestNKSTaskPlanner(unittest.TestCase):
    """Test suite for NKSTaskPlanner."""

    def setUp(self):
        """Set up test database and planner."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_graph.db")
        self.store = GraphStore(self.db_path)
        self.impact_analyzer = ImpactAnalyzer(graph_store=self.store)
        self.query_engine = GraphQueryEngine(self.store)
        self.planner = NKSTaskPlanner(
            impact_analyzer=self.impact_analyzer,
            query_engine=self.query_engine,
        )

        # Create test entities for D-Memory domain
        self.test_entities = {
            "db_connect": Entity(
                entity_id="db_connect",
                name="connect",
                properties={"type": "function", "domain": "D-Memory", "file": "db.py"},
                source_files=["organs/D-Memory/organs/db.py"],
            ),
            "db_query": Entity(
                entity_id="db_query",
                name="query",
                properties={"type": "function", "domain": "D-Memory", "file": "db.py"},
                source_files=["organs/D-Memory/organs/db.py"],
            ),
            "cache_get": Entity(
                entity_id="cache_get",
                name="get",
                properties={"type": "function", "domain": "D-Memory", "file": "cache.py"},
                source_files=["organs/D-Memory/organs/cache.py"],
            ),
            "user_service": Entity(
                entity_id="user_service",
                name="UserService",
                properties={"type": "class", "domain": "D-Execution", "file": "service.py"},
                source_files=["organs/D-Execution/organs/service.py"],
            ),
        }

        # Add all entities
        for entity in self.test_entities.values():
            self.store.add_entity(entity)

        # Create relations
        self.relations = [
            Relation(
                relation_id="rel_1",
                source_id="user_service",
                target_id="db_connect",
                relation_type="calls",
                confidence=1.0,
            ),
            Relation(
                relation_id="rel_2",
                source_id="user_service",
                target_id="cache_get",
                relation_type="calls",
                confidence=0.9,
            ),
            Relation(
                relation_id="rel_3",
                source_id="db_query",
                target_id="db_connect",
                relation_type="calls",
                confidence=1.0,
            ),
        ]

        for rel in self.relations:
            self.store.add_relation(rel)

    def tearDown(self):
        """Clean up test database."""
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)
        reset_global_planner()

    def test_initialization(self):
        """Test planner initialization."""
        self.assertIsNotNone(self.planner.impact_analyzer)
        self.assertIsNotNone(self.planner.query_engine)
        self.assertEqual(self.planner.organ_name, "nks_task_planner")

    def test_analyze_task(self):
        """Test task analysis."""
        analysis = self.planner.analyze_task(
            task_description="Add error handling to database connections",
            modified_files=["organs/D-Memory/organs/db.py"],
            change_type="modify",
        )

        self.assertIsInstance(analysis, TaskAnalysis)
        self.assertGreaterEqual(analysis.risk_score, 0.0)
        self.assertLessEqual(analysis.risk_score, 1.0)
        self.assertIsNotNone(analysis.impact_report)
        self.assertIn("modified_files_count", analysis.metadata)

    def test_analyze_task_returns_correct_structure(self):
        """Test that analyze_task returns properly structured result."""
        analysis = self.planner.analyze_task(
            task_description="Test task",
            modified_files=["organs/D-Memory/organs/db.py"],
        )

        # Check all required fields
        self.assertIsNotNone(analysis.execution_strategy)
        self.assertIn(analysis.execution_strategy, ["parallel", "sequential", "careful"])
        self.assertIsInstance(analysis.affected_components, list)
        self.assertIsInstance(analysis.test_files, list)
        self.assertIsInstance(analysis.related_code, list)
        self.assertIsInstance(analysis.suggested_agents, list)

    def test_suggest_agents_for_task(self):
        """Test agent suggestion."""
        affected_entities = [
            self.test_entities["db_connect"],
            self.test_entities["db_query"],
        ]

        available_agents = [
            AgentProfile(
                agent_id="agent_1",
                capabilities={"code_generation": 0.8, "debugging": 0.6},
                specialization="D-Memory",
                current_load=0.3,
            ),
            AgentProfile(
                agent_id="agent_2",
                capabilities={"code_generation": 0.6, "architecture_design": 0.9},
                specialization="D-Execution",
                current_load=0.1,
            ),
        ]

        suggestions = self.planner.suggest_agents_for_task(affected_entities, available_agents)

        self.assertIsInstance(suggestions, list)
        self.assertEqual(len(suggestions), 2)

        # Check structure
        for agent, score in suggestions:
            self.assertIsInstance(agent, AgentProfile)
            self.assertIsInstance(score, float)
            self.assertGreaterEqual(score, 0.0)
            self.assertLessEqual(score, 1.0)

    def test_select_tests_for_task(self):
        """Test test selection."""
        report = ImpactReport(
            risk_score=0.5,
            suggested_tests=["tests/unit/test_db.py"],
        )

        test_files = self.planner.select_tests_for_task(
            modified_files=["organs/D-Memory/organs/db.py"],
            impact_report=report,
        )

        self.assertIsInstance(test_files, list)
        # Should include suggested tests from report
        self.assertIn("tests/unit/test_db.py", test_files)

    def test_determine_execution_strategy(self):
        """Test execution strategy determination."""
        # Low risk - parallel
        strategy = self.planner.determine_execution_strategy(0.2, 1)
        self.assertEqual(strategy, ExecutionStrategy.PARALLEL)

        # Medium risk - sequential
        strategy = self.planner.determine_execution_strategy(0.5, 1)
        self.assertEqual(strategy, ExecutionStrategy.SEQUENTIAL)

        # High risk - careful
        strategy = self.planner.determine_execution_strategy(0.8, 1)
        self.assertEqual(strategy, ExecutionStrategy.CAREFUL)

        # Large change increases risk
        strategy = self.planner.determine_execution_strategy(0.25, 15)
        self.assertEqual(strategy, ExecutionStrategy.SEQUENTIAL)

    def test_get_agent_context(self):
        """Test agent context provision."""
        context = self.planner.get_agent_context(
            agent_id="test_agent",
            task_files=["organs/D-Memory/organs/db.py"],
        )

        self.assertIsInstance(context, AgentContext)
        self.assertEqual(context.affected_files, ["organs/D-Memory/organs/db.py"])
        self.assertIn("architecture_overview", context.to_dict())
        self.assertIn("call_graphs", context.to_dict())
        self.assertIn("related_entities", context.to_dict())
        self.assertIn("risk_assessment", context.to_dict())

    def test_task_analysis_to_dict(self):
        """Test TaskAnalysis serialization."""
        analysis = TaskAnalysis(
            risk_score=0.5,
            affected_components=["D-Memory"],
            test_files=["test.py"],
            execution_strategy="sequential",
        )

        data = analysis.to_dict()
        self.assertEqual(data["risk_score"], 0.5)
        self.assertEqual(data["risk_level"].upper(), "MEDIUM")
        self.assertEqual(data["affected_components"], ["D-Memory"])
        self.assertEqual(data["test_files"], ["test.py"])
        self.assertEqual(data["execution_strategy"], "sequential")

    def test_agent_context_to_dict(self):
        """Test AgentContext serialization."""
        context = AgentContext(
            architecture_overview="Test overview",
            affected_files=["test.py"],
            risk_assessment={"score": 0.5},
        )

        data = context.to_dict()
        self.assertEqual(data["architecture_overview"], "Test overview")
        self.assertEqual(data["affected_files"], ["test.py"])
        self.assertEqual(data["risk_assessment"]["score"], 0.5)

    def test_bos_uri_analyze_task(self):
        """Test BOS-URI analyze_task handler."""
        result = self.planner._handle_analyze_task(
            {
                "task_description": "Test task",
                "modified_files": ["organs/D-Memory/organs/db.py"],
                "change_type": "modify",
            }
        )

        self.assertEqual(result["status"], "success")
        self.assertIn("analysis", result)
        self.assertIn("risk_score", result["analysis"])

    def test_bos_uri_analyze_task_rejects_non_list_modified_files(self):
        """Fail-close: modified_files contract must be a list of paths."""
        result = self.planner._handle_analyze_task(
            {
                "task_description": "Test task",
                "modified_files": "organs/D-Memory/organs/db.py",
                "change_type": "modify",
            }
        )
        self.assertEqual(result["status"], "error")

    def test_bos_uri_suggest_agents(self):
        """Test BOS-URI suggest_agents handler."""
        # Add entities to store first
        self.store.add_entity(self.test_entities["db_connect"])

        result = self.planner._handle_suggest_agents(
            {
                "entity_ids": ["db_connect"],
                "available_agents": [
                    {"agent_id": "agent_1", "capabilities": {"code_generation": 0.8}},
                ],
            }
        )

        self.assertEqual(result["status"], "success")
        self.assertIn("suggestions", result)

    def test_bos_uri_select_tests(self):
        """Test BOS-URI select_tests handler."""
        result = self.planner._handle_select_tests(
            {
                "modified_files": ["organs/D-Memory/organs/db.py"],
                "impact_report": {"risk_score": 0.5, "suggested_tests": []},
            }
        )

        self.assertEqual(result["status"], "success")
        self.assertIn("test_files", result)

    def test_bos_uri_get_context(self):
        """Test BOS-URI get_context handler."""
        result = self.planner._handle_get_context(
            {
                "agent_id": "test_agent",
                "task_files": ["organs/D-Memory/organs/db.py"],
            }
        )

        self.assertEqual(result["status"], "success")
        self.assertIn("context", result)

    def test_bos_uri_determine_strategy(self):
        """Test BOS-URI determine_strategy handler."""
        result = self.planner._handle_determine_strategy(
            {
                "risk_score": 0.8,
                "affected_files_count": 5,
            }
        )

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["strategy"], "careful")
        self.assertTrue(result["requires_approval"])

    def test_ping(self):
        """Test health check."""
        self.assertTrue(self.planner.ping())

    def test_get_stats(self):
        """Test stats retrieval."""
        stats = self.planner.get_stats()
        self.assertIn("organ_name", stats)
        self.assertIn("organ_id", stats)
        self.assertIn("energy_consumed", stats)
        self.assertIn("impact_analyzer_ok", stats)
        self.assertIn("query_engine_ok", stats)

    def test_global_planner(self):
        """Test global planner singleton."""
        reset_global_planner()
        planner1 = get_global_planner()
        planner2 = get_global_planner()
        self.assertIs(planner1, planner2)

    def test_empty_modified_files(self):
        """Test handling of empty modified files."""
        analysis = self.planner.analyze_task(
            task_description="Test task",
            modified_files=[],
        )
        self.assertIsInstance(analysis, TaskAnalysis)
        self.assertEqual(analysis.risk_score, 0.0)

    def test_execution_strategy_boundaries(self):
        """Test execution strategy boundary conditions."""
        # Exactly at thresholds
        strategy = self.planner.determine_execution_strategy(0.3, 1)
        self.assertEqual(strategy, ExecutionStrategy.SEQUENTIAL)

        strategy = self.planner.determine_execution_strategy(0.7, 1)
        self.assertEqual(strategy, ExecutionStrategy.CAREFUL)

    def test_high_risk_analysis(self):
        """Test high-risk task analysis."""
        # Create many interconnected entities to simulate high risk
        entities = []
        for i in range(20):
            entity = Entity(
                entity_id=f"func_{i}",
                name=f"function_{i}",
                properties={"type": "function", "file": "test.py"},
                source_files=["organs/D-Memory/organs/test.py"],
            )
            entities.append(entity)
            self.store.add_entity(entity)

        # Create chain of relations
        for i in range(len(entities) - 1):
            rel = Relation(
                relation_id=f"rel_{i}",
                source_id=entities[i].entity_id,
                target_id=entities[i + 1].entity_id,
                relation_type="calls",
                confidence=1.0,
            )
            self.store.add_relation(rel)

        analysis = self.planner.analyze_task(
            task_description="Modify core function",
            modified_files=["organs/D-Memory/organs/test.py"],
            change_type="delete",  # Higher risk change type
        )

        # High risk should trigger careful or sequential strategy
        self.assertIn(
            analysis.execution_strategy,
            [ExecutionStrategy.CAREFUL.value, ExecutionStrategy.SEQUENTIAL.value],
        )


class TestExecutionStrategy(unittest.TestCase):
    """Test ExecutionStrategy enum."""

    def test_enum_values(self):
        """Test enum values."""
        self.assertEqual(ExecutionStrategy.PARALLEL.value, "parallel")
        self.assertEqual(ExecutionStrategy.SEQUENTIAL.value, "sequential")
        self.assertEqual(ExecutionStrategy.CAREFUL.value, "careful")


class TestTaskAnalysis(unittest.TestCase):
    """Test TaskAnalysis dataclass."""

    def test_default_values(self):
        """Test default values."""
        analysis = TaskAnalysis()
        self.assertEqual(analysis.risk_score, 0.0)
        self.assertEqual(analysis.affected_components, [])
        self.assertEqual(analysis.execution_strategy, ExecutionStrategy.SEQUENTIAL.value)

    def test_risk_levels(self):
        """Test risk level calculation."""
        test_cases = [
            (0.0, "MINIMAL"),
            (0.15, "MINIMAL"),
            (0.25, "LOW"),
            (0.35, "LOW"),
            (0.45, "MEDIUM"),
            (0.55, "MEDIUM"),
            (0.65, "HIGH"),
            (0.75, "HIGH"),
            (0.85, "CRITICAL"),
            (1.0, "CRITICAL"),
        ]

        for score, expected_level in test_cases:
            analysis = TaskAnalysis(risk_score=score)
            self.assertEqual(analysis._get_risk_level().upper(), expected_level)


if __name__ == "__main__":
    unittest.main()
