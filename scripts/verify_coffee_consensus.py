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
# Verify Coffee Consensus ≡ Module
# 内涵 ≝ {Verify, Coffee, Consensus}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, VerifyCoffeeConsensus)}
# 功能 ⊢ {Verify_Coffee, Coffee_Consensus, Consensus_Init}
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

    print(f"Verifying coffee consensus in {db_path}...")

    # 1. Check dosage nodes
    mod_results = fg.query(sub="Coffee_Moderate", pred="impact_on_mitochondria")
    heavy_results = fg.query(sub="Coffee_Heavy", pred="impact_on_telomeres")

    found_all = True
    if mod_results and "stabilizes" in mod_results[0]["obj"]:
        print("✅ Verified: Coffee_Moderate -> stabilizing impact found.")
    else:
        print("❌ Missing or incorrect: Coffee_Moderate impact.")
        found_all = False

    if heavy_results and "accelerates" in heavy_results[0]["obj"]:
        print("✅ Verified: Coffee_Heavy -> accelerating decay impact found.")
    else:
        print("❌ Missing or incorrect: Coffee_Heavy impact.")
        found_all = False

    # 2. Check relationship
    links = fg.query(sub="Coffee", pred="has_dosage_variant")
    if len(links) >= 2:
        print(f"✅ Verified: Root 'Coffee' has {len(links)} dosage variants linked.")
        for link in links:
            print(f"   - Linked to: {link['obj']}")
    else:
        print(f"❌ Missing: Dosage variant links (found {len(links)}).")
        found_all = False

    if found_all:
        print("Success: Consensus logic output verified in FactGraph.")
    else:
        print("Failure: Consensus verification failed.")
        sys.exit(1)

if __name__ == "__main__":
    main()
