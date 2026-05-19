from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Omega"
Layer: L0
Summary: Wave 0 regression suite for EPOCH DELTA — The Living Harness.
Tags:
  - test
  - wave0
  - regression
  - roles
  - doctor
  - status
Authority: EPOCH DELTA committee resolution (Wave 0 must-not-fail criteria)
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Wave0 Epoch Delta ≡ Test
# 内涵 ≝ {Test, Wave0, Epoch, Delta}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestWave0EpochDelta)}
# 功能 ⊢ {Test_Wave0, Wave0_Epoch, Epoch_Init}
# =============================================================================



from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

# =============================================================================
# Wave 0 regression tests — three committee non-negotiables
#
# 1. roles_path  — config/roles/ present with ≥1 role, RoleRegistry loads them
# 2. doctor_roles_check — SystemDoctor._check_roles_path returns PASS
# 3. axiom_footer  — _daily_axiom() returns a non-empty docs/archive/root_cleanup_20260428/SOUL.md axiom
# =============================================================================
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------------------
# PRD-001 (verify, not fix): roles path correctness
# ---------------------------------------------------------------------------


class TestRolesPathRegression:
    """Committee non-negotiable #1: config/roles/ must exist and have ≥1 role."""

    def test_config_roles_dir_exists(self) -> None:
        """config/roles/ directory must exist (P9 migration)."""
        roles_dir = _project_root / "config" / "roles"
        assert roles_dir.exists(), (
            "config/roles/ missing. P9 migrated roles from roles/ → config/roles/. "
            "Check P9 migration state."
        )

    def test_config_roles_has_at_least_one_role(self) -> None:
        """config/roles/ must contain at least one .yaml or .md role file."""
        roles_dir = _project_root / "config" / "roles"
        role_files = list(roles_dir.glob("*.yaml")) + list(roles_dir.glob("*.md"))
        assert len(role_files) >= 1, (
            f"config/roles/ is empty — no role definitions found. Checked: {roles_dir}"
        )

    def test_role_registry_loads_from_config_roles(self) -> None:
        """RoleRegistry must load at least one role from config/roles/."""
        from nucleus.Z_Spore.interfaces.role_registry import RoleRegistry

        built_in_dir = _project_root / "config" / "roles"
        registry = RoleRegistry(built_in_dir=built_in_dir)
        registry.load()
        roles = registry.list_all()
        assert len(roles) >= 1, (
            f"RoleRegistry.list_all() returned 0 roles from {built_in_dir}. "
            "Check that role files are valid YAML/Markdown."
        )

    def test_roles_cli_uses_config_roles_path(self) -> None:
        """bin/bos_cli/roles.py must reference config/roles, not bare roles/."""
        roles_py = _project_root / "bin" / "bos_cli" / "roles.py"
        content = roles_py.read_text()
        # Must NOT reference the old bare "roles" path
        assert '"roles"' not in content or 'config" / "roles"' in content, (
            "roles.py still references _project_root / 'roles' (bare). "
            "Fix: change to _project_root / 'config' / 'roles'"
        )
        # Must reference config/roles
        assert 'config" / "roles"' in content, (
            "roles.py does not reference config/roles path. "
            "PRD-001 regression: both handle_roles_list and handle_roles_info "
            "must use _project_root / 'config' / 'roles'."
        )


# ---------------------------------------------------------------------------
# PRD-008 (doctor coverage): _check_roles_path in SystemDoctor
# ---------------------------------------------------------------------------


class TestDoctorRolesCheck:
    """Committee non-negotiable #2: bos doctor must check roles path."""

    def test_system_doctor_has_roles_check(self) -> None:
        """SystemDoctor must have a roles_path check registered."""
        from nucleus.Z_Spore.interfaces.diagnostics import get_system_doctor

        doctor = get_system_doctor()
        check_names = [name for name, _ in doctor._checks]
        assert "roles_path" in check_names, (
            "SystemDoctor missing 'roles_path' check. "
            "Add self.register('roles_path', self._check_roles_path) "
            "in _register_defaults."
        )

    def test_check_roles_path_returns_pass(self) -> None:
        """_check_roles_path must return PASS when config/roles/ exists with roles."""
        from nucleus.Z_Spore.interfaces.diagnostics import CheckStatus, SystemDoctor

        doctor = SystemDoctor()
        result = doctor._check_roles_path()
        assert result.status == CheckStatus.PASS, (
            f"_check_roles_path returned {result.status}: {result.message}. "
            f"Fix hint: {result.fix_hint}"
        )
        assert result.name == "roles_path"

    def test_doctor_run_no_fail_on_roles(self) -> None:
        """Full doctor run must not FAIL on roles_path in a normal environment."""
        from nucleus.Z_Spore.interfaces.diagnostics import CheckStatus, get_system_doctor

        doctor = get_system_doctor()
        report = doctor.run()
        roles_results = [r for r in report.results if r.name == "roles_path"]
        assert len(roles_results) == 1, "roles_path check not found in doctor report"
        assert roles_results[0].status != CheckStatus.FAIL, (
            f"roles_path check FAILED in doctor run: {roles_results[0].message}"
        )


# ---------------------------------------------------------------------------
# PRD-009 (axiom footer): _daily_axiom in status.py
# ---------------------------------------------------------------------------


class TestAxiomFooter:
    """Committee non-negotiable #3: Axiom Footer must work in bos status."""

    def test_daily_axiom_returns_string(self) -> None:
        """_daily_axiom() must return a non-empty string."""
        from bin.bos_cli.status import _daily_axiom

        axiom = _daily_axiom()
        assert isinstance(axiom, str)
        assert len(axiom) > 10, f"Axiom too short: {axiom!r}"

    def test_daily_axiom_is_deterministic_same_day(self) -> None:
        """_daily_axiom() must return the same value when called twice on the same day."""
        from bin.bos_cli.status import _daily_axiom

        assert _daily_axiom() == _daily_axiom()

    def test_soul_axioms_list_has_entries(self) -> None:
        """_SOUL_AXIOMS list must have at least 5 entries."""
        from bin.bos_cli.status import _SOUL_AXIOMS

        assert len(_SOUL_AXIOMS) >= 5, (
            f"_SOUL_AXIOMS has only {len(_SOUL_AXIOMS)} entries — add more docs/archive/root_cleanup_20260428/SOUL.md axioms"
        )

    def test_all_axioms_are_nonempty_strings(self) -> None:
        """Every entry in _SOUL_AXIOMS must be a non-empty string."""
        from bin.bos_cli.status import _SOUL_AXIOMS

        for i, axiom in enumerate(_SOUL_AXIOMS):
            assert isinstance(axiom, str) and len(axiom) > 5, (
                f"_SOUL_AXIOMS[{i}] is invalid: {axiom!r}"
            )

    def test_status_collect_runs_without_error(self) -> None:
        """collect_system_status() must not raise."""
        from bin.bos_cli.status import collect_system_status

        data = collect_system_status()
        assert isinstance(data, dict)
        assert "health" in data
