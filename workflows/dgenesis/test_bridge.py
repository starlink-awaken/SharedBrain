# ---
# domain: workflows
# layer: tool
# status: active
# ---
"""D-Genesis bridge unit tests."""
from __future__ import annotations

import importlib
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

import pytest

# Add project root to sys.path for imports
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture
def bridge():
    """Import and return the bridge module."""
    return importlib.import_module("workflows.dgenesis.bridge")


@pytest.fixture
def temp_db():
    """Create a temporary FactGraph database with sample data."""
    fd, path = tempfile.mkstemp(suffix=".db")
    conn = sqlite3.connect(path)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS fact_triples (
            id TEXT PRIMARY KEY,
            sub TEXT NOT NULL,
            pred TEXT NOT NULL,
            obj TEXT NOT NULL,
            metadata TEXT DEFAULT '{}',
            timestamp REAL DEFAULT (unixepoch('now', 'subsec')),
            importance REAL DEFAULT 1.0,
            access_count INTEGER DEFAULT 0,
            vector_clock TEXT,
            lamport_clock INTEGER DEFAULT 0,
            source_node_id TEXT
        )
    """)
    conn.commit()

    # Insert 5+ facts with varying confidence
    facts = [
        ("1", "Rust", "use_case", "系统编程", json.dumps({"source": "test", "confidence": 0.9})),
        ("2", "Rust", "use_case", "WebAssembly", json.dumps({"source": "test", "confidence": 0.6})),
        ("3", "Go", "use_case", "网络服务", json.dumps({"source": "test", "confidence": 0.85})),
        ("4", "Go", "paradigm", "并发编程", json.dumps({"source": "test", "confidence": 0.75, "council_weight": 0.8})),
        ("5", "Python", "use_case", "数据科学", json.dumps({"source": "test", "confidence": 0.95})),
        ("6", "Python", "paradigm", "多范式", json.dumps({"source": "test", "confidence": 0.5})),
        ("7", "Rust", "paradigm", "系统级编程", json.dumps({"source": "test", "confidence": 0.88})),
        ("8", "Python", "ecosystem", "科学计算", json.dumps({"source": "test", "confidence": 0.72, "council_weight": 0.9})),
    ]
    conn.executemany(
        "INSERT OR REPLACE INTO fact_triples (id, sub, pred, obj, metadata) VALUES (?,?,?,?,?)",
        facts,
    )
    conn.commit()
    conn.close()
    yield path
    Path(path).unlink()


@pytest.fixture
def temp_last_result():
    """Create a temporary planning_results/last_result.json."""
    data = {
        "goal": "test goal",
        "steps_executed": ["ingest", "council", "analyze"],
        "results": {"ingest": True, "council": True, "analyze": True},
        "all_passed": True,
        "completed_at": "2026-04-29T00:00:00+00:00",
    }
    fd, path = tempfile.mkstemp(suffix=".json")
    Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")
    yield path
    Path(path).unlink()


@pytest.fixture
def temp_genome_dir():
    """Create a temporary genome directory."""
    tmpdir = Path(tempfile.mkdtemp(suffix="_genome"))
    yield tmpdir
    import shutil
    shutil.rmtree(tmpdir, ignore_errors=True)


class TestEvaluateROI:
    """Verify evaluate_roi returns correct keys and counts."""

    def test_returns_5_keys(self, bridge, temp_db):
        original = str(bridge.DB_PATH)
        bridge.DB_PATH = Path(temp_db)
        try:
            result = bridge.evaluate_roi()
            expected_keys = {"total_facts", "high_confidence_count", "resolved_conflicts", "pattern_candidates", "message"}
            assert set(result.keys()) == expected_keys, f"Got keys: {set(result.keys())}"
            assert result["total_facts"] == 8
            assert result["high_confidence_count"] == 6  # confidence > 0.7: facts 1,3,4,5,7,8
            assert result["resolved_conflicts"] == 2  # facts 4 and 8 have council_weight
            # pattern_candidates: entities with same sub + different pred
            # Rust: use_case, paradigm -> 2
            # Go: use_case, paradigm -> 2
            # Python: use_case, paradigm, ecosystem -> 3
            assert result["pattern_candidates"] == 3
        finally:
            bridge.DB_PATH = original

    def test_missing_db_returns_zeros(self, bridge):
        original = str(bridge.DB_PATH)
        bridge.DB_PATH = Path("/tmp/nonexistent_fact_graph.db")
        try:
            result = bridge.evaluate_roi()
            assert result["total_facts"] == 0
            assert result["high_confidence_count"] == 0
            assert result["resolved_conflicts"] == 0
            assert result["pattern_candidates"] == 0
        finally:
            bridge.DB_PATH = original


class TestDistillPatterns:
    """Verify distill_pipeline_patterns returns list of dicts."""

    def test_returns_list(self, bridge, temp_db):
        original = str(bridge.DB_PATH)
        bridge.DB_PATH = Path(temp_db)
        try:
            patterns = bridge.distill_pipeline_patterns()
            assert isinstance(patterns, list)
            if patterns:
                assert "pattern_type" in patterns[0]
                assert "frequency" in patterns[0]
                assert "confidence" in patterns[0]
                assert "entities" in patterns[0]
        finally:
            bridge.DB_PATH = original

    def test_empty_db_returns_empty(self, bridge):
        fd, path = tempfile.mkstemp(suffix=".db")
        conn = sqlite3.connect(path)
        conn.execute("""
            CREATE TABLE fact_triples (
                id TEXT PRIMARY KEY, sub TEXT NOT NULL, pred TEXT NOT NULL,
                obj TEXT NOT NULL, metadata TEXT
            )
        """)
        conn.commit()
        conn.close()

        original = str(bridge.DB_PATH)
        bridge.DB_PATH = Path(path)
        try:
            patterns = bridge.distill_pipeline_patterns()
            assert patterns == []
        finally:
            bridge.DB_PATH = original
            Path(path).unlink()


class TestCommitGenome:
    """Verify commit_pattern_to_genome writes valid Python file."""

    def test_writes_genome_file(self, bridge, temp_genome_dir):
        original = str(bridge.GENOME_DIR)
        bridge.GENOME_DIR = temp_genome_dir
        try:
            patterns = [
                {"pattern_type": "entity_facts", "frequency": 3, "confidence": 0.8, "entities": ["Rust"], "predicates": ["use_case", "paradigm"]},
                {"pattern_type": "entity_facts", "frequency": 2, "confidence": 0.6, "entities": ["Python"], "predicates": ["use_case"]},
            ]
            result_path = bridge.commit_pattern_to_genome(patterns)
            written = Path(result_path)
            assert written.exists()
            assert written.suffix == ".py"
            assert "knowledge_distilled_" in written.name
            # Verify file is valid Python
            content = written.read_text(encoding="utf-8")
            assert "PATTERNS = [" in content
            assert "Rust" in content
            assert "Python" in content
            # Try compiling
            compile(content, str(written), "exec")
        finally:
            bridge.GENOME_DIR = original

    def test_empty_patterns(self, bridge, temp_genome_dir):
        original = str(bridge.GENOME_DIR)
        bridge.GENOME_DIR = temp_genome_dir
        try:
            result_path = bridge.commit_pattern_to_genome([])
            written = Path(result_path)
            assert written.exists()
            content = written.read_text(encoding="utf-8")
            assert "PATTERNS = []" in content or "PATTERNS = [\n]" in content
        finally:
            bridge.GENOME_DIR = original


class TestSuggestEvolution:
    """Verify suggest_evolution returns dict with required keys."""

    def test_has_required_keys(self, bridge, temp_db):
        original = str(bridge.DB_PATH)
        bridge.DB_PATH = Path(temp_db)
        try:
            result = bridge.suggest_evolution()
            assert isinstance(result, dict)
            assert "suggestions" in result
            assert "priority" in result
            assert "reasoning" in result
            assert "method" in result
            assert isinstance(result["suggestions"], list)
            assert result["priority"] in ("low", "medium", "high")
            assert result["method"] in ("dgenesis_organs", "local_fallback")
        finally:
            bridge.DB_PATH = original

    def test_empty_db_low_priority(self, bridge):
        fd, path = tempfile.mkstemp(suffix=".db")
        conn = sqlite3.connect(path)
        conn.execute("""
            CREATE TABLE fact_triples (
                id TEXT PRIMARY KEY, sub TEXT NOT NULL, pred TEXT NOT NULL,
                obj TEXT NOT NULL, metadata TEXT
            )
        """)
        conn.commit()
        conn.close()

        original = str(bridge.DB_PATH)
        bridge.DB_PATH = Path(path)
        try:
            result = bridge.suggest_evolution()
            assert result["priority"] == "low"
            assert "Ingest more facts" in result["suggestions"][0]
        finally:
            bridge.DB_PATH = original
            Path(path).unlink()


class TestDegradedMode:
    """Verify functions still work when _HAS_DGENESIS is forced False."""

    def test_evaluate_roi_still_works(self, bridge, temp_db):
        bridge._HAS_DGENESIS = False
        original = str(bridge.DB_PATH)
        bridge.DB_PATH = Path(temp_db)
        try:
            result = bridge.evaluate_roi()
            assert result["total_facts"] == 8
        finally:
            bridge.DB_PATH = original
            bridge._HAS_DGENESIS = True

    def test_distill_patterns_still_works(self, bridge, temp_db):
        bridge._HAS_DGENESIS = False
        original = str(bridge.DB_PATH)
        bridge.DB_PATH = Path(temp_db)
        try:
            patterns = bridge.distill_pipeline_patterns()
            assert isinstance(patterns, list)
        finally:
            bridge.DB_PATH = original
            bridge._HAS_DGENESIS = True

    def test_commit_genome_still_works(self, bridge, temp_genome_dir):
        bridge._HAS_DGENESIS = False
        original = str(bridge.GENOME_DIR)
        bridge.GENOME_DIR = temp_genome_dir
        try:
            result = bridge.commit_pattern_to_genome([{"pattern_type": "test", "frequency": 1, "confidence": 0.5, "entities": ["x"]}])
            assert Path(result).exists()
        finally:
            bridge.GENOME_DIR = original
            bridge._HAS_DGENESIS = True

    def test_suggest_evolution_still_works(self, bridge, temp_db):
        bridge._HAS_DGENESIS = False
        original = str(bridge.DB_PATH)
        bridge.DB_PATH = Path(temp_db)
        try:
            result = bridge.suggest_evolution()
            assert result["method"] == "local_fallback"
        finally:
            bridge.DB_PATH = original
            bridge._HAS_DGENESIS = True


class TestExecute:
    """Verify execute() orchestrates correctly."""

    def test_execute_returns_true(self, bridge, temp_db):
        original_db = str(bridge.DB_PATH)
        bridge.DB_PATH = Path(temp_db)
        # Use temp genome dir to avoid writing to real genome
        tmp_genome = Path(tempfile.mkdtemp(suffix="_genome"))
        original_genome = str(bridge.GENOME_DIR)
        bridge.GENOME_DIR = tmp_genome
        try:
            result = bridge.execute(goal="test", auto=True)
            assert result is True
        finally:
            bridge.DB_PATH = original_db
            bridge.GENOME_DIR = original_genome
            import shutil
            shutil.rmtree(tmp_genome, ignore_errors=True)
