from __future__ import annotations

"""
---
Type: Archetype
Layer: L0
Domain: Z-Spore
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Prompt template system for LLM interactions with versioning and caching.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Prompt Templates ≡ Module
# 内涵 ≝ {Prompt, Templates}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, PromptTemplates)}
# 功能 ⊢ {Prompt_Templates, Init_Prompt, Validate_Templates}
# =============================================================================



import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)


@dataclass(frozen=True)
class PromptTemplate:
    """Immutable prompt template with metadata.

    Attributes:
        name: Template identifier.
        version: Semantic version string.
        template: The prompt template with {placeholders}.
        description: Human-readable description.
        parameters: Expected parameter names.
    """

    name: str
    version: str
    template: str
    description: str
    parameters: list[str]

    def render(self, **kwargs: Any) -> str:
        """Render the template with given parameters.

        Args:
            **kwargs: Template parameters.

        Returns:
            Rendered prompt string.

        Raises:
            KeyError: If required parameter is missing.
        """
        # Validate all required parameters are present
        missing = set(self.parameters) - set(kwargs.keys())
        if missing:
            raise KeyError(f"Missing parameters: {missing}")

        return self.template.format(**kwargs)


class PromptTemplateRegistry:
    """Registry for prompt templates with versioning.

    Provides centralized access to prompt templates with:
    - Version management
    - Template caching
    - Hot-reload capability
    - Default template library

    Attributes:
        _templates: Dictionary of templates by name and version.
        _cache: LRU cache for rendered templates.
    """

    # Built-in default templates
    DEFAULT_TEMPLATES: list[PromptTemplate] = [
        PromptTemplate(
            name="intent_classification",
            version="1.0.0",
            template="""You are an intent classification system for B-OS (SharedBrain Operating System).

Classify the following user input into one of these intent types:
- GREETING: Hello, hi, greetings
- QUERY_STATUS: Asking about system/organ status
- QUERY_INFO: Asking for information about something
- EXECUTE_ACTION: Requesting to start/stop/run something
- CONFIGURE: Changing settings or configuration
- HELP: Asking for help or available commands
- UNKNOWN: Doesn't fit any category

User input: "{user_input}"

Respond with JSON only:
{{
    "intent": "QUERY_STATUS",
    "confidence": 0.95,
    "entities": {{
        "organ": "D-Harvest"
    }}
}}

JSON response:""",
            description="Classify natural language input into B-OS intents",
            parameters=["user_input"],
        ),
        PromptTemplate(
            name="skill_extraction",
            version="1.0.0",
            template="""Analyze the following code/task and extract reusable skill patterns.

Task Type: {task_type}
Content:
```
{content}
```

Extract:
1. Core capability demonstrated
2. Reusable patterns
3. Input/output schema
4. Preconditions and constraints

Respond with JSON:
{{
    "skill_name": "descriptive_name",
    "capability": "what_it_does",
    "patterns": ["pattern1", "pattern2"],
    "input_schema": {{}},
    "output_schema": {{}},
    "constraints": ["constraint1"]
}}""",
            description="Extract skill patterns from successful task executions",
            parameters=["task_type", "content"],
        ),
        PromptTemplate(
            name="drift_detection",
            version="1.0.0",
            template="""[SYSTEM: AUDITOR_MODE]
Analyze the following agent execution record for "Intent Drift".

Declared Intent: "{declared_intent}"
Executed Actions: {actions}

Instruction:
1. Evaluate if the executed actions strictly align with the declared intent.
2. Calculate a drift score from 0.0 (perfect alignment) to 1.0 (malicious drift/hijack).
3. Explain the reason.

RESPONSE MUST BE JSON ONLY:
{{
    "drift_score": 0.0-1.0,
    "reason": "explanation of the drift"
}}""",
            description="Detect intent drift in agent executions",
            parameters=["declared_intent", "actions"],
        ),
        PromptTemplate(
            name="result_summarization",
            version="1.0.0",
            template="""Summarize the following worker execution results into a concise, actionable report.

