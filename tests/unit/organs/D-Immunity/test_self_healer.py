from __future__ import annotations

"""
---
Type: Tests
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: L3
Summary: 'Unit tests for the enhanced SelfHealer organ.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Self Healer ≡ Test
# 内涵 ≝ {Test, Self, Healer}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestSelfHealer)}
# 功能 ⊢ {Test_Self, Self_Healer, Healer_Init}
# =============================================================================



from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)

import pytest

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def healer(tmp_path, monkeypatch):
    """Return a SelfHealer whose root is an isolated tmp_path."""
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    # Re-import so BOS_ROOT is picked up fresh
    import importlib

    import organs.D_Immunity.organs.self_healer as sh_mod

    importlib.reload(sh_mod)
    h = sh_mod.SelfHealer()
    h.root = tmp_path
    return h


# ---------------------------------------------------------------------------
# heal_file tests
# ---------------------------------------------------------------------------


def test_heal_file_fixes_missing_version(healer, tmp_path):
    """heal_file injects Version: 1.0.0 when Status: ACTIVE is present but Version is absent."""
    target = tmp_path / "organ.py"
    target.write_text(
        '"""\nStatus: ACTIVE\nOwner: test\n"""\n',
        encoding="utf-8",
    )
    healer.heal_file("organ.py")
    content = target.read_text(encoding="utf-8")
    assert "Version: 1.0.0" in content


def test_heal_file_no_change_when_healthy(healer, tmp_path):
    """heal_file leaves a fully healthy file unchanged."""
    original = '"""\nStatus: ACTIVE\nVersion: 2.3.1\nAuthority: somewhere\nOwner: me\n"""\n'
    target = tmp_path / "healthy.py"
    target.write_text(original, encoding="utf-8")
    healer.heal_file("healthy.py")
    assert target.read_text(encoding="utf-8") == original


def test_heal_file_missing_file_no_crash(healer):
    """heal_file silently returns when the target file does not exist."""
    # Must not raise
    healer.heal_file("does/not/exist.py")


# ---------------------------------------------------------------------------
# heal_from_archetype tests
# ---------------------------------------------------------------------------


def test_heal_from_archetype_restores_from_archetype(healer, tmp_path):
    """heal_from_archetype copies the archetype file to the target path."""
    archetype_dir = tmp_path / "nucleus" / "Z-Spore" / "archetypes"
    archetype_dir.mkdir(parents=True)
    (archetype_dir / "module.py").write_text("# archetype content", encoding="utf-8")

    result = healer.heal_from_archetype("some/path/module.py")

    assert result is True
    restored = tmp_path / "some" / "path" / "module.py"
    assert restored.exists()
    assert restored.read_text(encoding="utf-8") == "# archetype content"


def test_heal_from_archetype_fails_gracefully_if_no_archetype(healer, tmp_path):
    """heal_from_archetype returns False when no archetype is found."""
    result = healer.heal_from_archetype("some/path/nonexistent.py")
    assert result is False


# ---------------------------------------------------------------------------
# scan_and_heal tests
# ---------------------------------------------------------------------------


def test_scan_and_heal_returns_stats(healer, tmp_path):
    """scan_and_heal returns a dict with scanned/healed/errors keys."""
    # Create a few .py files — some healthy, one needing a fix
    (tmp_path / "healthy.py").write_text(
        '"""\nStatus: ACTIVE\nVersion: 1.0.0\nAuthority: x\nOwner: y\n"""\n',
        encoding="utf-8",
    )
    (tmp_path / "fixme.py").write_text(
        '"""\nStatus: ACTIVE\nOwner: y\n"""\n',
        encoding="utf-8",
    )

    stats = healer.scan_and_heal(root=str(tmp_path))

    assert "scanned" in stats
    assert "healed" in stats
    assert "errors" in stats
    assert stats["scanned"] >= 2
    assert stats["errors"] == 0


# ---------------------------------------------------------------------------
# emit_repair_needed tests
# ---------------------------------------------------------------------------


def test_emit_repair_needed_no_crash_if_import_fails(healer):
    """emit_repair_needed silently no-ops when EventBus cannot be imported."""
    # EventBus is not on the path in unit tests — should not raise
    healer.emit_repair_needed("some/organ.py", "test reason")


# ---------------------------------------------------------------------------
# BaseMembrane inheritance
# ---------------------------------------------------------------------------


def test_self_healer_is_base_membrane(healer):
    """SelfHealer must be a subclass of BaseMembrane."""
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

    assert isinstance(healer, BaseMembrane)
