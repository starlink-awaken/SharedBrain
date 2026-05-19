from __future__ import annotations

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
# Test Structural Merger ≡ Test
# 内涵 ≝ {Test, Structural, Merger}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestStructuralMerger)}
# 功能 ⊢ {Test_Structural, Structural_Merger, Merger_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

import json

from organs.D_Execution.organs.structural_merger import StructuralMerger


def test_merge_staging_blocks_prefix_sibling_path_traversal(tmp_path) -> None:
    master_root = tmp_path / "master"
    staging_root = tmp_path / "staging"
    escaped_root = tmp_path / "master-backup"

    master_root.mkdir()
    staging_root.mkdir()
    escaped_root.mkdir()

    escaped_file = escaped_root / "escaped.py"
    escaped_file.write_text("print('outside')\n", encoding="utf-8")

    (staging_root / ".diff_meta.json").write_text(
        json.dumps(
            {
                "task_id": "TASK-TRAVERSAL",
                "added_files": [],
                "modified_files": ["../master-backup/escaped.py"],
            }
        ),
        encoding="utf-8",
    )

    merger = StructuralMerger(master_root=master_root)

    result = merger.merge_staging(staging_root)

    assert result["status"] == "success"
    assert result["data"]["merged"] == []
    assert result["data"]["conflicts"] == [
        {
            "path": "../master-backup/escaped.py",
            "reason": "Path traversal attempt: ../master-backup/escaped.py",
        }
    ]
    assert escaped_file.read_text(encoding="utf-8") == "print('outside')\n"
