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
# Inject Longevity Facts ≡ Module
# 内涵 ≝ {Inject, Longevity, Facts}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, InjectLongevityFacts)}
# 功能 ⊢ {Inject_Longevity, Longevity_Facts, Facts_Init}
# =============================================================================

import importlib.util
import json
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

    json_path = Path("data/deepsearch_longevity_2026.json")
    if not json_path.exists():
        print(f"Error: {json_path} not found.")
        return

    with open(json_path) as f:
        data = json.load(f)

    db_path = resolve_fact_graph_db_path()
    records = [
        FactRecord(
            subject=fact["topic"],
            predicate="is_breakthrough",
            object=fact["content"],
            metadata={"source": data["source"]},
        )
        for fact in data["facts"]
    ]
    summary = write_fact_records(records, db_path=str(db_path))

    for record, fact_id in zip(records, summary.ids, strict=False):
        print(
            f"Added fact: {record.subject} -> {record.predicate} -> {record.object} "
            f"(ID: {fact_id})"
        )

    print(f"Success: All longevity facts stored in {db_path}.")

if __name__ == "__main__":
    main()
