from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Wave2 Init Cmd ≡ Test
# 内涵 ≝ {Test, Wave2, Init, Cmd}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestWave2InitCmd)}
# 功能 ⊢ {Test_Wave2, Wave2_Init, Init_Init}
# =============================================================================



import importlib
import json
import sys
from unittest.mock import MagicMock, patch

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_args(**kwargs):
    """Create a minimal argparse.Namespace-like object with correct defaults."""
    import argparse as _argparse

    defaults = {"cluster": False, "bootstrap": [], "json": False}
    defaults.update(kwargs)
    return _argparse.Namespace(**defaults)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestHandleInitFirstRun:
    """Tests for a pristine (first-run) invocation of handle_init."""

    def test_handle_init_first_run_creates_marker_file(self, tmp_path, monkeypatch):
        """handle_init on a fresh project root must create the marker file."""
        import bin.bos_cli.init_cmd as init_mod

        # Point module-level paths at tmp_path
        monkeypatch.setattr(init_mod, "PROJECT_ROOT", tmp_path)
        marker = tmp_path / "config" / ".bos_initialized"
        monkeypatch.setattr(init_mod, "MARKER_FILE", marker)

        # Stub out get_system_doctor so no real I/O happens
        mock_report = MagicMock()
        mock_report.overall_status.value = "pass"
        mock_report.passed = 1
        mock_report.warned = 0
        mock_report.failed = 0
        mock_doctor = MagicMock()
        mock_doctor.run.return_value = mock_report

        with patch.object(init_mod, "_get_system_doctor", return_value=mock_doctor):
            with patch("click.prompt", side_effect=lambda msg, default=None: default):
                init_mod.handle_init(_make_args())

        assert marker.exists(), "Marker file should have been created"

    def test_handle_init_honors_bos_root_on_fresh_import(self, tmp_path, monkeypatch):
        """Fresh CLI imports must resolve init marker paths from BOS_ROOT."""
        monkeypatch.setenv("BOS_ROOT", str(tmp_path))
        sys.modules.pop("bin.bos_cli.init_cmd", None)
        init_mod = importlib.import_module("bin.bos_cli.init_cmd")

        fake_diag = MagicMock()
        mock_report = MagicMock()
        mock_report.overall_status.value = "pass"
        mock_report.passed = 1
        mock_report.warned = 0
        mock_report.failed = 0
        fake_diag.run.return_value = mock_report

        with patch.object(init_mod, "_get_system_doctor", return_value=fake_diag):
            with patch("click.prompt", side_effect=lambda msg, default=None: default):
                init_mod.handle_init(_make_args())

        marker = tmp_path / "config" / ".bos_initialized"
        assert init_mod.PROJECT_ROOT == tmp_path
        assert init_mod.MARKER_FILE == marker
        assert marker.exists(), "Marker file should be created under BOS_ROOT"

    def test_welcome_banner_contains_vision(self, capsys):
        """_print_welcome_banner must include the B-OS vision statement."""
        from bin.bos_cli.init_cmd import _print_welcome_banner

        _print_welcome_banner()
        captured = capsys.readouterr()
        assert "AI Cognitive Operating System" in captured.out

    def test_init_writes_valid_json_marker(self, tmp_path, monkeypatch):
        """Marker file written by handle_init must be valid JSON."""
        import bin.bos_cli.init_cmd as init_mod

        monkeypatch.setattr(init_mod, "PROJECT_ROOT", tmp_path)
        marker = tmp_path / "config" / ".bos_initialized"
        monkeypatch.setattr(init_mod, "MARKER_FILE", marker)

        fake_diag = MagicMock()
        mock_report = MagicMock()
        mock_report.overall_status.value = "pass"
        mock_report.passed = 2
        mock_report.warned = 0
        mock_report.failed = 0
        fake_diag.run.return_value = mock_report

        with patch.object(init_mod, "_get_system_doctor", return_value=fake_diag):
            with patch("click.prompt", side_effect=lambda msg, default=None: default):
                init_mod.handle_init(_make_args())

        content = json.loads(marker.read_text())
        assert isinstance(content, dict), "Marker must be a JSON object"

    def test_init_marker_has_timestamp(self, tmp_path, monkeypatch):
        """Marker file must include an 'initialized_at' ISO-8601 timestamp."""
        import bin.bos_cli.init_cmd as init_mod

        monkeypatch.setattr(init_mod, "PROJECT_ROOT", tmp_path)
        marker = tmp_path / "config" / ".bos_initialized"
        monkeypatch.setattr(init_mod, "MARKER_FILE", marker)

        fake_diag = MagicMock()
        mock_report = MagicMock()
        mock_report.overall_status.value = "pass"
        mock_report.passed = 1
        mock_report.warned = 0
        mock_report.failed = 0
        fake_diag.run.return_value = mock_report

        with patch.object(init_mod, "_get_system_doctor", return_value=fake_diag):
            with patch("click.prompt", side_effect=lambda msg, default=None: default):
                init_mod.handle_init(_make_args())

        content = json.loads(marker.read_text())
        ts = content.get("initialized_at", "")
        assert ts, "initialized_at must not be empty"
        # Basic ISO-8601 sanity: starts with 4-digit year
        assert len(ts) >= 10
        assert ts[4] == "-"

    def test_init_reruns_doctor_inline(self, tmp_path, monkeypatch, capsys):
        """handle_init must invoke get_system_doctor().run() exactly once."""
        import bin.bos_cli.init_cmd as init_mod

        monkeypatch.setattr(init_mod, "PROJECT_ROOT", tmp_path)
        marker = tmp_path / "config" / ".bos_initialized"
        monkeypatch.setattr(init_mod, "MARKER_FILE", marker)

        mock_report = MagicMock()
        mock_report.overall_status.value = "pass"
        mock_report.passed = 3
        mock_report.warned = 0
        mock_report.failed = 0
        mock_doctor = MagicMock()
        mock_doctor.run.return_value = mock_report

        with patch.object(init_mod, "_get_system_doctor", return_value=mock_doctor):
            with patch("click.prompt", side_effect=lambda msg, default=None: default):
                init_mod.handle_init(_make_args())

        # Doctor.run() must have been called at least once
        mock_doctor.run.assert_called_once()

    def test_handle_init_can_patch_doctor_loader_directly(self, tmp_path, monkeypatch):
        """handle_init should use a patchable doctor loader instead of sys.modules injection."""
        import bin.bos_cli.init_cmd as init_mod

        monkeypatch.setattr(init_mod, "PROJECT_ROOT", tmp_path)
        marker = tmp_path / "config" / ".bos_initialized"
        monkeypatch.setattr(init_mod, "MARKER_FILE", marker)

        mock_report = MagicMock()
        mock_report.overall_status.value = "pass"
        mock_report.passed = 1
        mock_report.warned = 0
        mock_report.failed = 0
        mock_doctor = MagicMock()
        mock_doctor.run.return_value = mock_report

        monkeypatch.setattr(init_mod, "_get_system_doctor", lambda: mock_doctor)
        with patch("click.prompt", side_effect=lambda msg, default=None: default):
            init_mod.handle_init(_make_args())

        assert marker.exists(), "Marker file should have been created"
        mock_doctor.run.assert_called_once()


