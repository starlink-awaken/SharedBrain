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
# Inject Conflicting Facts ≡ Module
# 内涵 ≝ {Inject, Conflicting, Facts}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, InjectConflictingFacts)}
# 功能 ⊢ {Inject_Conflicting, Conflicting_Facts, Facts_Init}
# =============================================================================

import importlib.util
import os
import sys
from pathlib import Path

if __package__ in {None, ""}:
    _bootstrap_path = Path(__file__).with_name("bootstrap.py")
    _bootstrap_spec = importlib.util.spec_from_file_location("scripts_bootstrap", _bootstrap_path)
    assert _bootstrap_spec is not None
    assert _bootstrap_spec.loader is not None
    _bootstrap_module = importlib.util.module_from_spec(_bootstrap_spec)
    _bootstrap_spec.loader.exec_module(_bootstrap_module)
    ensure_project_root_on_sys_path = _bootstrap_module.ensure_project_root_on_sys_path
else:
    from .bootstrap import ensure_project_root_on_sys_path


def main():
    ensure_project_root_on_sys_path()
    from organs.D_Memory.organs.fact_graph_access import (
        FactRecord,
        resolve_fact_graph_db_path,
        write_fact_records,
    )

    db_path = resolve_fact_graph_db_path()
    if not os.path.exists(db_path):
        print(f"Error: {db_path} not found.")
        sys.exit(1)

    records = [
        FactRecord(
            subject="Coffee",
            predicate="impact_on_aging",
            object="slows aging by stabilizing mitochondrial DNA",
            metadata={"source": "Journal of Longevity (2026)"},
        ),
        FactRecord(
            subject="Coffee",
            predicate="impact_on_telomeres",
            object="accelerates telomere decay in heavy consumers",
            metadata={"source": "Telomere Research Review (2026)"},
        ),
    ]
    summary = write_fact_records(records, db_path=str(db_path))
    print(f"Added Fact A: {summary.ids[0]}")
    print(f"Added Fact B: {summary.ids[1]}")

    print("Success: Conflicting knowledge 'Coffee slows aging' vs 'Coffee accelerates telomere decay' injected.")

if __name__ == "__main__":
    main()
