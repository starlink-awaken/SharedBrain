from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit/bin
Summary: Guard demo entrypoints against import-time environment mutations.
Authority: bin/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Examples Env Purity ≡ Test
# 内涵 ≝ {Test, Examples, Env, Purity}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestExamplesEnvPurity)}
# 功能 ⊢ {Test_Examples, Examples_Env, Env_Purity}
# =============================================================================

import ast
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def test_worker_demo_scripts_avoid_import_time_env_mutations() -> None:
    targets = (
        "bin/examples/run_hitl_worker_demo.py",
        "bin/examples/run_e2e_synapse_swarm.py",
        "bin/examples/run_internal_llm_worker_demo.py",
        "bin/examples/run_metabolism_demo.py",
        "bin/examples/run_sensor_worker_demo.py",
    )
    offenders: dict[str, list[str]] = {}
    for relative_path in targets:
        source = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        module = ast.parse(source)
        hits: list[str] = []
        for node in module.body:
            if not isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                continue
            targets_to_check: list[ast.expr]
            if isinstance(node, ast.Assign):
                targets_to_check = list(node.targets)
            else:
                targets_to_check = [node.target]

            for target in targets_to_check:
                if (
                    isinstance(target, ast.Subscript)
                    and isinstance(target.value, ast.Attribute)
                    and target.value.attr == "environ"
                    and isinstance(target.value.value, ast.Name)
                    and target.value.value.id == "os"
                ):
                    hits.append(f"line {node.lineno}: module-scope os.environ assignment")
        if hits:
            offenders[relative_path] = hits

    assert offenders == {}, (
        "Demo worker scripts must not mutate process-global env at import time. "
        f"Found module-scope env writes in: {offenders}"
    )
