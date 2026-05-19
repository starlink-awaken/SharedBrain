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
# Test Identity Federation Bridge ≡ Test
# 内涵 ≝ {Test, Identity, Federation, Bridge}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestIdentityFederationBridge)}
# 功能 ⊢ {Test_Identity, Identity_Federation, Federation_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---
"""Tests for IdentityFederationBridge — cross-provider identity linking."""

from pathlib import Path

import pytest

from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)
ROOT = Path(__file__).resolve().parents[4]

try:
    from organs.D_Governance.organs.identity_federation_bridge import (
        FederatedIdentity,
        IdentityFederationBridge,
    )

    _HAS_MODULE = True
except ImportError:
    _HAS_MODULE = False

pytestmark = pytest.mark.skipif(
    not _HAS_MODULE, reason="identity_federation_bridge not importable"
)


@pytest.fixture
def bridge() -> IdentityFederationBridge:
    return IdentityFederationBridge()


class TestLinkIdentity:
    def test_basic_link(self, bridge: IdentityFederationBridge) -> None:
        link = bridge.link_identity("local-1", "remote-abc", "github")
        assert isinstance(link, FederatedIdentity)
        assert link.local_id == "local-1"
        assert link.remote_id == "remote-abc"
        assert link.provider == "github"
        assert link.trust_level == 0.5

    def test_custom_trust(self, bridge: IdentityFederationBridge) -> None:
        link = bridge.link_identity("local-1", "r", "gh", trust_level=0.9)
        assert link.trust_level == 0.9

    def test_trust_clamped(self, bridge: IdentityFederationBridge) -> None:
        link = bridge.link_identity("l", "r", "p", trust_level=1.5)
        assert link.trust_level == 1.0
        link2 = bridge.link_identity("l2", "r2", "p", trust_level=-0.5)
        assert link2.trust_level == 0.0

    def test_link_replaces_existing(self, bridge: IdentityFederationBridge) -> None:
        bridge.link_identity("local-1", "old-remote", "github")
        bridge.link_identity("local-1", "new-remote", "github")
        assert bridge.resolve_remote("local-1", "github") == "new-remote"


class TestResolveLocal:
    def test_finds_local(self, bridge: IdentityFederationBridge) -> None:
        bridge.link_identity("local-1", "remote-abc", "github")
        assert bridge.resolve_local("remote-abc", "github") == "local-1"

    def test_returns_none_for_unknown(self, bridge: IdentityFederationBridge) -> None:
        assert bridge.resolve_local("nope", "github") is None


class TestResolveRemote:
    def test_finds_remote(self, bridge: IdentityFederationBridge) -> None:
        bridge.link_identity("local-1", "remote-abc", "github")
        assert bridge.resolve_remote("local-1", "github") == "remote-abc"

    def test_returns_none_for_unknown(self, bridge: IdentityFederationBridge) -> None:
        assert bridge.resolve_remote("nope", "github") is None


class TestGetLinkedIdentities:
    def test_returns_all_providers(self, bridge: IdentityFederationBridge) -> None:
        bridge.link_identity("local-1", "gh-r", "github")
        bridge.link_identity("local-1", "gl-r", "gitlab")
        links = bridge.get_linked_identities("local-1")
        assert len(links) == 2
        providers = {link.provider for link in links}
        assert providers == {"github", "gitlab"}


class TestUnlink:
    def test_removes_link(self, bridge: IdentityFederationBridge) -> None:
        bridge.link_identity("local-1", "r", "github")
        bridge.unlink("local-1", "github")
        assert bridge.resolve_remote("local-1", "github") is None

    def test_unlink_nonexistent_is_noop(self, bridge: IdentityFederationBridge) -> None:
        bridge.unlink("nope", "nope")  # no error


class TestTrustLevel:
    def test_get_trust(self, bridge: IdentityFederationBridge) -> None:
        bridge.link_identity("l", "r", "gh", trust_level=0.7)
        assert bridge.get_trust_level("l", "gh") == 0.7

    def test_unknown_returns_zero(self, bridge: IdentityFederationBridge) -> None:
        assert bridge.get_trust_level("nope", "nope") == 0.0

    def test_update_trust(self, bridge: IdentityFederationBridge) -> None:
        bridge.link_identity("l", "r", "gh", trust_level=0.5)
        bridge.update_trust("l", "gh", 0.9)
        assert bridge.get_trust_level("l", "gh") == 0.9

    def test_update_trust_clamped(self, bridge: IdentityFederationBridge) -> None:
        bridge.link_identity("l", "r", "gh")
        bridge.update_trust("l", "gh", 2.0)
        assert bridge.get_trust_level("l", "gh") == 1.0

    def test_update_unknown_raises(self, bridge: IdentityFederationBridge) -> None:
        with pytest.raises(KeyError):
            bridge.update_trust("nope", "nope", 0.5)


class TestGetProviders:
    def test_returns_unique_providers(self, bridge: IdentityFederationBridge) -> None:
        bridge.link_identity("l1", "r1", "github")
        bridge.link_identity("l2", "r2", "github")
        bridge.link_identity("l3", "r3", "gitlab")
        providers = bridge.get_providers()
        assert providers == ["github", "gitlab"]


class TestFederationStats:
    def test_stats_structure(self, bridge: IdentityFederationBridge) -> None:
        bridge.link_identity("l1", "r1", "github", trust_level=0.8)
        bridge.link_identity("l1", "r2", "gitlab", trust_level=0.6)
        bridge.link_identity("l2", "r3", "github", trust_level=1.0)
        stats = bridge.get_federation_stats()
        assert stats["total_links"] == 3
        assert stats["providers"]["github"] == 2
        assert stats["providers"]["gitlab"] == 1
        assert stats["unique_local_ids"] == 2
        assert 0.7 < stats["average_trust"] < 0.9

    def test_empty_stats(self, bridge: IdentityFederationBridge) -> None:
        stats = bridge.get_federation_stats()
        assert stats["total_links"] == 0
        assert stats["average_trust"] == 0.0
