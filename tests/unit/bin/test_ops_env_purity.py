from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit/bin
Summary: Guard ops entrypoints against import-time environment mutations.
Authority: bin/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Ops Env Purity ≡ Test
# 内涵 ≝ {Test, Ops, Env, Purity}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOpsEnvPurity)}
# 功能 ⊢ {Test_Ops, Ops_Env, Env_Purity}
# =============================================================================

import ast
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def test_ops_scripts_avoid_import_time_env_mutations() -> None:
    targets = (
        "bin/ops/run_bos.py",
        "bin/ops/start_passive_workers.py",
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
        "Ops scripts must not mutate process-global env at import time. "
        f"Found module-scope env writes in: {offenders}"
    )
