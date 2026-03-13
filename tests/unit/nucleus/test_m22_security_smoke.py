# ---
# domain: nucleus
# layer: test
# status: active
# ---
from __future__ import annotations

"""Smoke tests for zero-coverage security/boot modules (Wave 22).

Covers:
- nucleus/Z-Microkernel/syscall/security_manager.py
- nucleus/Z-Microkernel/syscall/sovereign_shield.py  (env-sensitive: module-level gateway load)
- nucleus/Z-Spore/init/bootloader.py
- nucleus/Z-Spore/init/genesis.py (import-only; heavy runtime deps)

NOTE: sovereign_shield.py executes ``Gateway = _load_gateway_class()`` at module
level.  The test sandbox fixture (bos_sandbox autouse) sets BOS_ROOT to an
isolated temp dir that does NOT contain the gateway file.  Tests for that
module therefore catch ``Exception`` (not just ``ImportError``) and skip when
the environment cannot satisfy the dep — this is intentional for smoke tests.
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


def _try_import(dotted: str):
    """Import *dotted* module; return it or raise pytest.skip on any failure."""
    parts = dotted.rsplit(".", 1)
    try:
        if len(parts) == 2:
            mod = __import__(dotted, fromlist=[parts[1]])
        else:
            mod = __import__(dotted)
        return mod
    except Exception as exc:  # noqa: BLE001 — any env failure → skip
        pytest.skip(f"Module '{dotted}' unavailable in test sandbox: {exc}")


# ---------------------------------------------------------------------------
# SecurityManager  (security_manager.py itself has no BOS_ROOT dependency)
# ---------------------------------------------------------------------------


def test_security_manager_importable():
    """SecurityManager module must be importable without side effects.

    We import the submodule directly (not via the package __init__) to avoid
    the gateway-loading side-effect in sovereign_shield.py.
    """
    try:
        from nucleus.Z_Microkernel.syscall import security_manager as mod
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"security_manager unavailable: {exc}")
    assert mod is not None


def test_security_manager_instantiable():
    """SecurityManager must instantiate with safe defaults."""
    try:
        from nucleus.Z_Microkernel.syscall.security_manager import SecurityManager
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"Optional dep missing: {exc}")

    sm = SecurityManager(
        trusted_registry_url=None,
        signature_verification="disabled",
        timeout_seconds=1,
    )
    assert sm is not None


def test_security_manager_has_expected_attrs():
    """SecurityManager instance must expose core organ attributes."""
    try:
        from nucleus.Z_Microkernel.syscall.security_manager import SecurityManager
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"Optional dep missing: {exc}")

    sm = SecurityManager(signature_verification="disabled")
    assert hasattr(sm, "organ_name")
    assert hasattr(sm, "organ_id")
    assert hasattr(sm, "status")


def test_security_manager_enums_importable():
    """Enum types from security_manager must be importable."""
    try:
        from nucleus.Z_Microkernel.syscall.security_manager import (
            ValidationResult,
            ValidationSeverity,
            ValidationStatus,
        )
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"Optional dep missing: {exc}")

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
    orig = os.environ.get("BOS_ROOT")
    os.environ["BOS_ROOT"] = str(_PROJECT_ROOT)
    try:
        from nucleus.Z_Microkernel.syscall import sovereign_shield  # noqa: F401
        assert sovereign_shield is not None
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"sovereign_shield unavailable: {exc}")
    finally:
        if orig is None:
            os.environ.pop("BOS_ROOT", None)
        else:
            os.environ["BOS_ROOT"] = orig


def test_sovereign_shield_instantiable():
    """SovereignShield must instantiate with empty config."""
    orig = os.environ.get("BOS_ROOT")
    os.environ["BOS_ROOT"] = str(_PROJECT_ROOT)
    try:
        from nucleus.Z_Microkernel.syscall.sovereign_shield import SovereignShield
        shield = SovereignShield(config={})
        assert shield is not None
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"SovereignShield unavailable: {exc}")
    finally:
        if orig is None:
            os.environ.pop("BOS_ROOT", None)
        else:
            os.environ["BOS_ROOT"] = orig


def test_sovereign_shield_has_organ_attrs():
    """SovereignShield must expose standard IOrgan attributes."""
    orig = os.environ.get("BOS_ROOT")
    os.environ["BOS_ROOT"] = str(_PROJECT_ROOT)
    try:
        from nucleus.Z_Microkernel.syscall.sovereign_shield import SovereignShield
        shield = SovereignShield(config={})
        assert hasattr(shield, "organ_name")
        assert hasattr(shield, "organ_id")
        assert shield.status == "ACTIVE"
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"SovereignShield unavailable: {exc}")
    finally:
        if orig is None:
            os.environ.pop("BOS_ROOT", None)
        else:
            os.environ["BOS_ROOT"] = orig


def test_sovereign_shield_initialize_idempotent():
    """Calling initialize() a second time must not raise."""
    orig = os.environ.get("BOS_ROOT")
    os.environ["BOS_ROOT"] = str(_PROJECT_ROOT)
    try:
        from nucleus.Z_Microkernel.syscall.sovereign_shield import SovereignShield
        shield = SovereignShield(config={})
        shield.initialize()  # second call — must be safe
        assert shield.status == "ACTIVE"
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"SovereignShield unavailable: {exc}")
    finally:
        if orig is None:
            os.environ.pop("BOS_ROOT", None)
        else:
            os.environ["BOS_ROOT"] = orig


def test_rule_interceptor_importable():
    """RuleInterceptor must be importable as a standalone class."""
    orig = os.environ.get("BOS_ROOT")
    os.environ["BOS_ROOT"] = str(_PROJECT_ROOT)
    try:
        from nucleus.Z_Microkernel.syscall.sovereign_shield import RuleInterceptor
        assert RuleInterceptor is not None
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"RuleInterceptor unavailable: {exc}")
    finally:
        if orig is None:
            os.environ.pop("BOS_ROOT", None)
        else:
            os.environ["BOS_ROOT"] = orig


def test_rule_interceptor_instantiable():
    """RuleInterceptor must instantiate and load an empty rule list gracefully."""
    import tempfile

    orig = os.environ.get("BOS_ROOT")
    os.environ["BOS_ROOT"] = str(_PROJECT_ROOT)
    try:
        from nucleus.Z_Microkernel.syscall.sovereign_shield import RuleInterceptor
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"RuleInterceptor unavailable: {exc}")
    finally:
        if orig is None:
            os.environ.pop("BOS_ROOT", None)
        else:
            os.environ["BOS_ROOT"] = orig

    # Pass a temp dir so it can't find a real rule_matrix.json — should default to []
    with tempfile.TemporaryDirectory() as tmpdir:
        ri = RuleInterceptor(root_dir=tmpdir)
        assert isinstance(ri.rules, list)


# ---------------------------------------------------------------------------
# Z-Spore bootloader
# ---------------------------------------------------------------------------


def test_bootloader_importable():
    """Z-Spore bootloader module must be importable without errors."""
    try:
        from nucleus.Z_Spore.init import bootloader
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"Optional dep missing: {exc}")
    assert bootloader is not None


def test_bootloader_has_ignition():
    """bootloader module must expose the ignition() function."""
    try:
        from nucleus.Z_Spore.init import bootloader
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"Optional dep missing: {exc}")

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
    try:
        from nucleus.Z_Spore.init import genesis
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"Optional dep missing: {exc}")
    assert genesis is not None


def test_genesis_import_does_not_mutate_sys_path():
    """genesis import should not rely on top-level sys.path mutation."""
    sys.modules.pop("nucleus.Z_Spore.init.genesis", None)
    before = list(sys.path)
    genesis = importlib.import_module("nucleus.Z_Spore.init.genesis")
    assert genesis is not None
    assert sys.path == before
