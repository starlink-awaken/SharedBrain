from __future__ import annotations

"""
---
Type: interface
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: nucleus/interfaces
Summary: "Agent role registry — discovers and loads agent role definitions from
  built-in and user directories."
Authority: nucleus/Z-Core/L2-Law/agent-role-spec.md
Tags:
  - agent-role
  - registry
  - m5-extensibility
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# RoleRegistry ≡ Module
# 内涵 ≝ {RoleRegistry, AgentRole, get_role_registry}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, RoleRegistry)}
# 功能 ⊢ {Discover_Roles, Load_Roles, Override_User_Roles, Hot_Reload}
# =============================================================================
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# DI Container support
try:
    from nucleus.Z_Microkernel.infrastructure.di_container import DIContainer

    HAS_DI_CONTAINER = True
except ImportError:
    HAS_DI_CONTAINER = False

__all__ = ["AgentRole", "RoleRegistry", "get_role_registry"]

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Path constants (relative to CWD / project root)
# ---------------------------------------------------------------------------

BUILT_IN_ROLES_DIR = Path("config/roles")
USER_ROLES_DIR = Path.home() / ".sharedbrain" / "roles"


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------


@dataclass
class AgentRole:
    """Parsed representation of a single agent role definition.

    Attributes:
        role_id: Unique kebab-case identifier (e.g. ``'engineer'``).
        version: Semantic version string (e.g. ``'1.0.0'``).
        persona: One-line character description for the role.
        specialty: Domain tags (e.g. ``['python', 'tdd']``).
        capabilities: Permitted action identifiers.
        constraints: Behavioral rules the worker must follow.
        success_criteria: Conditions defining task completion.
        eu_budget: Maximum Execution Units per session (default ``100.0``).
        source_path: Filesystem path the role was loaded from.
        body: Markdown body text below the YAML frontmatter.
    """

    role_id: str
    version: str
    persona: str
    specialty: list[str] = field(default_factory=list)
    capabilities: list[str] = field(default_factory=list)
    constraints: list[str] = field(default_factory=list)
    success_criteria: list[str] = field(default_factory=list)
    eu_budget: float = 100.0
    owner_id: str = ""
    avatar_type: str = ""
    permissions: dict[str, Any] = field(default_factory=dict)
    assembly_contract: dict[str, Any] = field(default_factory=dict)
    source_path: Path | None = None
    body: str = ""

    def to_assembly_contract(self) -> dict[str, Any]:
        """Return the normalized assembly contract view for this role."""
        return {
            "identity_profile": dict(self.assembly_contract.get("identity_profile", {})),
            "persona_profile": dict(self.assembly_contract.get("persona_profile", {})),
            "skill_bundle": list(self.assembly_contract.get("skill_bundle", [])),
            "tool_bundle": list(self.assembly_contract.get("tool_bundle", [])),
            "memory_mounts": list(self.assembly_contract.get("memory_mounts", [])),
            "governance": dict(self.assembly_contract.get("governance", {})),
        }


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------


class RoleRegistry:
    """Discovers and caches agent roles from built-in and user directories.

    Resolution order:
    1. Built-in roles at ``built_in_dir`` (default: ``roles/`` relative to CWD).
    2. User roles at ``user_dir`` (default: ``~/.sharedbrain/roles/``).

    User roles with the same ``role_id`` as a built-in role **override** the
    built-in entry.
    """

    def __init__(
        self,
        built_in_dir: Path | None = None,
        user_dir: Path | None = None,
    ) -> None:
        self._built_in_dir: Path = built_in_dir if built_in_dir is not None else BUILT_IN_ROLES_DIR
        self._user_dir: Path = user_dir if user_dir is not None else USER_ROLES_DIR
        self._roles: dict[str, AgentRole] = {}
        self._loaded: bool = False

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def load(self) -> None:
        """Scan both dirs, load all ``.md`` and ``.yaml`` role files.

        Built-in roles are loaded first; user roles with matching ``role_id``
        values overwrite them.  Files that cannot be parsed are silently
        skipped.
        """
        for source_dir in (self._built_in_dir, self._user_dir):
            if not source_dir.exists():
                continue
            # Load both .md and .yaml files
            for ext in ("*.md", "*.yaml", "*.yml"):
                for path in sorted(source_dir.glob(ext)):
                    role = self._parse_role_file(path)
                    if role is None:
                        continue
                    if role.role_id in self._roles and source_dir == self._built_in_dir:
                        # Will be overridden by user dir in a later iteration
                        pass
                    self._roles[role.role_id] = role
                    _log.debug("Loaded role %r from %s", role.role_id, path)
        self._loaded = True

    def get(self, role_id: str) -> AgentRole | None:
        """Return the role with *role_id*, or ``None`` if not found.

        Triggers :meth:`load` on first call if the registry has not been
        loaded yet.
        """
        if not self._loaded:
            self.load()
        return self._roles.get(role_id)

    def list_all(self) -> list[AgentRole]:
        """Return all loaded roles sorted alphabetically by ``role_id``."""
        if not self._loaded:
            self.load()
        return sorted(self._roles.values(), key=lambda r: r.role_id)

    def reload(self) -> None:
        """Force a full reload from disk (hot-reload support)."""
        self._roles.clear()
        self._loaded = False
        self.load()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @classmethod
    def _parse_role_file(cls, path: Path) -> AgentRole | None:
        """Parse a role Markdown file with YAML frontmatter.

        Returns ``None`` when the file cannot be read or the frontmatter
        cannot be parsed (errors are logged at DEBUG level).
        """
        try:
            content = path.read_text(encoding="utf-8")
            fm, body = _parse_frontmatter(content)
            if not fm and path.suffix in {".yaml", ".yml"}:
                fm = _parse_yaml_document(content)
                body = ""
            if not fm:
                _log.debug("No frontmatter found in %s — skipping", path)
                return None
            identity = fm.get("identity", {}) if isinstance(fm.get("identity"), dict) else {}
            permissions = (
                fm.get("permissions", {}) if isinstance(fm.get("permissions"), dict) else {}
            )
            mounts = fm.get("mounts", {}) if isinstance(fm.get("mounts"), dict) else {}
            level_system = (
                fm.get("level_system", {}) if isinstance(fm.get("level_system"), dict) else {}
            )
            xp_rules = fm.get("xp_rules", {}) if isinstance(fm.get("xp_rules"), dict) else {}
            role_id = fm.get("role_id") or identity.get("role_id")
            if not role_id:
                _log.debug("Missing role_id in %s — skipping", path)
                return None
            persona = fm.get("persona") or identity.get("persona", "")
            capabilities = (
                fm.get("capabilities")
                or identity.get("capabilities")
                or []
            )
            constraints = fm.get("constraints", [])
            eu_budget = fm.get("eu_budget")
            if eu_budget is None:
                eu_budget = (
                    permissions.get("resource_quota", {}).get("eu_budget", 100.0)
                    if isinstance(permissions.get("resource_quota"), dict)
                    else 100.0
                )
            return AgentRole(
                role_id=str(role_id),
                version=str(fm.get("version", "1.0.0")),
                persona=str(persona),
                specialty=_as_str_list(fm.get("specialty", [])),
                capabilities=_as_str_list(capabilities),
                constraints=_as_str_list(constraints),
                success_criteria=_as_str_list(fm.get("success_criteria", [])),
                eu_budget=float(eu_budget),
                owner_id=str(identity.get("owner_id", identity.get("owner", ""))),
                avatar_type=str(identity.get("avatar_type", "")),
                permissions=permissions,
                assembly_contract=_build_assembly_contract(
                    role_id=str(role_id),
                    persona=str(persona),
                    capabilities=_as_str_list(capabilities),
                    constraints=_as_str_list(constraints),
                    identity=identity,
                    permissions=permissions,
                    personality=(
                        fm.get("personality", {})
                        if isinstance(fm.get("personality"), dict)
                        else {}
                    ),
                    mounts=mounts,
                    level_system=level_system,
                    xp_rules=xp_rules,
                ),
                source_path=path,
                body=body,
            )
        except (ValueError, TypeError, KeyError) as exc:
            _log.debug("Failed to parse role file %s: %s", path, exc)
            return None


# ---------------------------------------------------------------------------
# Frontmatter parser
# ---------------------------------------------------------------------------


def _parse_frontmatter(content: str) -> tuple[dict, str]:
    """Extract YAML frontmatter and body from markdown content.

    Supports the ``---\\n...\\n---\\n`` delimiter convention.

    Returns:
        A ``(frontmatter_dict, body_string)`` tuple.  Returns ``({}, content)``
        when no valid frontmatter block is found.
    """
    match = re.match(r"^---\n(.*?)\n---\n?(.*)", content, re.DOTALL)
    if not match:
        return {}, content
    yaml_str, body = match.group(1), match.group(2)
    try:
        import yaml  # type: ignore[import-untyped]

        parsed = yaml.safe_load(yaml_str)
        return (parsed if isinstance(parsed, dict) else {}), body.strip()
    except ImportError:
        return _manual_parse_yaml(yaml_str), body.strip()
    except (yaml.YAMLError, ValueError) as exc:
        _log.debug("YAML parse error: %s", exc)
        return {}, body.strip()


def _manual_parse_yaml(yaml_str: str) -> dict:
    """Minimal YAML parser for simple key: value and list structures.

    Handles:
    - Scalar values: ``key: value``
    - Inline lists: ``key: [a, b, c]``
    - Block lists: items starting with ``  - value``
    - Quoted strings (single or double quotes stripped)
    - Float and int coercion for numeric values
    """
    result: dict = {}
    lines = yaml_str.splitlines()
    current_key: str | None = None
    current_list: list[str] | None = None

    for line in lines:
        # Block list item
        if line.startswith("  - ") or line.startswith("- "):
            item = line.lstrip(" -").strip().strip("\"'")
            if current_list is not None:
                current_list.append(item)
            continue

        # Key: value line
        if ":" in line and not line.startswith(" "):
            # Flush previous list
            if current_key is not None and current_list is not None:
                result[current_key] = current_list
                current_list = None

            key, _, raw_val = line.partition(":")
            key = key.strip()
            raw_val = raw_val.strip()

            if raw_val.startswith("[") and raw_val.endswith("]"):
                # Inline list: [a, b, c]
                inner = raw_val[1:-1]
                items = [x.strip().strip("\"'") for x in inner.split(",") if x.strip()]
                result[key] = items
                current_key = None
            elif raw_val == "" or raw_val is None:
                # Start of a block list
                current_key = key
                current_list = []
            else:
                # Scalar
                val: object = raw_val.strip("\"'")
                # Coerce numerics
                try:
                    val = int(raw_val)  # type: ignore[assignment]
                except ValueError:
                    try:
                        val = float(raw_val)  # type: ignore[assignment]
                    except ValueError:
                        pass
                result[key] = val
                current_key = None

    # Flush trailing list
    if current_key is not None and current_list is not None:
        result[current_key] = current_list

    return result


def _parse_yaml_document(content: str) -> dict:
    """Parse a plain YAML document used by role template files."""
    normalized = content.strip()
    if normalized.startswith("---"):
        normalized = normalized[3:].lstrip()
    try:
        import yaml  # type: ignore[import-untyped]

        parsed = yaml.safe_load(normalized)
        return parsed if isinstance(parsed, dict) else {}
    except ImportError:
        return _manual_parse_yaml(normalized)
    except Exception as exc:  # noqa: BLE001
        _log.debug("YAML document parse error: %s", exc)
        return {}


def _as_str_list(value: object) -> list[str]:
    """Coerce *value* to a ``list[str]``, returning ``[]`` for unexpected types."""
    if isinstance(value, list):
        return [str(item) for item in value]
    if isinstance(value, str):
        return [value]
    return []


def _build_assembly_contract(
    *,
    role_id: str,
    persona: str,
    capabilities: list[str],
    constraints: list[str],
    identity: dict[str, Any],
    permissions: dict[str, Any],
    personality: dict[str, Any],
    mounts: dict[str, Any],
    level_system: dict[str, Any],
    xp_rules: dict[str, Any],
) -> dict[str, Any]:
    """Normalize flat and nested role formats into one assembly surface."""
    identity_profile = {
        "role_id": role_id,
        "name": identity.get("name", role_id),
        "persona": persona,
        "avatar_type": identity.get("avatar_type", ""),
        "owner_id": identity.get("owner_id", identity.get("owner", "")),
        "ttl": identity.get("ttl"),
        "created": identity.get("created", ""),
    }
    persona_profile = {"persona": persona}
    if personality:
        persona_profile.update(personality)
    tool_bundle = _as_str_list(permissions.get("allowed_operations", []))
    memory_mounts = _as_str_list(mounts.get("memory", []))
    governance = {
        "constraints": constraints,
        "access_level": permissions.get("access_level"),
        "domain_access": _as_str_list(permissions.get("domain_access", [])),
        "resource_quota": (
            permissions.get("resource_quota", {})
            if isinstance(permissions.get("resource_quota"), dict)
            else {}
        ),
        "level_system": level_system,
        "xp_rules": xp_rules,
    }
    return {
        "identity_profile": identity_profile,
        "persona_profile": persona_profile,
        "skill_bundle": capabilities,
        "tool_bundle": tool_bundle,
        "memory_mounts": memory_mounts,
        "governance": governance,
    }


# ---------------------------------------------------------------------------
# Global singleton
# ---------------------------------------------------------------------------

_registry: RoleRegistry | None = None


def get_role_registry() -> RoleRegistry:
    """Return (and lazily initialise) the process-level :class:`RoleRegistry` singleton."""
    global _registry  # noqa: PLW0603

    # Try DI container first
    if HAS_DI_CONTAINER:
        try:
            container = DIContainer.get_instance()
            if container.is_registered(RoleRegistry):
                return container.resolve(RoleRegistry)
            # Register and return
            container.register_singleton(RoleRegistry, RoleRegistry)
            registry = container.resolve(RoleRegistry)
            registry.load()
            _registry = registry  # Keep global reference for compatibility
            return registry
        except Exception:  # noqa: BLE001
            # Fall back to global singleton on error
            pass

    # Legacy global singleton implementation
    if _registry is None:
        _registry = RoleRegistry()
        _registry.load()
    return _registry
