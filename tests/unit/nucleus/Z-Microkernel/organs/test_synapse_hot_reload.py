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
# Test Synapse Hot Reload ≡ Test
# 内涵 ≝ {Test, Synapse, Hot, Reload}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSynapseHotReload)}
# 功能 ⊢ {Test_Synapse, Synapse_Hot, Hot_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import pytest

from nucleus.Z_Microkernel.organs.synapse_hot_reload import (
    ReloadableModule,
    SynapseHotReload,
)


@pytest.fixture()
def manager() -> SynapseHotReload:
    return SynapseHotReload()


def _mod(mid: str = "mod-a", version: str = "1.0.0", **kw: object) -> ReloadableModule:
    return ReloadableModule(module_id=mid, version=version, path=f"/modules/{mid}", **kw)


class TestSynapseHotReload:
    def test_register_and_list(self, manager: SynapseHotReload) -> None:
        manager.register_module(_mod())
        assert len(manager.list_modules()) == 1

    def test_get_version(self, manager: SynapseHotReload) -> None:
        manager.register_module(_mod(version="2.0.0"))
        assert manager.get_version("mod-a") == "2.0.0"

    def test_get_version_missing_raises(self, manager: SynapseHotReload) -> None:
        with pytest.raises(KeyError):
            manager.get_version("nope")

    def test_reload_success(self, manager: SynapseHotReload) -> None:
        manager.register_module(_mod(version="1.0.0"))
        result = manager.reload("mod-a", "2.0.0")
        assert result.success
        assert result.old_version == "1.0.0"
        assert result.new_version == "2.0.0"
        assert manager.get_version("mod-a") == "2.0.0"

    def test_reload_unregistered(self, manager: SynapseHotReload) -> None:
        result = manager.reload("ghost", "1.0.0")
        assert not result.success
        assert result.error is not None

    def test_reload_with_config(self, manager: SynapseHotReload) -> None:
        manager.register_module(_mod(config={"key": "old"}))
        manager.reload("mod-a", "2.0.0", new_config={"key": "new"})
        mod = manager.list_modules()[0]
        assert mod.config == {"key": "new"}

    def test_rollback(self, manager: SynapseHotReload) -> None:
        manager.register_module(_mod(version="1.0.0"))
        manager.reload("mod-a", "2.0.0")
        result = manager.rollback("mod-a")
        assert result.success
        assert result.new_version == "1.0.0"
        assert manager.get_version("mod-a") == "1.0.0"

    def test_rollback_no_history(self, manager: SynapseHotReload) -> None:
        manager.register_module(_mod())
        result = manager.rollback("mod-a")
        assert not result.success

    def test_rollback_unregistered(self, manager: SynapseHotReload) -> None:
        result = manager.rollback("ghost")
        assert not result.success

    def test_history_tracks_actions(self, manager: SynapseHotReload) -> None:
        manager.register_module(_mod(version="1.0.0"))
        manager.reload("mod-a", "2.0.0")
        manager.rollback("mod-a")
        history = manager.get_history("mod-a")
        assert len(history) == 3
        assert history[0]["action"] == "register"
        assert history[1]["action"] == "reload"
        assert history[2]["action"] == "rollback"

    def test_is_healthy(self, manager: SynapseHotReload) -> None:
        assert not manager.is_healthy("mod-a")
        manager.register_module(_mod())
        assert manager.is_healthy("mod-a")
