# ---
# domain: bin
# layer: test
# status: active
# ---
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from bin.devtools.circular_dep_detector import DependencyGraph

PROJECT_ROOT = Path(__file__).resolve().parents[3]
PYTHON = sys.executable


def test_dependency_graph_detects_simple_cycle(tmp_path: Path) -> None:
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "__init__.py").write_text("", encoding="utf-8")
    (tmp_path / "pkg" / "a.py").write_text("import pkg.b\n", encoding="utf-8")
    (tmp_path / "pkg" / "b.py").write_text("import pkg.a\n", encoding="utf-8")
    (tmp_path / "pkg" / "broken.py").write_text("def nope(:\n", encoding="utf-8")

    graph = DependencyGraph(tmp_path)
    graph.build_graph()

    cycles = graph.find_cycles()

    assert any(cycle == ["pkg.a", "pkg.b", "pkg.a"] for cycle in cycles)


def test_circular_dep_detector_help_exits_zero() -> None:
    script = PROJECT_ROOT / "bin" / "devtools" / "circular_dep_detector.py"

    result = subprocess.run(
        [PYTHON, str(script), "--help"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0
    combined = result.stdout + result.stderr
    assert "circular" in combined.lower()
    assert "dependenc" in combined.lower()
