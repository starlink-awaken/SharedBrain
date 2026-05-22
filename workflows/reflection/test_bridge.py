# ---
# domain: workflows
# layer: tool
# status: active
# ---
"""Tests for workflows.reflection.bridge."""

from __future__ import annotations

import importlib
import json
import sqlite3
import sys
import types
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

if "sentence_transformers" not in sys.modules:
    sentence_transformers = types.ModuleType("sentence_transformers")
    sentence_transformers.SentenceTransformer = object
    sys.modules["sentence_transformers"] = sentence_transformers


class TestRecordRetrospective:
    """record_retrospective returns bool and handles None / explicit input."""

    def setup_method(self) -> None:
        self.module = importlib.import_module("workflows.reflection.bridge")

    def test_with_explicit_data(self) -> None:
        result = self.module.record_retrospective(
            {"goal": "test", "results": {"ingest": True, "council": True}}
        )
        assert isinstance(result, bool)

    def test_with_last_result_file(self, tmp_path: Path, monkeypatch) -> None:
        result_data = {
            "goal": "test_goal",
            "results": {"step_a": True, "step_b": False},
            "all_passed": False,
        }
        monkeypatch.setattr(self.module, "REPORT_DIR", tmp_path)
        (tmp_path / "last_result.json").write_text(
            json.dumps(result_data), encoding="utf-8"
        )
        result = self.module.record_retrospective()
        assert isinstance(result, bool)

    def test_returns_true_on_success(self) -> None:
        result = self.module.record_retrospective({"results": {"a": True}})
        assert result is True

    def test_delegates_retrospective_persistence_to_governance_seam(
        self, tmp_path: Path, monkeypatch
    ) -> None:
        captured: dict[str, object] = {}

        def fake_record_reflection_retrospective(
            *,
            iteration_id: str,
            what_worked: list[str],
            what_failed: list[str],
            lessons: list[str],
            recommendations: list[str],
            fallback_dir: Path,
        ) -> bool:
            captured.update(
                {
                    "iteration_id": iteration_id,
                    "what_worked": what_worked,
                    "what_failed": what_failed,
                    "lessons": lessons,
                    "recommendations": recommendations,
                    "fallback_dir": fallback_dir,
                }
            )
            return True

        monkeypatch.setattr(self.module, "_HAS_RETRO", True)
        monkeypatch.setattr(self.module, "REPORT_DIR", tmp_path)
        monkeypatch.setattr(
            self.module,
            "record_reflection_retrospective",
            fake_record_reflection_retrospective,
            raising=False,
        )

        result = self.module.record_retrospective(
            {"goal": "retro_goal", "results": {"ingest": True, "reflect": False}}
        )

        assert result is True
        assert captured == {
            "iteration_id": "retro_goal",
            "what_worked": ["ingest"],
            "what_failed": ["reflect"],
            "lessons": [],
            "recommendations": [],
            "fallback_dir": tmp_path,
        }


class TestExtractLessons:
    """extract_lessons only produces entries for failed steps."""

    def setup_method(self) -> None:
        self.module = importlib.import_module("workflows.reflection.bridge")

    def test_extracts_failed_steps_only(self) -> None:
        pipeline_result = {
            "results": {"ingest": True, "council": False, "analyze": True}
        }
        lessons = self.module.extract_lessons(pipeline_result)
        assert len(lessons) == 1
        assert lessons[0]["source"] == "council"

    def test_lesson_structure(self) -> None:
        lessons = self.module.extract_lessons({"results": {"a": False}})
        lesson = lessons[0]
        assert "source" in lesson
        assert "lesson" in lesson
        assert "severity" in lesson
        assert "timestamp" in lesson

    def test_no_failed_steps_returns_empty(self) -> None:
        lessons = self.module.extract_lessons({"results": {"a": True, "b": True}})
        assert len(lessons) == 0

    def test_empty_results(self) -> None:
        lessons = self.module.extract_lessons({"results": {}})
        assert len(lessons) == 0


