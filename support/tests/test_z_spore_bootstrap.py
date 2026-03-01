"""tests/test_z_spore_bootstrap.py — Z-Spore genesis_reboot 引擎链接审计测试"""
import sys
import os
from pathlib import Path
import pytest

ROOT = Path(__file__).parent.parent


def test_mutation_validator_no_syntax_errors():
    """mutation_validator.py must be importable without SyntaxError"""
    sys.path.insert(0, str(ROOT / "Z-Spore" / "engine"))
    sys.path.insert(0, str(ROOT / "Z-Spore" / "init"))
    import importlib
    # Force fresh load
    for mod in list(sys.modules):
        if mod == "mutation_validator":
            del sys.modules[mod]
    import mutation_validator  # noqa: F401
    assert True


def test_no_economy_seed_in_genesis_reboot_engines():
    """genesis_reboot must NOT map economy_seed.py to D-Economy/organs/energy_ledger.py"""
    src = (ROOT / "Z-Spore" / "bootstrap.py").read_text()
    # Should have the comment, not an active mapping
    assert '"engine/economy_seed.py", "D-Economy/organs/energy_ledger.py"' not in src, (
        "economy_seed.py → energy_ledger.py mapping must be removed from genesis_reboot() "
        "to prevent overwriting the D-Economy EnergyLedger implementation"
    )


def test_symlinks_exist_for_core_engine_files():
    """Key Z-Spore engine files that ARE identical to Z-Microkernel should be symlinks"""
    symlinks_expected = [
        ROOT / "Z-Microkernel" / "organs" / "cognitive_bus.py",
        ROOT / "Z-Microkernel" / "organs" / "bootloader.py",
        ROOT / "Z-Microkernel" / "organs" / "env_resolver.py",
        ROOT / "Z-Microkernel" / "organs" / "base_membrane.py",
        ROOT / "Z-Microkernel" / "organs" / "membrane_gateway.py",
        ROOT / "Z-Microkernel" / "organs" / "refinement_daemon.py",
        ROOT / "Z-Microkernel" / "organs" / "primordial_toolkit.py",
    ]
    non_symlinks = [p for p in symlinks_expected if not p.is_symlink()]
    assert not non_symlinks, (
        f"These Z-Microkernel/organs files should be symlinks (SSOT = Z-Spore/engine):\n"
        + "\n".join(f"  {p.name}" for p in non_symlinks)
    )


def test_symlinks_point_to_z_spore():
    """All symlinks in Z-Microkernel/organs that reference Z-Spore should resolve correctly"""
    organs_dir = ROOT / "Z-Microkernel" / "organs"
    for f in organs_dir.iterdir():
        if f.is_symlink():
            resolved = f.resolve()
            assert resolved.exists(), f"Broken symlink: {f.name} -> {os.readlink(f)}"


def test_d_economy_energy_ledger_not_overwritten():
    """D-Economy/organs/energy_ledger.py must be the full implementation, not economy_seed stub"""
    ledger = ROOT / "D-Economy" / "organs" / "energy_ledger.py"
    assert ledger.exists(), "D-Economy/organs/energy_ledger.py must exist"
    content = ledger.read_text()
    # Our full implementation has these markers; economy_seed.py only has 'consume'
    assert "charge" in content, "D-Economy EnergyLedger must have charge() method (not economy_seed stub)"
    assert "apply_rebate" in content, "D-Economy EnergyLedger must have apply_rebate() method"
    assert not ledger.is_symlink(), "D-Economy/organs/energy_ledger.py should NOT be a symlink"


def test_archetype_distiller_no_hardcoded_path():
    """archetype_distiller.py should not hardcode the path as a constructor default — must use BOS_ROOT"""
    src = (ROOT / "Z-Spore" / "engine" / "archetype_distiller.py").read_text()
    # Old pattern: def __init__(self, root_dir="/Volumes/...")
    # Acceptable: root_dir=None, then os.environ.get("BOS_ROOT", fallback)
    assert 'def __init__(self, root_dir="/Volumes/' not in src, (
        "archetype_distiller.py constructor must NOT have a hardcoded path as default parameter — use root_dir=None"
    )


