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
# Test Hot Reload State Persistence ≡ Test
# 内涵 ≝ {Test, Hot, Reload, State, Persistence}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHotReloadStatePersistence)}
# 功能 ⊢ {Test_Hot, Hot_Reload, Reload_Init}
# =============================================================================

import sys
from unittest.mock import patch

import pytest

from nucleus.Z_Microkernel.infrastructure.hot_loader import HotLoader
from nucleus.Z_Microkernel.infrastructure.instance_registry import get_instance_registry


@pytest.mark.asyncio
async def test_instance_state_persistence_during_reload(tmp_path, monkeypatch):
    """
    Verify that an instance's state is preserved when its module is reloaded.
    """
    module_dir = tmp_path / "evolve_pkg"
    module_dir.mkdir()
    module_file = module_dir / "target_mod.py"

    initial_code = """
class StatefulAgent:
    def __init__(self):
        self.counter = 0
    def increment(self):
        self.counter += 1
"""
    module_file.write_text(initial_code)
    monkeypatch.syspath_prepend(str(tmp_path))

    try:
        import evolve_pkg.target_mod as target_mod
        agent = target_mod.StatefulAgent()
        agent.increment()
        agent.increment()

        registry = get_instance_registry()
        registry.register(agent)

        updated_code = """
class StatefulAgent:
    def increment(self):
        self.counter += 10
"""
        module_file.write_text(updated_code)

        loader = HotLoader()
        with patch("nucleus.Z_Microkernel.syscall.sovereign_shield.get_sovereign_shield") as mock_shield:
            mock_shield.return_value.verify_code_integrity.return_value = True
            await loader.safe_reload("evolve_pkg.target_mod")

            assert agent.counter == 2
            agent.increment()
            assert agent.counter == 12

    finally:
        if "evolve_pkg.target_mod" in sys.modules:
            del sys.modules["evolve_pkg.target_mod"]

@pytest.mark.asyncio
async def test_hot_loader_security_violation(tmp_path, monkeypatch):
    """Verify that unsafe code is blocked."""
    module_dir = tmp_path / "unsafe_pkg"
    module_dir.mkdir()
    module_file = module_dir / "bad_mod.py"
    module_file.write_text("class Bad: pass")

    monkeypatch.syspath_prepend(str(tmp_path))
    try:
        loader = HotLoader()
        with patch("nucleus.Z_Microkernel.syscall.sovereign_shield.get_sovereign_shield") as mock_shield:
            mock_shield.return_value.verify_code_integrity.return_value = False # Block!

            import unsafe_pkg.bad_mod as bad_mod  # noqa: F401 — side-effect: puts module in sys.modules
            res = await loader.safe_reload("unsafe_pkg.bad_mod")
            assert res is None
            assert loader.get_security_violations().get("unsafe_pkg.bad_mod", 0) == 1
    finally:
        if "unsafe_pkg.bad_mod" in sys.modules:
            del sys.modules["unsafe_pkg.bad_mod"]

@pytest.mark.asyncio
async def test_hot_loader_rollback_on_syntax_error(tmp_path, monkeypatch):
    """Verify that syntax errors trigger a rollback to the old module."""
    module_dir = tmp_path / "syntax_pkg"
    module_dir.mkdir()
    module_file = module_dir / "syntax_mod.py"
    module_file.write_text("class Old: version = 1")

    monkeypatch.syspath_prepend(str(tmp_path))
    try:
        import syntax_pkg.syntax_mod as syntax_mod  # noqa: F401 — side-effect: puts module in sys.modules
        loader = HotLoader()

        module_file.write_text("class New: version = 2\nINVALID SYNTAX !!!")

        res = await loader.safe_reload("syntax_pkg.syntax_mod")
        assert res is None
        assert sys.modules["syntax_pkg.syntax_mod"].Old.version == 1
    finally:
        if "syntax_pkg.syntax_mod" in sys.modules:
            del sys.modules["syntax_pkg.syntax_mod"]

def test_hot_loader_getters():
    """Verify registry getters."""
    loader = HotLoader()
    assert isinstance(loader.get_all_generations(), dict)
    assert isinstance(loader.get_patch_counts(), dict)
    assert isinstance(loader.get_security_violations(), dict)