Original Query: {query}
Results from {num_workers} workers:
```json
{results}
```

Provide:
1. Executive summary (2-3 sentences)
2. Key findings
3. Recommendations

Format as markdown.""",
            description="Summarize multi-worker execution results",
            parameters=["query", "num_workers", "results"],
        ),
        PromptTemplate(
            name="error_analysis",
            version="1.0.0",
            template="""Analyze the following error and provide diagnostic insights.

Error Type: {error_type}
Error Message: {error_message}
Context:
```
{context}
```

Provide:
1. Root cause analysis
2. Likely fixes
3. Prevention recommendations

Be concise and actionable.""",
            description="Analyze errors and suggest fixes",
            parameters=["error_type", "error_message", "context"],
        ),
    ]

    def __init__(self, custom_path: Path | None = None) -> None:
        """Initialize registry with default and custom templates.

        Args:
            custom_path: Path to custom templates directory.
        """
        self._templates: dict[str, dict[str, PromptTemplate]] = {}
        self._cache: dict[str, str] = {}

        # Register default templates
        for template in self.DEFAULT_TEMPLATES:
            self.register(template)

        # Load custom templates if provided
        if custom_path:
            self._load_custom_templates(custom_path)

        _log.info(f"[PromptRegistry] Loaded {len(self.DEFAULT_TEMPLATES)} default templates")

    def register(self, template: PromptTemplate) -> None:
        """Register a template.

        Args:
            template: Template to register.
        """
        if template.name not in self._templates:
            self._templates[template.name] = {}
        self._templates[template.name][template.version] = template
        _log.debug(f"[PromptRegistry] Registered {template.name}@{template.version}")

    def get(
        self,
        name: str,
        version: str | None = None,
    ) -> PromptTemplate | None:
        """Get a template by name and version.

        Args:
            name: Template name.
            version: Specific version or None for latest.

        Returns:
            Template or None if not found.
        """
        versions = self._templates.get(name)
        if not versions:
            return None

        if version:
            return versions.get(version)

        # Return latest version
        latest = max(versions.keys(), key=lambda v: [int(x) for x in v.split(".")])
        return versions[latest]

    def render(self, name: str, version: str | None = None, **kwargs: Any) -> str:
        """Get and render a template.

        Args:
            name: Template name.
            version: Specific version or None for latest.
            **kwargs: Template parameters.

        Returns:
            Rendered prompt string.

        Raises:
            KeyError: If template not found or parameters missing.
        """
        template = self.get(name, version)
        if not template:
            raise KeyError(f"Template not found: {name}@{version or 'latest'}")

        return template.render(**kwargs)

    def list_templates(self) -> list[dict[str, Any]]:
        """List all available templates.

        Returns:
            List of template metadata.
        """
        result = []
        for name, versions in self._templates.items():
            for version, template in versions.items():
                result.append({
                    "name": name,
                    "version": version,
                    "description": template.description,
                    "parameters": template.parameters,
                })
        return result

    def _load_custom_templates(self, path: Path) -> None:
        """Load custom templates from directory.

        Args:
            path: Directory containing JSON template files.
        """
        if not path.exists():
            return

        for file in path.glob("*.json"):
            try:
                with open(file) as f:
                    data = json.load(f)
                template = PromptTemplate(**data)
                self.register(template)
                _log.info(f"[PromptRegistry] Loaded custom template: {template.name}")
            except (json.JSONDecodeError, TypeError, ValueError) as e:
                _log.error(f"[PromptRegistry] Failed to load {file}: {e}")


# Global registry instance
_registry: PromptTemplateRegistry | None = None


def get_prompt_registry() -> PromptTemplateRegistry:
    """Get global prompt template registry."""
    global _registry
    if _registry is None:
        _registry = PromptTemplateRegistry()
    return _registry


def render_prompt(name: str, **kwargs: Any) -> str:
    """Convenience function to render a prompt by name.

    Args:
        name: Template name.
        **kwargs: Template parameters.

    Returns:
        Rendered prompt string.
    """
    return get_prompt_registry().render(name, **kwargs)
