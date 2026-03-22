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

from __future__ import annotations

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
    source_path: Path | None = None
    body: str = ""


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
            if not fm:
                _log.debug("No frontmatter found in %s — skipping", path)
                return None
            role_id = fm.get("role_id")
            if not role_id:
                _log.debug("Missing role_id in %s — skipping", path)
                return None
            return AgentRole(
                role_id=str(role_id),
                version=str(fm.get("version", "1.0.0")),
                persona=str(fm.get("persona", "")),
                specialty=_as_str_list(fm.get("specialty", [])),
                capabilities=_as_str_list(fm.get("capabilities", [])),
                constraints=_as_str_list(fm.get("constraints", [])),
                success_criteria=_as_str_list(fm.get("success_criteria", [])),
                eu_budget=float(fm.get("eu_budget", 100.0)),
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


def _as_str_list(value: object) -> list[str]:
    """Coerce *value* to a ``list[str]``, returning ``[]`` for unexpected types."""
    if isinstance(value, list):
        return [str(item) for item in value]
    if isinstance(value, str):
        return [value]
    return []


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
