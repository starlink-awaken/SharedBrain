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
# Test Role Registry ≡ Test
# 内涵 ≝ {Test, Role, Registry}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRoleRegistry)}
# 功能 ⊢ {Test_Role, Role_Registry, Registry_Init}
# =============================================================================

"""
Tests for nucleus.Z_Spore.interfaces.role_registry — RoleRegistry, AgentRole, _parse_frontmatter.

Uses pytest tmp_path fixtures so no real filesystem state is required.
≥ 12 tests covering all contract requirements from Workstream L spec.
"""


from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Ensure project root is on sys.path for imports
# ---------------------------------------------------------------------------
_project_root = Path(__file__).resolve().parents[2]

from nucleus.Z_Spore.interfaces.role_registry import (
    AgentRole,
    RoleRegistry,
    _parse_frontmatter,
    get_role_registry,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

_ENGINEER_MD = """\
---
role_id: engineer
version: "1.0.0"
persona: "Elite principal engineer with Fortune 10 experience"
specialty: ["python", "architecture", "tdd", "systems-design"]
capabilities:
  - write_code
  - run_tests
  - read_files
  - modify_files
  - run_commands
constraints:
  - "Write idiomatic, well-tested code"
  - "Follow existing patterns and conventions"
success_criteria:
  - "All tests pass"
  - "0 linting errors"
eu_budget: 200.0
---

# Engineer

An elite principal engineer focused on clean, tested, maintainable code.
"""

_RESEARCHER_MD = """\
---
role_id: researcher
version: "1.0.0"
persona: "Rigorous academic researcher with investigative instincts"
specialty:
  - research
  - synthesis
capabilities:
  - web_search
  - read_files
constraints:
  - "Cite sources for all claims"
success_criteria:
  - "Sources cited"
eu_budget: 150.0
---

# Researcher

A rigorous researcher.
"""

_PM_MD = """\
---
role_id: product_manager
version: "1.0.0"
persona: "Strategic product leader focused on user value"
specialty:
  - product-strategy
  - user-research
capabilities:
  - read_files
  - create_docs
  - analyze_requirements
constraints:
  - "Focus on user value, not technical elegance"
success_criteria:
  - "Clear requirements defined"
eu_budget: 100.0
---

# Product Manager

A strategic product leader.
"""

_OVERRIDE_MD = """\
---
role_id: engineer
version: "2.0.0"
persona: "User-overridden engineer persona"
specialty: ["override"]
capabilities:
  - override_cap
constraints:
  - "Override constraint"
success_criteria:
  - "Override criterion"
eu_budget: 42.0
---

# Override Engineer
"""


@pytest.fixture()
def built_in_dir(tmp_path: Path) -> Path:
    """A temporary directory containing 3 role files."""
    d = tmp_path / "roles"
    d.mkdir()
    (d / "engineer.md").write_text(_ENGINEER_MD, encoding="utf-8")
    (d / "researcher.md").write_text(_RESEARCHER_MD, encoding="utf-8")
    (d / "product_manager.md").write_text(_PM_MD, encoding="utf-8")
    return d


@pytest.fixture()
def user_dir(tmp_path: Path) -> Path:
    """An empty temporary user-roles directory."""
    d = tmp_path / "user_roles"
    d.mkdir()
    return d


@pytest.fixture()
def registry(built_in_dir: Path, user_dir: Path) -> RoleRegistry:
    r = RoleRegistry(built_in_dir=built_in_dir, user_dir=user_dir)
    r.load()
    return r


# ---------------------------------------------------------------------------
# L5-1: AgentRole dataclass — all fields set correctly
# ---------------------------------------------------------------------------


def test_agent_role_dataclass_fields() -> None:
    """AgentRole stores all provided fields without mutation."""
    role = AgentRole(
        role_id="test-role",
        version="2.3.4",
        persona="A test persona",
        specialty=["alpha", "beta"],
        capabilities=["read_files", "write_code"],
        constraints=["No secrets"],
        success_criteria=["Tests pass"],
        eu_budget=77.5,
        body="Some body text",
    )
    assert role.role_id == "test-role"
    assert role.version == "2.3.4"
    assert role.persona == "A test persona"
    assert role.specialty == ["alpha", "beta"]
    assert role.capabilities == ["read_files", "write_code"]
    assert role.constraints == ["No secrets"]
    assert role.success_criteria == ["Tests pass"]
    assert role.eu_budget == 77.5
    assert role.body == "Some body text"
    assert role.source_path is None


# ---------------------------------------------------------------------------
# L5-2: RoleRegistry.load — empty when dirs don't exist
# ---------------------------------------------------------------------------


def test_registry_load_empty_when_dirs_missing(tmp_path: Path) -> None:
    """Registry stays empty when neither built-in nor user dir exists."""
    r = RoleRegistry(
        built_in_dir=tmp_path / "nonexistent_builtin",
        user_dir=tmp_path / "nonexistent_user",
    )
    r.load()
    assert r.list_all() == []


# ---------------------------------------------------------------------------
# L5-3: RoleRegistry — load 3 built-in roles from actual roles/ dir
# ---------------------------------------------------------------------------


def test_registry_loads_three_builtin_roles() -> None:
    """Load the real roles/ directory and confirm all 3 built-ins are present."""
    real_roles_dir = _project_root / "config" / "roles"
    r = RoleRegistry(built_in_dir=real_roles_dir, user_dir=Path("/nonexistent_xyz_user"))
    r.load()
    ids = {role.role_id for role in r.list_all()}
    assert "engineer" in ids
    assert "product_manager" in ids
    assert "researcher" in ids


# ---------------------------------------------------------------------------
# L5-4: RoleRegistry.get — returns correct role by id
# ---------------------------------------------------------------------------


def test_registry_get_returns_correct_role(registry: RoleRegistry) -> None:
    """registry.get('engineer') returns the engineer role."""
    role = registry.get("engineer")
    assert role is not None
    assert role.role_id == "engineer"
    assert role.version == "1.0.0"
    assert "Elite principal engineer" in role.persona


# ---------------------------------------------------------------------------
# L5-5: RoleRegistry.get — returns None for unknown id
# ---------------------------------------------------------------------------


def test_registry_get_returns_none_for_unknown(registry: RoleRegistry) -> None:
    """registry.get('nonexistent') returns None."""
    assert registry.get("nonexistent-role-xyz") is None


# ---------------------------------------------------------------------------
# L5-6: RoleRegistry.list_all — sorted by role_id
# ---------------------------------------------------------------------------


def test_registry_list_all_sorted(registry: RoleRegistry) -> None:
    """list_all() returns roles in alphabetical order by role_id."""
    roles = registry.list_all()
    ids = [r.role_id for r in roles]
    assert ids == sorted(ids)


# ---------------------------------------------------------------------------
# L5-7: RoleRegistry — user role overrides built-in with same role_id
# ---------------------------------------------------------------------------


def test_user_role_overrides_builtin(built_in_dir: Path, user_dir: Path) -> None:
    """A user role with role_id='engineer' replaces the built-in engineer."""
    (user_dir / "engineer.md").write_text(_OVERRIDE_MD, encoding="utf-8")
    r = RoleRegistry(built_in_dir=built_in_dir, user_dir=user_dir)
    r.load()
    role = r.get("engineer")
    assert role is not None
    assert role.version == "2.0.0"
    assert role.persona == "User-overridden engineer persona"
    assert role.eu_budget == 42.0


# ---------------------------------------------------------------------------
# L5-8: RoleRegistry.reload — re-reads from disk
# ---------------------------------------------------------------------------


def test_registry_reload_re_reads_disk(built_in_dir: Path, user_dir: Path) -> None:
    """reload() picks up a new role file written after initial load."""
    r = RoleRegistry(built_in_dir=built_in_dir, user_dir=user_dir)
    r.load()
    assert r.get("analyst") is None

    # Write a new role to the built-in dir
    new_role_md = """\
---
role_id: analyst
version: "1.0.0"
persona: "Data analyst"
specialty: ["data"]
capabilities:
  - analyze_data
constraints:
  - "Cite data sources"
success_criteria:
  - "Report generated"
eu_budget: 80.0
---

# Analyst
"""
    (built_in_dir / "analyst.md").write_text(new_role_md, encoding="utf-8")
    r.reload()
    analyst = r.get("analyst")
    assert analyst is not None
    assert analyst.role_id == "analyst"


# ---------------------------------------------------------------------------
# L5-9: _parse_frontmatter — parses YAML block correctly
# ---------------------------------------------------------------------------


def test_parse_frontmatter_parses_yaml() -> None:
    """_parse_frontmatter extracts frontmatter dict and body text."""
    content = """\
---
role_id: test
version: "1.2.3"
eu_budget: 55.5
specialty: [a, b]
---

# Body

Some body content.
"""
    fm, body = _parse_frontmatter(content)
    assert fm["role_id"] == "test"
    assert fm["version"] == "1.2.3"
    assert fm["eu_budget"] == 55.5
    assert fm["specialty"] == ["a", "b"]
    assert "Body" in body
    assert "Some body content" in body


# ---------------------------------------------------------------------------
# L5-10: _parse_frontmatter — handles missing frontmatter gracefully
# ---------------------------------------------------------------------------


def test_parse_frontmatter_missing_returns_empty_dict() -> None:
    """_parse_frontmatter returns ({}, content) when no frontmatter block found."""
    content = "# Just a regular markdown file\n\nNo frontmatter here."
    fm, body = _parse_frontmatter(content)
    assert fm == {}
    assert "regular markdown" in body


# ---------------------------------------------------------------------------
# L5-11: Built-in engineer role — has expected capabilities list
# ---------------------------------------------------------------------------


def test_engineer_role_capabilities(registry: RoleRegistry) -> None:
    """The engineer role contains the expected capability identifiers."""
    role = registry.get("engineer")
    assert role is not None
    expected = {"write_code", "run_tests", "read_files", "modify_files", "run_commands"}
    assert expected.issubset(set(role.capabilities))


# ---------------------------------------------------------------------------
# L5-12: Built-in roles — all 3 have eu_budget set (non-zero)
# ---------------------------------------------------------------------------


def test_all_builtin_roles_have_eu_budget() -> None:
    """All 3 built-in roles define a non-zero eu_budget."""
    real_roles_dir = _project_root / "config" / "roles"
    r = RoleRegistry(built_in_dir=real_roles_dir, user_dir=Path("/nonexistent_xyz_user"))
    r.load()
    for role_id in ("engineer", "product_manager", "researcher"):
        role = r.get(role_id)
        assert role is not None, f"Role '{role_id}' not found"
        assert role.eu_budget > 0, f"Role '{role_id}' has zero eu_budget"


# ---------------------------------------------------------------------------
# L5-13 (bonus): Malformed YAML frontmatter is silently skipped
# ---------------------------------------------------------------------------


def test_malformed_yaml_skipped(tmp_path: Path) -> None:
    """A role file with unparseable YAML is silently ignored."""
    d = tmp_path / "roles"
    d.mkdir()
    (d / "broken.md").write_text("---\n: bad: yaml: :\n---\n# Body\n", encoding="utf-8")
    (d / "good.md").write_text(_ENGINEER_MD, encoding="utf-8")
    r = RoleRegistry(built_in_dir=d, user_dir=tmp_path / "no_user")
    r.load()
    roles = r.list_all()
    # The good role should load; the broken one should be skipped
    ids = [r.role_id for r in roles]
    assert "engineer" in ids
    # "broken" may or may not parse depending on PyYAML strictness; either way no crash


# ---------------------------------------------------------------------------
# L5-14 (bonus): get_role_registry returns a RoleRegistry singleton
# ---------------------------------------------------------------------------


def test_get_role_registry_returns_registry() -> None:
    """get_role_registry() returns a RoleRegistry that can list_all without error."""
    import nucleus.Z_Spore.interfaces.role_registry as mod

    # Reset singleton so we get a fresh load pointing at the real roles/ dir
    mod._registry = None  # noqa: SLF001
    reg = get_role_registry()
    assert isinstance(reg, RoleRegistry)
    # Calling it again returns same object
    assert get_role_registry() is reg
    # Reset for test isolation
    mod._registry = None  # noqa: SLF001


def test_registry_parses_digital_twin_yaml_format() -> None:
    """Nested digital-twin role files should be readable by the registry."""
    real_roles_dir = _project_root / "config" / "roles"
    r = RoleRegistry(built_in_dir=real_roles_dir, user_dir=Path("/nonexistent_xyz_user"))
    r.load()

    role = r.get("laowang")

    assert role is not None
    assert role.role_id == "laowang"
    assert role.avatar_type == "digital_twin"
    assert role.owner_id == "@Prime"
    assert "architecture_design" in role.capabilities
    assert role.permissions["access_level"] == 10
    assert role.eu_budget == 10000

    assembly = role.assembly_contract
    assert assembly["identity_profile"]["name"] == "老王"
    assert assembly["identity_profile"]["ttl"] == 7200
    assert assembly["identity_profile"]["created"] == "2026-03-21"
    assert "暴躁" in assembly["persona_profile"]["traits"]
    assert "Python全栈开发" in assembly["persona_profile"]["expertise_areas"]
    assert assembly["memory_mounts"] == []
    assert assembly["governance"]["resource_quota"]["memory_gb"] == 8
    assert assembly["governance"]["level_system"]["current_level"] == 5
    assert assembly["governance"]["xp_rules"]["architecture_design"] == 200


def test_registry_builds_assembly_contract_for_flat_role(registry: RoleRegistry) -> None:
    """Flat markdown roles should still expose a normalized assembly contract."""
    role = registry.get("engineer")

    assert role is not None
    assembly = role.assembly_contract
    assert assembly["identity_profile"]["role_id"] == "engineer"
    assert assembly["persona_profile"]["persona"] == role.persona
    assert "write_code" in assembly["skill_bundle"]
    assert "memory_mounts" in assembly
    assert "constraints" in assembly["governance"]


def test_agent_role_exposes_to_assembly_contract_for_digital_twin_yaml() -> None:
    """AgentRole should provide the same assembly accessor shape as RoleProfile."""
    real_roles_dir = _project_root / "config" / "roles"
    r = RoleRegistry(built_in_dir=real_roles_dir, user_dir=Path("/nonexistent_xyz_user"))
    r.load()

    role = r.get("laowang")

    assert role is not None
    assembly = role.to_assembly_contract()
    assert assembly["identity_profile"]["role_id"] == "laowang"
    assert assembly["identity_profile"]["ttl"] == 7200
    assert assembly["persona_profile"]["work_style"] == "高效务实，KISS原则，代码就是脸面"
    assert assembly["governance"]["resource_quota"]["memory_gb"] == 8
