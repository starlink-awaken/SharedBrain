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
# Test Plugin Frontmatter ≡ Test
# 内涵 ≝ {Test, Plugin, Frontmatter}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestPluginFrontmatter)}
# 功能 ⊢ {Test_Plugin, Plugin_Frontmatter, Frontmatter_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

from pathlib import Path


def test_plugin_facade_files_have_frontmatter() -> None:
    targets = [
        Path("organs/D-Execution/organs/plugin_base.py"),
        Path("organs/D-Execution/organs/plugin_registry.py"),
    ]

    missing: list[str] = []
    for path in targets:
        text = path.read_text(encoding="utf-8", errors="replace")
        if "---" not in text[:500]:
            missing.append(path.as_posix())

    assert missing == [], f"plugin facade files missing frontmatter: {missing}"