class TestHandleInitAlreadyInitialized:
    """Tests for when init has already been run."""

    def test_handle_init_already_initialized_shows_status(self, tmp_path, monkeypatch, capsys):
        """If marker file exists, handle_init must print 'Already initialized'."""
        import bin.bos_cli.init_cmd as init_mod

        monkeypatch.setattr(init_mod, "PROJECT_ROOT", tmp_path)
        marker = tmp_path / "config" / ".bos_initialized"
        monkeypatch.setattr(init_mod, "MARKER_FILE", marker)

        # Pre-create marker
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text(json.dumps({"initialized_at": "2025-01-01T00:00:00Z"}))

        init_mod.handle_init(_make_args())

        out = capsys.readouterr().out
        assert "Already initialized" in out


class TestDetectProjectContext:
    """Tests for the _detect_project_context helper."""

    def test_detect_project_context_counts_domains(self, tmp_path):
        """_detect_project_context must count organs/D-* directories."""
        from bin.bos_cli.init_cmd import _detect_project_context

        organs = tmp_path / "organs"
        (organs / "D-Alpha").mkdir(parents=True)
        (organs / "D-Beta").mkdir(parents=True)
        (organs / "D-Gamma").mkdir(parents=True)
        (organs / "not-a-domain").mkdir()  # should NOT be counted

        ctx = _detect_project_context(root=tmp_path)

        assert ctx["domain_count"] == 3
        assert "D-Alpha" in ctx["domains"]
        assert "not-a-domain" not in ctx["domains"]

    def test_detect_project_context_counts_roles(self, tmp_path):
        """_detect_project_context must count *.md and *.yaml files under config/roles."""
        from bin.bos_cli.init_cmd import _detect_project_context

        roles_dir = tmp_path / "config" / "roles"
        roles_dir.mkdir(parents=True)
        (roles_dir / "engineer.md").write_text("role: engineer")
        (roles_dir / "analyst.yaml").write_text("role: analyst")
        (roles_dir / "notes.txt").write_text("not a role")  # should NOT be counted

        ctx = _detect_project_context(root=tmp_path)

        assert ctx["role_count"] == 2

    def test_detect_project_context_empty_project(self, tmp_path):
        """_detect_project_context must handle a completely empty project root."""
        from bin.bos_cli.init_cmd import _detect_project_context

        ctx = _detect_project_context(root=tmp_path)

        assert ctx["domain_count"] == 0
        assert ctx["role_count"] == 0
        assert ctx["plugin_count"] == 0
        assert ctx["domains"] == []
