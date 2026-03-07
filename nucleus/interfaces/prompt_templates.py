from __future__ import annotations

"""
---
Type: interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer-WS-F'
Layer: nucleus/interfaces
Constraint: '[!!] PROMPT_TEMPLATE_VERSIONING'
Summary: 'Versioned prompt template registry with A/B support and 3 built-in templates.'
Authority: nucleus/Z-Microkernel/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# PromptTemplateRegistry ≡ Module
# 内涵 ≝ {Register, Resolve, Render, Version}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, PromptTemplateRegistry)}
# 功能 ⊢ {Register_Template, Get_Template, Render_Template, List_Templates}
# =============================================================================

import logging
import re
from dataclasses import dataclass, field
from typing import Any

_log = logging.getLogger(__name__)


@dataclass
class PromptTemplate:
    """A versioned, named prompt template with variable slots."""

    name: str
    version: str          # semver: "1.0.0"
    template: str         # e.g. "You are a {role}. Task: {task}"
    variables: list[str]  # required variable names
    tags: list[str] = field(default_factory=list)
    active: bool = True


class TemplateRenderError(ValueError):
    """Raised when required template variables are missing."""


class PromptTemplateRegistry:
    """Registry of versioned prompt templates.

    Supports registration, versioned retrieval, rendering with variable
    substitution, and listing.  Latest active version is resolved
    automatically when ``version`` is omitted.
    """

    def __init__(self) -> None:
        # Nested dict: name → { version_str → PromptTemplate }
        self._templates: dict[str, dict[str, PromptTemplate]] = {}

    # ------------------------------------------------------------------
    # Mutation
    # ------------------------------------------------------------------

    def register(self, template: PromptTemplate) -> None:
        """Register *template*.

        Overwrites an existing entry with the same name + version.
        """
        bucket = self._templates.setdefault(template.name, {})
        bucket[template.version] = template
        _log.debug("Registered template '%s' v%s", template.name, template.version)

    # ------------------------------------------------------------------
    # Query
    # ------------------------------------------------------------------

    def get(
        self,
        name: str,
        *,
        version: str | None = None,
    ) -> PromptTemplate | None:
        """Return a specific template.

        If *version* is ``None``, the latest active version is returned.
        Returns ``None`` if the template (or requested version) is not found.
        """
        if version is not None:
            return self._templates.get(name, {}).get(version)
        return self.get_active(name)

    def get_active(self, name: str) -> PromptTemplate | None:
        """Return the latest *active* version of *name*, or ``None``."""
        bucket = self._templates.get(name)
        if not bucket:
            return None
        active = [t for t in bucket.values() if t.active]
        if not active:
            return None
        # Sort by semver tuple, return highest
        return max(active, key=lambda t: _parse_semver(t.version))

    def list_templates(self) -> list[PromptTemplate]:
        """Return all registered templates (all versions, all names)."""
        result: list[PromptTemplate] = []
        for bucket in self._templates.values():
            result.extend(bucket.values())
        return result

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def render(
        self,
        name: str,
        variables: dict[str, Any],
        *,
        version: str | None = None,
    ) -> str:
        """Render template *name* with *variables*.

        Raises:
            KeyError: If *name* is not registered.
            TemplateRenderError: If required variables are missing.
        """
        template = self.get(name, version=version)
        if template is None:
            raise KeyError(
                f"Template '{name}'"
                + (f" v{version}" if version else "")
                + " not found in registry."
            )
        missing = [v for v in template.variables if v not in variables]
        if missing:
            raise TemplateRenderError(
                f"Template '{name}' requires variables {missing!r} "
                f"but they were not provided. Got: {list(variables.keys())!r}"
            )
        try:
            return template.template.format(**variables)
        except KeyError as exc:
            raise TemplateRenderError(
                f"Template '{name}' references undefined variable {exc}"
            ) from exc


# ---------------------------------------------------------------------------
# Semver helper
# ---------------------------------------------------------------------------


def _parse_semver(version: str) -> tuple[int, ...]:
    """Parse a semver string like '1.2.3' into a comparable tuple."""
    match = re.match(r"^(\d+)\.(\d+)\.(\d+)", version)
    if match:
        return tuple(int(g) for g in match.groups())
    return (0, 0, 0)


# ---------------------------------------------------------------------------
# Built-in templates
# ---------------------------------------------------------------------------

BUILTIN_TEMPLATES: list[PromptTemplate] = [
    PromptTemplate(
        name="intent_classify",
        version="1.0.0",
        template=(
            "Classify the following user intent as 'simple', 'moderate', or 'complex'.\n"
            "Respond with only one word: simple, moderate, or complex.\n\n"
            "User input: {user_input}"
        ),
        variables=["user_input"],
        tags=["classification"],
    ),
    PromptTemplate(
        name="result_summarize",
        version="1.0.0",
        template=(
            "Summarize these task results in 2-3 sentences.\n"
            "Focus on outcomes, key findings, and any failures.\n\n"
            "Task ID: {task_id}\n"
            "Results (JSON):\n{results_json}"
        ),
        variables=["results_json", "task_id"],
        tags=["summarization"],
    ),
    PromptTemplate(
        name="nl_route",
        version="1.0.0",
        template=(
            "Route the following natural language query to a BOS API endpoint.\n"
            "Return a JSON object with keys: endpoint, method, params.\n\n"
            "Available endpoints:\n{available_endpoints}\n\n"
            "Query: {query}"
        ),
        variables=["query", "available_endpoints"],
        tags=["routing"],
    ),
]


# ---------------------------------------------------------------------------
# Global singleton registry pre-loaded with built-in templates
# ---------------------------------------------------------------------------

_registry = PromptTemplateRegistry()
for _t in BUILTIN_TEMPLATES:
    _registry.register(_t)


def get_default_registry() -> PromptTemplateRegistry:
    """Return the module-level registry pre-loaded with built-in templates."""
    return _registry
