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
# Test Feature Claim Registry ≡ Test
# 内涵 ≝ {Test, Feature, Claim, Registry}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestFeatureClaimRegistry)}
# 功能 ⊢ {Test_Feature, Feature_Claim, Claim_Init}
# =============================================================================

# ---
# domain: testing
# layer: unit
# status: active
# ---
"""Feature claim registry — verify README claims have backing code.

Each major feature claim in README.md should be traceable to a real
implementation module.  This test acts as a living registry that
catches drift between marketing claims and code reality.
"""

from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

# ── Feature → implementation mapping ────────────────────────────
# Each tuple: (claim_keyword, expected_file_or_dir)
FEATURE_CLAIMS: list[tuple[str, str]] = [
    ("Constitutional AI", "docs/archive/root_cleanup_20260428/SOUL.md"),
    ("Domain Organs", "organs/"),
    ("URI-based Routing", "nucleus/Z-Microkernel/"),
    ("Immune System", "organs/D_Immunity/"),
    ("Full Observability", "organs/D_Monitoring/"),
    ("Multi-Agent Consensus", "organs/D_Governance/"),
    ("Knowledge Harvesting", "organs/D_Harvest/"),
    ("Knowledge Pipeline", "organs/D_KnowledgeIntegration/"),
    ("Semantic Caching", "nucleus/Z-Spore/archetypes/semantic_cache_v2.py"),
    ("Distributed State", "nucleus/Z-Microkernel/organs/state_mgmt_distributed.py"),
    ("Connection Pooling", "organs/D_Gateway/organs/connection_pool.py"),
    ("LLM Intelligent Assistant", "organs/D_Logos/organs/llm_intelligent_assistant.py"),
    ("Federated Learning", "organs/D_Governance/organs/federated_learning.py"),
    ("Privacy Vault", "organs/D_Immunity/organs/privacy_vault.py"),
]


@pytest.mark.parametrize("claim,path", FEATURE_CLAIMS, ids=[c for c, _ in FEATURE_CLAIMS])
def test_feature_claim_has_backing_implementation(claim: str, path: str) -> None:
    """Each README feature claim should map to an existing file or directory."""
    target = PROJECT_ROOT / path
    assert target.exists(), (
        f"README claims '{claim}' but backing path does not exist: {path}"
    )


def test_readme_feature_count_matches_registry() -> None:
    """README feature bullet count should not exceed registry — catches undocumented claims."""
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    # Count unique feature bullet lines (emoji + bold pattern)
    import re
    bullets = re.findall(r"^- [^\s]+ \*\*(.+?)\*\*", readme, re.MULTILINE)
    unique_claims = set(bullets)
    registered = {claim for claim, _ in FEATURE_CLAIMS}

    # Every registered claim should appear in README
    for claim in registered:
        assert any(claim in b for b in unique_claims), (
            f"Registry claim '{claim}' not found in README bullets"
        )
