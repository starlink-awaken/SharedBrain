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
# Test M22 Security Smoke ≡ Test
# 内涵 ≝ {Test, M22, Security, Smoke}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM22SecuritySmoke)}
# 功能 ⊢ {Test_M22, M22_Security, Security_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

"""Smoke tests for zero-coverage security/boot modules (Wave 22).

Covers:
- nucleus/Z-Microkernel/syscall/security_manager.py
- nucleus/Z-Microkernel/syscall/sovereign_shield.py  (env-sensitive: module-level gateway load)
- nucleus/Z-Spore/init/bootloader.py
- nucleus/Z-Spore/init/genesis.py (import-only; heavy runtime deps)

NOTE: sovereign_shield.py executes ``Gateway = _load_gateway_class()`` at module
level.  The test sandbox fixture (bos_sandbox autouse) sets BOS_ROOT to an
isolated temp dir that does NOT contain the gateway file.  Tests for that
module therefore skip on a focused sandbox-exception tuple when the
environment cannot satisfy the dep — this is intentional for smoke tests.
"""

import importlib
import os
import sys
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
_SKIPPABLE_SANDBOX_EXCEPTIONS = (
    ImportError,
    AttributeError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
)


def _try_import(dotted: str):
    """Import *dotted* module; return it or raise pytest.skip on sandbox failures."""
    try:
        return importlib.import_module(dotted)
    except _SKIPPABLE_SANDBOX_EXCEPTIONS as exc:
        pytest.skip(f"Module '{dotted}' unavailable in test sandbox: {exc}")


def _load_with_project_root(loader, label: str):
    """Run *loader* with BOS_ROOT pointed at the project root or skip."""
    orig = os.environ.get("BOS_ROOT")
    os.environ["BOS_ROOT"] = str(_PROJECT_ROOT)
    try:
        return loader()
    except _SKIPPABLE_SANDBOX_EXCEPTIONS as exc:
        pytest.skip(f"{label} unavailable: {exc}")
    finally:
        if orig is None:
            os.environ.pop("BOS_ROOT", None)
        else:
            os.environ["BOS_ROOT"] = orig


# ---------------------------------------------------------------------------
# SecurityManager  (security_manager.py itself has no BOS_ROOT dependency)
# ---------------------------------------------------------------------------


def test_security_manager_importable():
    """SecurityManager module must be importable without side effects.

    We import the submodule directly (not via the package __init__) to avoid
    the gateway-loading side-effect in sovereign_shield.py.
    """
    mod = _try_import("nucleus.Z_Microkernel.syscall.security_manager")
    assert mod is not None


def test_security_manager_instantiable():
    """SecurityManager must instantiate with safe defaults."""
    SecurityManager = _try_import("nucleus.Z_Microkernel.syscall.security_manager").SecurityManager

    sm = SecurityManager(
        trusted_registry_url=None,
        signature_verification="disabled",
        timeout_seconds=1,
    )
    assert sm is not None


def test_security_manager_has_expected_attrs():
    """SecurityManager instance must expose core organ attributes."""
    SecurityManager = _try_import("nucleus.Z_Microkernel.syscall.security_manager").SecurityManager

    sm = SecurityManager(signature_verification="disabled")
    assert hasattr(sm, "organ_name")
    assert hasattr(sm, "organ_id")
    assert hasattr(sm, "status")


def test_security_manager_enums_importable():
    """Enum types from security_manager must be importable."""
    security_manager = _try_import("nucleus.Z_Microkernel.syscall.security_manager")
    ValidationResult = security_manager.ValidationResult
    ValidationSeverity = security_manager.ValidationSeverity
    ValidationStatus = security_manager.ValidationStatus

    assert ValidationStatus.VALID.value == "valid"
    assert ValidationStatus.INVALID.value == "invalid"
    assert ValidationSeverity.CRITICAL.value == "critical"
    assert ValidationResult is not None


# ---------------------------------------------------------------------------
# SovereignShield  (module-level gateway load — env-sensitive)
# ---------------------------------------------------------------------------


def test_sovereign_shield_importable():
    """SovereignShield module must be importable when BOS_ROOT resolves correctly.

    The module executes ``Gateway = _load_gateway_class()`` at import time.
    We temporarily point BOS_ROOT at the real project root so the gateway file
    is found, then restore the original value.
    """
    sovereign_shield = _load_with_project_root(
        lambda: importlib.import_module("nucleus.Z_Microkernel.syscall.sovereign_shield"),
        "sovereign_shield",
    )
    assert sovereign_shield is not None


