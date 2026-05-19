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
# Test Nucleus Interfaces Frontmatter ≡ Test
# 内涵 ≝ {Test, Nucleus, Interfaces, Frontmatter}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestNucleusInterfacesFrontmatter)}
# 功能 ⊢ {Test_Nucleus, Nucleus_Interfaces, Interfaces_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

from pathlib import Path


def test_nucleus_interfaces_files_have_frontmatter() -> None:
    interfaces_dir = Path("nucleus/interfaces")
    missing: list[str] = []

    for path in sorted(interfaces_dir.glob("*.py")):
        if path.name == "__init__.py":
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "---" not in text[:500]:
            missing.append(path.name)

    assert missing == [], f"nucleus/interfaces missing frontmatter: {missing}"
