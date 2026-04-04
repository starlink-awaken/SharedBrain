# ---
# domain: tests
# layer: unit
# status: active
# ---
from __future__ import annotations

import ast
from pathlib import Path

from bin.devtools.governance.architecture_compliance import DependencyAnalyzer

ROOT = Path(__file__).resolve().parents[3]


def test_dependency_analyzer_reports_syntax_errors_without_crashing(tmp_path: Path) -> None:
    """Invalid Python files should become explicit violations instead of crashing CI."""
    broken_file = tmp_path / "demos" / "broken_demo.py"
    broken_file.parent.mkdir(parents=True)
    broken_file.write_text("def broken(\n", encoding="utf-8")

    analyzer = DependencyAnalyzer(str(tmp_path))

    analyzer.analyze_directory(tmp_path)
    violations = analyzer.check_layer_dependencies()

    assert any(
        violation.rule_id == "ARCH-000"
        and violation.file == "demos/broken_demo.py"
        and violation.line == 1
        for violation in violations
    ), "syntax errors should be reported as explicit architecture violations"


def test_optional_architecture_seams_avoid_static_organs_imports() -> None:
    """Microkernel compatibility seams should not use static L3->L4 imports."""
    seam_paths = [
        ROOT / "nucleus/Z-Microkernel/gateways/uri_router.py",
        ROOT / "nucleus/Z-Microkernel/organs/meta_protocol/service.py",
        ROOT / "nucleus/Z-Microkernel/organs/meta_protocol/operations/op6_self_evolution.py",
    ]

    offenders: list[str] = []
    for path in seam_paths:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("organs."):
                offenders.append(f"{path.relative_to(ROOT)} -> from {node.module} import ...")
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.startswith("organs."):
                        offenders.append(f"{path.relative_to(ROOT)} -> import {alias.name}")

    assert offenders == [], "static cross-layer organs imports remain:\n" + "\n".join(offenders)


def test_dependency_analyzer_uses_canonical_paths_for_symlinked_modules(tmp_path: Path) -> None:
    """Symlinked compatibility paths should be analyzed via their canonical source path."""
    canonical_file = tmp_path / "organs" / "D_Execution" / "organs" / "engine" / "worker.py"
    canonical_file.parent.mkdir(parents=True)
    canonical_file.write_text(
        "from organs.D_Execution.organs.engine.knowledge_enhancement_mixin import KnowledgeEnhancementMixin\n",
        encoding="utf-8",
    )

    symlink_path = tmp_path / "nucleus" / "Z-Microkernel" / "orchestrator" / "workers" / "worker.py"
    symlink_path.parent.mkdir(parents=True)
    symlink_path.symlink_to(canonical_file)

    analyzer = DependencyAnalyzer(str(tmp_path))

    import_map = analyzer.analyze_directory(tmp_path)
    violations = analyzer.check_layer_dependencies()

    assert "organs/D_Execution/organs/engine/worker.py" in import_map
    assert "nucleus/Z-Microkernel/orchestrator/workers/worker.py" not in import_map
    assert violations == []
