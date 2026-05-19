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
# Verify Knowledge Injection ≡ Module
# 内涵 ≝ {Verify, Knowledge, Injection}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, VerifyKnowledgeInjection)}
# 功能 ⊢ {Verify_Knowledge, Knowledge_Injection, Injection_Init}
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
        load_fact_graph,
        resolve_fact_graph_db_path,
    )

    db_path = resolve_fact_graph_db_path()
    if not os.path.exists(db_path):
        print(f"Error: {db_path} not found.")
        sys.exit(1)

    fg = load_fact_graph(db_path=str(db_path))

    topics = ["Telomeres", "Senolytics", "NMN/NAD+", "Trends"]
    found_all = True

    print(f"Verifying knowledge in {db_path}...")
    for topic in topics:
        results = fg.query(sub=topic, pred="is_breakthrough")
        if results:
            print(f"✅ Found fact for {topic}: {results[0]['obj'][:60]}...")
        else:
            print(f"❌ Missing fact for {topic}")
            found_all = False

    if found_all:
        print("Success: Physical evidence of knowledge injection verified.")
    else:
        print("Failure: One or more facts are missing.")
        sys.exit(1)

if __name__ == "__main__":
    main()