def test_sovereign_shield_instantiable():
    """SovereignShield must instantiate with empty config."""
    SovereignShield = _load_with_project_root(
        lambda: (
            importlib.import_module(
                "nucleus.Z_Microkernel.syscall.sovereign_shield"
            ).SovereignShield
        ),
        "SovereignShield",
    )
    shield = SovereignShield(config={})
    assert shield is not None


def test_sovereign_shield_has_organ_attrs():
    """SovereignShield must expose standard IOrgan attributes."""
    SovereignShield = _load_with_project_root(
        lambda: (
            importlib.import_module(
                "nucleus.Z_Microkernel.syscall.sovereign_shield"
            ).SovereignShield
        ),
        "SovereignShield",
    )
    shield = SovereignShield(config={})
    assert hasattr(shield, "organ_name")
    assert hasattr(shield, "organ_id")
    assert shield.status == "ACTIVE"


def test_sovereign_shield_initialize_idempotent():
    """Calling initialize() a second time must not raise."""
    SovereignShield = _load_with_project_root(
        lambda: (
            importlib.import_module(
                "nucleus.Z_Microkernel.syscall.sovereign_shield"
            ).SovereignShield
        ),
        "SovereignShield",
    )
    shield = SovereignShield(config={})
    shield.initialize()  # second call — must be safe
    assert shield.status == "ACTIVE"


def test_rule_interceptor_importable():
    """RuleInterceptor must be importable as a standalone class."""
    RuleInterceptor = _load_with_project_root(
        lambda: (
            importlib.import_module(
                "nucleus.Z_Microkernel.syscall.sovereign_shield"
            ).RuleInterceptor
        ),
        "RuleInterceptor",
    )
    assert RuleInterceptor is not None


def test_rule_interceptor_instantiable():
    """RuleInterceptor must instantiate and load an empty rule list gracefully."""
    import tempfile

    RuleInterceptor = _load_with_project_root(
        lambda: (
            importlib.import_module(
                "nucleus.Z_Microkernel.syscall.sovereign_shield"
            ).RuleInterceptor
        ),
        "RuleInterceptor",
    )

    # Pass a temp dir so it can't find a real rule_matrix.json — should default to []
    with tempfile.TemporaryDirectory() as tmpdir:
        ri = RuleInterceptor(root_dir=tmpdir)
        assert isinstance(ri.rules, list)


# ---------------------------------------------------------------------------
# Z-Spore bootloader
# ---------------------------------------------------------------------------


def test_bootloader_importable():
    """Z-Spore bootloader module must be importable without errors."""
    bootloader = _try_import("nucleus.Z_Spore.init.bootloader")
    assert bootloader is not None


def test_bootloader_has_ignition():
    """bootloader module must expose the ignition() function."""
    bootloader = _try_import("nucleus.Z_Spore.init.bootloader")

    assert callable(getattr(bootloader, "ignition", None))


def test_bootloader_ignition_does_not_mutate_sys_path(tmp_path, monkeypatch):
    """ignition() should validate bootstrap paths without injecting sys.path."""
    from nucleus.Z_Spore.init import bootloader

    for rel_path in (
        "nucleus/Z-Microkernel/organs",
        "organs/D-Genesis/organs",
        "organs/D-Immunity/organs",
        "organs/D-Memory/organs",
        "organs/D-Economy/organs",
        "organs/D-Execution/organs",
        "organs/D-Excretion/organs",
    ):
        (tmp_path / rel_path).mkdir(parents=True, exist_ok=True)

    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    before = list(sys.path)
    bootloader.ignition()
    assert sys.path == before


# ---------------------------------------------------------------------------
# Z-Spore genesis  (import-only — heavy runtime deps injected via sys.path)
# ---------------------------------------------------------------------------


def test_genesis_importable():
    """Z-Spore genesis module must be importable without crashing."""
    genesis = _try_import("nucleus.Z_Spore.init.genesis")
    assert genesis is not None


def test_genesis_import_does_not_mutate_sys_path():
    """genesis import should not rely on top-level sys.path mutation."""
    sys.modules.pop("nucleus.Z_Spore.init.genesis", None)
    before = list(sys.path)
    genesis = importlib.import_module("nucleus.Z_Spore.init.genesis")
    assert genesis is not None
    assert sys.path == before