def test_mutation_validator_no_hardcoded_path():
    """mutation_validator.py should not hardcode the path as a constructor default — must use BOS_ROOT"""
    src = (ROOT / "Z-Spore" / "engine" / "mutation_validator.py").read_text()
    # Old pattern: def __init__(self, root_dir="/Volumes/...")
    # Acceptable: root_dir=None, then os.environ.get("BOS_ROOT", fallback)
    assert 'def __init__(self, root_dir="/Volumes/' not in src, (
        "mutation_validator.py constructor must NOT have a hardcoded path as default parameter — use root_dir=None"
    )


def test_no_life_compiler_in_genesis_reboot_engines():
    """genesis_reboot must NOT map engine/life_compiler.py to D-Genesis/organs/life_compiler.py.
    D-Genesis v3.1.0 and Z-Spore v3.4.1 are intentional forks — overwriting is forbidden.
    """
    src = (ROOT / "Z-Spore" / "bootstrap.py").read_text()
    assert '"engine/life_compiler.py", "D-Genesis/organs/life_compiler.py"' not in src, (
        "engine/life_compiler.py → D-Genesis/organs/life_compiler.py mapping must be removed "
        "from genesis_reboot(). D-Genesis owns v3.1.0 (simplified runtime); Z-Spore owns v3.4.1 "
        "(holographic compiler). These are intentional forks."
    )


def test_llm_adapter_symlink_exists():
    """Z-Microkernel/organs/llm_adapter.py must be a symlink pointing to Z-Spore/engine/llm_adapter.py"""
    link = ROOT / "Z-Microkernel" / "organs" / "llm_adapter.py"
    assert link.is_symlink(), "Z-Microkernel/organs/llm_adapter.py should be a symlink (SSOT = Z-Spore/engine)"
    assert link.resolve().exists(), f"llm_adapter.py symlink is broken: {os.readlink(link)}"


def test_archetype_distiller_symlink_exists():
    """Z-Microkernel/organs/archetype_distiller.py must be a symlink to Z-Spore/engine/archetype_distiller.py"""
    link = ROOT / "Z-Microkernel" / "organs" / "archetype_distiller.py"
    assert link.is_symlink(), "Z-Microkernel/organs/archetype_distiller.py should be a symlink (SSOT = Z-Spore/engine)"
    assert link.resolve().exists(), f"archetype_distiller.py symlink is broken: {os.readlink(link)}"


def test_llm_adapter_importable():
    """llm_adapter must be importable and expose StandardAdapter + get_default_adapter"""
    sys.path.insert(0, str(ROOT / "Z-Spore" / "engine"))
    for mod in list(sys.modules):
        if mod == "llm_adapter":
            del sys.modules[mod]
    from llm_adapter import StandardAdapter, get_default_adapter  # noqa: F401
    adapter = get_default_adapter()
    assert hasattr(adapter, "chat")
    assert hasattr(adapter, "is_mock")


def test_llm_adapter_mock_mode_returns_response():
    """StandardAdapter in mock mode (no BOS_LLM_KEY) must return a dict with 'response' key"""
    sys.path.insert(0, str(ROOT / "Z-Spore" / "engine"))
    for mod in list(sys.modules):
        if mod == "llm_adapter":
            del sys.modules[mod]
    import os
    orig = os.environ.pop("BOS_LLM_KEY", None)
    try:
        from llm_adapter import StandardAdapter
        adapter = StandardAdapter()
        assert adapter.is_mock
        result = adapter.chat("Hello world")
        assert "response" in result
        assert isinstance(result["response"], str)
    finally:
        if orig is not None:
            os.environ["BOS_LLM_KEY"] = orig
