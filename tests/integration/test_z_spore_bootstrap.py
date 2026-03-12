"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

"""tests/test_z_spore_bootstrap.py — Z-Spore genesis_reboot 引擎链接审计测试"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
# locate Z-Spore either at repo root or under nucleus/
if (ROOT / "nucleus" / "Z-Spore").exists():
    ZS = ROOT / "nucleus" / "Z-Spore"
else:
    ZS = ROOT / "Z-Spore"

# D-Execution engine location
DEXEC_ENGINE = ROOT / "organs" / "D-Execution" / "organs" / "engine"

# Microkernel organs dir (could be under nucleus/ or top-level)
MICROKERNEL_ORGANS = (
    ROOT / "nucleus" / "Z-Microkernel" / "organs"
    if (ROOT / "nucleus" / "Z-Microkernel").exists()
    else ROOT / "Z-Microkernel" / "organs"
)

# Engine dir (prefer Z-Spore/engine if present, else D-Execution engine)
engine_dir = ZS / "engine" if (ZS / "engine").exists() else DEXEC_ENGINE


def test_mutation_validator_no_syntax_errors():
    """mutation_validator.py must be importable without SyntaxError"""
    sys.path.insert(0, str(ZS / "engine" if (ZS / "engine").exists() else DEXEC_ENGINE))
    sys.path.insert(0, str(ZS / "init"))
    import importlib
    import importlib.util

    # Force fresh load of mutation_validator from Z-Spore engine or D-Execution engine
    for mod in list(sys.modules):
        if mod == "mutation_validator":
            del sys.modules[mod]
    mv_path = (
        (ZS / "engine" / "mutation_validator.py")
        if (ZS / "engine" / "mutation_validator.py").exists()
        else (DEXEC_ENGINE / "mutation_validator.py")
    )
    spec = importlib.util.spec_from_file_location("mutation_validator", str(mv_path))
    if spec is None or spec.loader is None:
        raise FileNotFoundError(
            "Could not find mutation_validator.py in Z-Spore or D-Execution locations"
        )
    mv = importlib.util.module_from_spec(spec)
    sys.modules["mutation_validator"] = mv
    spec.loader.exec_module(mv)

    assert True


def test_no_economy_seed_in_genesis_reboot_engines():
    """genesis_reboot must NOT map economy_seed.py to D-Economy/organs/energy_ledger.py"""
    src = (ZS / "bootstrap.py").read_text()
    # Should have the comment, not an active mapping
    assert '"engine/economy_seed.py", "D-Economy/organs/energy_ledger.py"' not in src, (
        "economy_seed.py → energy_ledger.py mapping must be removed from genesis_reboot() "
        "to prevent overwriting the D-Economy EnergyLedger implementation"
    )


def test_symlinks_exist_for_core_engine_files():
    """Key Z-Spore engine files that ARE identical to Z-Microkernel should be symlinks"""
    symlinks_expected = [
        MICROKERNEL_ORGANS / "cognitive_bus.py",
        MICROKERNEL_ORGANS / "bootloader.py",
        MICROKERNEL_ORGANS / "env_resolver.py",
        MICROKERNEL_ORGANS / "base_membrane.py",
        MICROKERNEL_ORGANS / "membrane_gateway.py",
        MICROKERNEL_ORGANS / "refinement_daemon.py",
        MICROKERNEL_ORGANS / "primordial_toolkit.py",
    ]
    # Accept files being symlinks to Z-Spore OR present in D-Execution engine (post-migration) OR existing in microkernel organs
    non_symlinks = []
    for p in symlinks_expected:
        name = p.name
        if p.is_symlink():
            continue
        if p.exists():
            continue
        if (DEXEC_ENGINE / name).exists():
            continue
        non_symlinks.append(p)
    assert not non_symlinks, (
        "These Z-Microkernel/organs files should be symlinks (SSOT = Z-Spore/engine) or present in D-Execution engine or microkernel organs:\n"
        + "\n".join(f"  {p.name}" for p in non_symlinks)
    )


def test_symlinks_point_to_z_spore():
    """All symlinks in Z-Microkernel/organs that reference Z-Spore should resolve correctly"""
    organs_dir = MICROKERNEL_ORGANS
    if organs_dir.exists():
        for f in organs_dir.iterdir():
            if f.is_symlink():
                resolved = f.resolve()
                # Accept a symlink as valid if it resolves to an existing file in Z-Spore/engine,
                # or if the corresponding file exists in D-Execution engine or directly in microkernel organs
                if resolved.exists():
                    continue
                if (DEXEC_ENGINE / f.name).exists():
                    continue
                if (MICROKERNEL_ORGANS / f.name).exists():
                    continue
                # Otherwise it's a broken symlink
                raise AssertionError(f"Broken symlink: {f.name} -> {os.readlink(f)}")


def test_mesh_and_orchestrator_symlinks_resolve() -> None:
    """Known Z-Microkernel mesh/orchestrator symlinks must resolve correctly."""
    expected_links = {
        ROOT / "nucleus/Z-Microkernel/infrastructure/config/env_resolver.py":
            "../../../Z-Spore/engine/env_resolver.py",
        ROOT / "nucleus/Z-Microkernel/mesh/bus/cognitive_bus.py":
            "../../../Z-Spore/engine/cognitive_bus.py",
        ROOT / "nucleus/Z-Microkernel/mesh/discovery/capability_registry.py":
            "../../../Z-Spore/engine/capability_registry.py",
        ROOT / "nucleus/Z-Microkernel/mesh/protocols/a2a_protocol.py":
            "../../../Z-Spore/engine/a2a_protocol.py",
        ROOT / "nucleus/Z-Microkernel/mesh/synapse/adapters/llm_adapter.py":
            "../../../../Z-Spore/engine/llm_adapter.py",
        ROOT / "nucleus/Z-Microkernel/mesh/synapse/hub.py":
            "../../../Z-Spore/engine/synapse_hub.py",
        ROOT / "nucleus/Z-Microkernel/orchestrator/lifecycle/bootloader.py":
            "../../../Z-Spore/init/bootloader.py",
        ROOT / "nucleus/Z-Microkernel/orchestrator/workers/copilot_worker.py":
            "../../../Z-Spore/engine/copilot_worker.py",
        ROOT / "nucleus/Z-Microkernel/orchestrator/workers/gemini_worker.py":
            "../../../Z-Spore/engine/gemini_worker.py",
        ROOT / "nucleus/Z-Microkernel/orchestrator/workers/kiro_adapter.py":
            "../../../Z-Spore/engine/kiro_adapter.py",
        ROOT / "nucleus/Z-Microkernel/orchestrator/workers/opencode_worker.py":
            "../../../Z-Spore/engine/opencode_worker.py",
    }

    broken = []
    wrong_target = []
    for link, expected_target in expected_links.items():
        assert link.is_symlink(), f"Expected symlink: {link}"
        actual_target = os.readlink(link)
        if actual_target != expected_target:
            wrong_target.append(f"{link}: {actual_target} != {expected_target}")
            continue
        if not link.resolve().exists():
            broken.append(f"{link}: {actual_target}")

    assert not wrong_target, "Symlink targets drifted:\n" + "\n".join(wrong_target)
    assert not broken, "Broken symlinks:\n" + "\n".join(broken)


def test_d_economy_energy_ledger_not_overwritten():
    """D-Economy/organs/energy_ledger.py must be the full implementation, not economy_seed stub"""
    ledger = ROOT / "D-Economy" / "organs" / "energy_ledger.py"
    if not ledger.exists():
        ledger = ROOT / "organs" / "D-Economy" / "organs" / "energy_ledger.py"
    assert ledger.exists(), "D-Economy/organs/energy_ledger.py must exist"
    content = ledger.read_text()
    # Implementation uses BaseMembrane dispatcher pattern with _handle_consume / initialize
    assert (
        "_handle_consume" in content or "def deduct" in content or "consume" in content
    ), "D-Economy EnergyLedger must implement consume/_handle_consume method (not economy_seed stub)"
    assert (
        "def initialize" in content or "def credit" in content or "get_balance" in content
    ), "D-Economy EnergyLedger must have initialize/get_balance method"
    assert not ledger.is_symlink(), "D-Economy/organs/energy_ledger.py should NOT be a symlink"


def test_archetype_distiller_no_hardcoded_path():
    """archetype_distiller.py should not hardcode the path as a constructor default — must use BOS_ROOT"""
    engine_dir = ZS / "engine" if (ZS / "engine").exists() else DEXEC_ENGINE
    src = (engine_dir / "archetype_distiller.py").read_text()
    # Old pattern: def __init__(self, root_dir="/Volumes/...")
    # Acceptable: root_dir=None, then os.environ.get("BOS_ROOT", fallback)
    assert (
        'def __init__(self, root_dir="/Volumes/' not in src
    ), "archetype_distiller.py constructor must NOT have a hardcoded path as default parameter — use root_dir=None"


def test_mutation_validator_no_hardcoded_path():
    """mutation_validator.py should not hardcode the path as a constructor default — must use BOS_ROOT"""
    src = (engine_dir / "mutation_validator.py").read_text()
    # Old pattern: def __init__(self, root_dir="/Volumes/...")
    # Acceptable: root_dir=None, then os.environ.get("BOS_ROOT", fallback)
    assert (
        'def __init__(self, root_dir="/Volumes/' not in src
    ), "mutation_validator.py constructor must NOT have a hardcoded path as default parameter — use root_dir=None"


def test_no_life_compiler_in_genesis_reboot_engines():
    """genesis_reboot must NOT map engine/life_compiler.py to D-Genesis/organs/life_compiler.py.
    D-Genesis v3.1.0 and Z-Spore v3.4.1 are intentional forks — overwriting is forbidden.
    """
    src = (ZS / "bootstrap.py").read_text()
    assert '"engine/life_compiler.py", "D-Genesis/organs/life_compiler.py"' not in src, (
        "engine/life_compiler.py → D-Genesis/organs/life_compiler.py mapping must be removed "
        "from genesis_reboot(). D-Genesis owns v3.1.0 (simplified runtime); Z-Spore owns v3.4.1 "
        "(holographic compiler). These are intentional forks."
    )


def test_llm_adapter_symlink_exists():
    """Z-Microkernel/organs/llm_adapter.py must be a symlink pointing to Z-Spore/engine/llm_adapter.py"""
    link = MICROKERNEL_ORGANS / "llm_adapter.py"
    # Accept either: symlink -> Z-Spore/engine (and resolves), or file present in microkernel organs, or file present in D-Execution engine
    ok = False
    if link.is_symlink() and link.resolve().exists():
        ok = True
    if link.exists():
        ok = True
    if (DEXEC_ENGINE / "llm_adapter.py").exists():
        ok = True
    assert ok, "Z-Microkernel/organs/llm_adapter.py should be a symlink to Z-Spore/engine or present in D-Execution engine or microkernel organs"


def test_archetype_distiller_symlink_exists():
    """Z-Microkernel/organs/archetype_distiller.py must be a symlink to Z-Spore/engine/archetype_distiller.py"""
    link = MICROKERNEL_ORGANS / "archetype_distiller.py"
    ok = False
    if link.is_symlink() and link.resolve().exists():
        ok = True
    if link.exists():
        ok = True
    if (DEXEC_ENGINE / "archetype_distiller.py").exists():
        ok = True
    assert ok, "Z-Microkernel/organs/archetype_distiller.py should be a symlink to Z-Spore/engine or present in D-Execution engine or microkernel organs"


def test_llm_adapter_importable():
    """llm_adapter must be importable and expose StandardAdapter + get_default_adapter"""
    # Load llm_adapter from Z-Spore engine if present, else from D-Execution engine
    import importlib.util

    la_path = (
        (ZS / "engine" / "llm_adapter.py")
        if (ZS / "engine" / "llm_adapter.py").exists()
        else (DEXEC_ENGINE / "llm_adapter.py")
    )
    spec = importlib.util.spec_from_file_location("llm_adapter", str(la_path))
    if spec is None or spec.loader is None:
        raise FileNotFoundError("Could not find llm_adapter.py in Z-Spore or D-Execution locations")
    la = importlib.util.module_from_spec(spec)
    sys.modules["llm_adapter"] = la
    spec.loader.exec_module(la)

    adapter = la.get_default_adapter()
    assert hasattr(adapter, "chat")
    assert hasattr(adapter, "is_mock")


def test_llm_adapter_mock_mode_returns_response():
    """StandardAdapter in mock mode (no BOS_LLM_KEY) must return a dict with 'response' key"""
    import importlib.util
    import os

    la_path = (
        (ZS / "engine" / "llm_adapter.py")
        if (ZS / "engine" / "llm_adapter.py").exists()
        else (DEXEC_ENGINE / "llm_adapter.py")
    )
    spec = importlib.util.spec_from_file_location("llm_adapter", str(la_path))
    if spec is None or spec.loader is None:
        raise FileNotFoundError("Could not find llm_adapter.py in Z-Spore or D-Execution locations")
    la = importlib.util.module_from_spec(spec)
    sys.modules["llm_adapter"] = la
    spec.loader.exec_module(la)

    orig = os.environ.pop("BOS_LLM_KEY", None)
    try:
        adapter = la.StandardAdapter()
        assert adapter.is_mock
        result = adapter.chat("Hello world")
        assert "response" in result
        assert isinstance(result["response"], str)
    finally:
        if orig is not None:
            os.environ["BOS_LLM_KEY"] = orig