class TestDetectPatterns:
    """detect_patterns returns a list (possibly empty) from the fact graph."""

    def setup_method(self) -> None:
        self.module = importlib.import_module("workflows.reflection.bridge")

    def test_returns_list_from_sql_fallback(self, tmp_path: Path, monkeypatch) -> None:
        """Create a temp SQLite DB with duplicate subs and verify patterns."""
        db_path = tmp_path / "test_fact_graph.db"
        conn = sqlite3.connect(str(db_path))
        conn.execute(
            """
            CREATE TABLE fact_triples (
                id TEXT PRIMARY KEY,
                sub TEXT NOT NULL,
                pred TEXT NOT NULL,
                obj TEXT NOT NULL
            )
            """
        )
        # Two triples with the same sub to trigger HAVING cnt > 1
        conn.execute("INSERT INTO fact_triples VALUES ('1', 'entity_a', 'is', 'thing1')")
        conn.execute("INSERT INTO fact_triples VALUES ('2', 'entity_a', 'has', 'thing2')")
        conn.commit()
        conn.close()

        monkeypatch.setattr(self.module, "_fact_graph_db_path", lambda: str(db_path))
        patterns = self.module.detect_patterns()
        assert isinstance(patterns, list)
        assert len(patterns) >= 1
        assert patterns[0]["pattern_type"] == "co_occurrence"
        assert patterns[0]["frequency"] >= 2

    def test_returns_list_when_db_has_no_duplicates(self) -> None:
        patterns = self.module.detect_patterns()
        assert isinstance(patterns, list)

    def test_delegates_pattern_fallback_policy_to_memory_seam(
        self, monkeypatch
    ) -> None:
        sentinel = [{"pattern_type": "delegated"}]
        captured: dict[str, object] = {}

        def fake_find_patterns_with_fallback(
            *,
            db_path: str,
            min_frequency: int,
            primary_lookup,
        ) -> list[dict[str, object]]:
            captured.update(
                {
                    "db_path": db_path,
                    "min_frequency": min_frequency,
                    "primary_lookup": primary_lookup,
                }
            )
            return sentinel

        monkeypatch.setattr(self.module, "_HAS_PATTERN", False)
        monkeypatch.setattr(
            self.module, "_fact_graph_db_path", lambda: "memory/fact_graph.db"
        )
        monkeypatch.setattr(
            self.module,
            "find_patterns_with_fallback",
            fake_find_patterns_with_fallback,
            raising=False,
        )

        patterns = self.module.detect_patterns()

        assert patterns == sentinel
        assert captured == {
            "db_path": "memory/fact_graph.db",
            "min_frequency": 2,
            "primary_lookup": None,
        }

    def test_owner_seam_runs_pattern_extractor_when_fact_graph_query_is_async(
        self, monkeypatch
    ) -> None:
        captured: dict[str, object] = {}

        class FakeFactGraph:
            def __init__(self, db_path: str) -> None:
                captured["db_path"] = db_path

            async def federated_query(self, params: dict[str, object]) -> dict[str, object]:
                return {"status": "success", "results": []}

        class FakePattern:
            pattern_type = "FREQUENT"
            facts = [("subject-1", "related_to", "object-1")]
            frequency = 2
            confidence = 0.9

        class FakeExtractor:
            def __init__(self, fact_graph, min_frequency: int) -> None:
                captured["extractor_fact_graph"] = fact_graph
                captured["min_frequency"] = min_frequency

            async def extract_patterns(self) -> list[FakePattern]:
                captured["extract_patterns_called"] = True
                return [FakePattern()]

        monkeypatch.setattr(self.module, "PatternExtractor", FakeExtractor)
        monkeypatch.setattr(
            "organs.D_Memory.organs.fact_graph.FactGraph",
            FakeFactGraph,
        )

        patterns = self.module._extract_patterns_with_owner_seam("memory/fact_graph.db")

        assert patterns == [
            {
                "pattern_type": "FREQUENT",
                "entities": ["('subject-1', 'related_to', 'object-1')"],
                "frequency": 2,
                "confidence": 0.9,
            }
        ]
        assert captured["db_path"] == "memory/fact_graph.db"
        assert captured["min_frequency"] == 2
        assert captured["extract_patterns_called"] is True


class TestRunReflect:
    """run_reflect orchestrates the full cycle and always returns True."""

    def setup_method(self) -> None:
        self.module = importlib.import_module("workflows.reflection.bridge")

    def test_returns_true_with_empty_goal(self, monkeypatch) -> None:
        import tempfile

        tmp = Path(tempfile.mkdtemp())
        monkeypatch.setattr(self.module, "REPORT_DIR", tmp)
        (tmp / "last_result.json").write_text(
            json.dumps({"goal": "test", "results": {"a": True, "b": False}}),
            encoding="utf-8",
        )
        result = self.module.run_reflect(goal="")
        assert result is True

    def test_returns_true_without_last_result(self, monkeypatch) -> None:
        import tempfile

        tmp = Path(tempfile.mkdtemp())
        monkeypatch.setattr(self.module, "REPORT_DIR", tmp)
        result = self.module.run_reflect(goal="test")
        assert result is True


class TestDegradedMode:
    """All functions must work when organs imports are unavailable."""

    def setup_method(self) -> None:
        self.module = importlib.import_module("workflows.reflection.bridge")

    def test_record_retrospective_fallback(self, tmp_path: Path, monkeypatch) -> None:
        def fake_record_reflection_retrospective(**kwargs) -> bool:
            fallback_path = kwargs["fallback_dir"] / "retrospective_fallback.json"
            fallback_path.write_text("{}", encoding="utf-8")
            return True

        monkeypatch.setattr(self.module, "_HAS_RETRO", False)
        monkeypatch.setattr(self.module, "REPORT_DIR", tmp_path)
        monkeypatch.setattr(
            self.module,
            "record_reflection_retrospective",
            fake_record_reflection_retrospective,
            raising=False,
        )
        result = self.module.record_retrospective({"goal": "t", "results": {"a": True}})
        assert isinstance(result, bool)
        fallback_path = tmp_path / "retrospective_fallback.json"
        assert fallback_path.exists()

    def test_extract_lessons_degraded(self, monkeypatch) -> None:
        monkeypatch.setattr(self.module, "_HAS_LESSON_CACHE", False)
        lessons = self.module.extract_lessons(
            {"results": {"a": False, "b": True, "c": False}}
        )
        assert len(lessons) == 2
        assert lessons[0]["source"] == "a"
        assert lessons[1]["source"] == "c"

    def test_detect_patterns_degraded(self, monkeypatch) -> None:
        monkeypatch.setattr(self.module, "_HAS_PATTERN", False)
        patterns = self.module.detect_patterns()
        assert isinstance(patterns, list)

    def test_everything_degraded(self, tmp_path: Path, monkeypatch) -> None:
        """All three _HAS_* flags off — every function must still work."""
        monkeypatch.setattr(self.module, "_HAS_RETRO", False)
        monkeypatch.setattr(self.module, "_HAS_LESSON_CACHE", False)
        monkeypatch.setattr(self.module, "_HAS_PATTERN", False)
        monkeypatch.setattr(self.module, "REPORT_DIR", tmp_path)

        assert self.module.record_retrospective({"results": {"a": True}}) is True
        lessons = self.module.extract_lessons({"results": {"x": False}})
        assert len(lessons) == 1
        assert lessons[0]["source"] == "x"

        assert isinstance(self.module.detect_patterns(), list)
