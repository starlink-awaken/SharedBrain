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
# Test Hot Loader ≡ Test
# 内涵 ≝ {Test, Hot, Loader}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHotLoader)}
# 功能 ⊢ {Test_Hot, Hot_Loader, Loader_Init}
# =============================================================================

import sys

import pytest

from nucleus.Z_Microkernel.infrastructure.hot_loader import HotLoader


@pytest.fixture
def hot_loader():
    return HotLoader()

def test_validate_source_success(hot_loader):
    """Verify valid Python code passes validation."""
    valid_code = "def hello(): return 'world'"
    assert hot_loader.validate_source(valid_code) is True

def test_validate_source_syntax_error(hot_loader):
    """Verify invalid Python code fails validation."""
    invalid_code = "def hello(: return 'world'"
    with pytest.raises(SyntaxError):
        hot_loader.validate_source(invalid_code)

@pytest.mark.asyncio
async def test_safe_reload_basic(hot_loader, tmp_path, monkeypatch):
    """Verify that a module can be reloaded and its changes are reflected."""
    sys.dont_write_bytecode = True
    # Create a temporary module
    module_dir = tmp_path / "test_pkg"
    module_dir.mkdir()
    module_file = module_dir / "dynamic_mod.py"
    (module_dir / "__init__.py").write_text("")

    # Initial version
    with open(module_file, "w") as f:
        f.write("VERSION = 1\nclass Tracker: value = 1")

    # Add to import path for dynamic package discovery.
    monkeypatch.syspath_prepend(str(tmp_path))

    try:
        import test_pkg.dynamic_mod as dm
        assert dm.VERSION == 1

        # Update file
        import time
        time.sleep(0.1) # Ensure timestamp change
        with open(module_file, "w") as f:
            f.write("VERSION = 2\nclass Tracker: value = 2")

        # Reload
        reloaded_dm = await hot_loader.safe_reload("test_pkg.dynamic_mod")
        assert reloaded_dm is not None
        assert reloaded_dm.VERSION == 2
        assert dm.VERSION == 2 # Should be updated in place

    finally:
        sys.dont_write_bytecode = False
        if "test_pkg.dynamic_mod" in sys.modules:
            del sys.modules["test_pkg.dynamic_mod"]
        if "test_pkg" in sys.modules:
            del sys.modules["test_pkg"]

@pytest.mark.asyncio
async def test_safe_reload_initial_import(hot_loader, tmp_path, monkeypatch):
    """Verify that safe_reload imports a module for the first time if not in sys.modules."""
    sys.dont_write_bytecode = True
    module_dir = tmp_path / "new_pkg"
    module_dir.mkdir()
    module_file = module_dir / "new_mod.py"
    (module_dir / "__init__.py").write_text("")
    module_file.write_text("DATA = 'new'")

    monkeypatch.syspath_prepend(str(tmp_path))
    try:
        module_name = "new_pkg.new_mod"
        assert module_name not in sys.modules

        reloaded_mod = await hot_loader.safe_reload(module_name)
        assert reloaded_mod is not None
        assert reloaded_mod.DATA == 'new'
        assert module_name in sys.modules
    finally:
        sys.dont_write_bytecode = False
        if "new_pkg.new_mod" in sys.modules:
            del sys.modules["new_pkg.new_mod"]
        if "new_pkg" in sys.modules:
            del sys.modules["new_pkg"]

@pytest.mark.asyncio
async def test_safe_reload_rollback_on_failure(hot_loader, tmp_path, monkeypatch):
    """Verify that a failed reload reverts to the previous stable version."""
    sys.dont_write_bytecode = True
    module_dir = tmp_path / "rollback_pkg"
    module_dir.mkdir()
    module_file = module_dir / "stable_mod.py"
    (module_dir / "__init__.py").write_text("")

    with open(module_file, "w") as f:
        f.write("STATUS = 'stable'")

    monkeypatch.syspath_prepend(str(tmp_path))

    try:
        import rollback_pkg.stable_mod as sm
        assert sm.STATUS == 'stable'

        # Break the file
        import time
        time.sleep(0.1)
        with open(module_file, "w") as f:
            f.write("STATUS = 'broken'\nthis is a syntax error !!!")

        # Attempt reload (should fail and rollback)
        reloaded_sm = await hot_loader.safe_reload("rollback_pkg.stable_mod")
        assert reloaded_sm is None

        # Verify it still has the old status or at least didn't crash
        assert sm.STATUS == 'stable'

    finally:
        sys.dont_write_bytecode = False
        if "rollback_pkg.stable_mod" in sys.modules:
            del sys.modules["rollback_pkg.stable_mod"]
        if "rollback_pkg" in sys.modules:
            del sys.modules["rollback_pkg"]

@pytest.mark.asyncio
async def test_safe_reload_non_existent_module(hot_loader):
    """Verify that safe_reload returns None for non-existent modules."""
    result = await hot_loader.safe_reload("non_existent_module_xyz")
    assert result is None

@pytest.mark.asyncio
async def test_safe_reload_propagates_unexpected_reload_error(
    hot_loader, tmp_path, monkeypatch
):
    """Unexpected reload failures should propagate after rollback state restore."""
    import nucleus.Z_Microkernel.infrastructure.hot_loader as hot_loader_module

    class UnexpectedReloadError(Exception):
        """Sentinel error for propagation checks."""

    sys.dont_write_bytecode = True
    module_dir = tmp_path / "crash_pkg"
    module_dir.mkdir()
    module_file = module_dir / "crash_mod.py"
    (module_dir / "__init__.py").write_text("")
    module_file.write_text("STATUS = 'stable'")

    monkeypatch.syspath_prepend(str(tmp_path))

    try:
        import crash_pkg.crash_mod as crash_mod

        def raise_unexpected_reload_error(module):
            raise UnexpectedReloadError("reload boom")

        monkeypatch.setattr(
            hot_loader_module.importlib,
            "reload",
            raise_unexpected_reload_error,
        )

        with pytest.raises(UnexpectedReloadError, match="reload boom"):
            await hot_loader.safe_reload("crash_pkg.crash_mod")

        assert sys.modules["crash_pkg.crash_mod"] is crash_mod
        assert crash_mod.STATUS == "stable"
    finally:
        sys.dont_write_bytecode = False
        if "crash_pkg.crash_mod" in sys.modules:
            del sys.modules["crash_pkg.crash_mod"]
        if "crash_pkg" in sys.modules:
            del sys.modules["crash_pkg"]
