from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Domain: D-Genesis
Summary: 'Archetype Submission Pipeline - Community contribution workflow for archetypes'
Tags: [archetype, submission, pipeline, workflow, community]
Authority: organs/D-Genesis/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Genesis_Organ ≡ Archetype_Submission_Pipeline
# 内涵 ≝ {Collect, Validate, Transform, Submit, Track}
# 外延 ≝ {p | p ∈ D-Genesis ∧ manages(p, Submission_Workflow)}
# 功能 ⊢ {Template_Generation, Submission_Guidance, Auto_Fix, Progress_Tracking}
# =============================================================================
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Genesis.organs.genome_extension_gateway import (
    ArchetypeManifest,
    ContributionProposal,
    get_genome_extension_gateway,
)

_log = logging.getLogger(__name__)


@dataclass
class SubmissionTemplate:
    """Template for archetype submission."""

    category: str
    template_content: str
    required_fields: list[str]
    example_content: str


class ArchetypeSubmissionPipeline(BaseMembrane):
    """
    Archetype Submission Pipeline - Guided workflow for community contributions.

    Features:
    - Interactive template generation
    - Submission validation
    - Auto-fix suggestions
    - Progress tracking
    - Integration with GenomeExtensionGateway
    """

    # Valid archetype categories
    CATEGORIES = [
        "workers",
        "cells",
        "organs",
        "subsystems",
        "life",
        "consciousness",
    ]

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Genesis/organs/archetype_submission_pipeline.py")

        self._gateway = get_genome_extension_gateway()
        self._templates = self._load_templates()

    def _load_templates(self) -> dict[str, SubmissionTemplate]:
        """Load submission templates for each category."""
        templates = {}

        for category in self.CATEGORIES:
            templates[category] = SubmissionTemplate(
                category=category,
                template_content=self._generate_template(category),
                required_fields=["name", "description", "capabilities", "version"],
                example_content=self._generate_example(category),
            )

        return templates

    def _generate_template(self, category: str) -> str:
        """Generate template for a category."""
        templates = {
            "workers": """
---
Type: Archetype
Status: DRAFT
Name: {name}
Category: workers
Version: {version}
Author: {author}
---

# {name}

## Description

{description}

## Capabilities

{capabilities}

## Membrane Contract

```yaml
Input:
  - task: object
  - context: dict
Output:
  - result: object
  - status: string
Constraints:
  - max_eu: {max_eu}
  - timeout: {timeout}
```

## Implementation Template

```python
class {class_name}(UnifiedExtension):
    extension_id = "{extension_id}"
    extension_version = "{version}"
    extension_tags = {tags}

    def handle_task(self, envelope):
        # Your implementation
        pass
```
""",
            "cells": """
---
Type: Archetype
Status: DRAFT
Name: {name}
Category: cells
Version: {version}
Author: {author}
---

# {name}

## Description

{description}

## Cell Type

{cell_type}

## Lifecycle

1. Initialize
2. Activate
3. Process
4. Deactivate

## Implementation

{implementation}
""",
            "organs": """
---
Type: Archetype
Status: DRAFT
Name: {name}
Category: organs
Version: {version}
Author: {author}
---

# {name}

## Domain

{domain}

## Responsibilities

{responsibilities}

## Dependencies

{dependencies}

## Organs

{organs}
""",
        }

        return templates.get(category, templates["workers"])

    def _generate_example(self, category: str) -> str:
        """Generate example for a category."""
        examples = {
            "workers": """
Example: Text Summarizer Worker

---
Type: Archetype
Status: STABLE
Name: text-summarizer
Category: workers
Version: 1.0.0
Author: @Example
---

# Text Summarizer Worker

## Description

A worker that summarizes long text into key points.

## Capabilities

- text_summarization
- nlp
- content_analysis

## Membrane Contract

```yaml
Input:
  - text: string (max 10000 chars)
  - max_points: int (default 3)
Output:
  - summary: list[string]
  - confidence: float
Constraints:
  - max_eu: 10.0
  - timeout: 30s
```
""",
        }

        return examples.get(category, "See documentation for examples.")

    # =====================================================================
    # Public API
    # =====================================================================

    def get_template(self, category: str) -> SubmissionTemplate | None:
        """Get submission template for a category."""
        return self._templates.get(category)

    def generate_submission_package(
        self,
        category: str,
        name: str,
        description: str,
        author: str,
        **kwargs: object,
    ) -> dict[str, Any]:
        """
        Generate a complete submission package.

        Args:
            category: Archetype category
            name: Archetype name
            description: Description
            author: Author ID
            **kwargs: Additional fields

        Returns:
            Package with manifest, content, and files
        """
        template = self._templates.get(category)
        if not template:
            raise ValueError(f"Unknown category: {category}")

        # Generate manifest
        manifest = ArchetypeManifest(
            name=name,
            category=category,
            version=kwargs.get("version", "1.0.0"),
            description=description,
            author=author,
            upstream_source=kwargs.get("upstream_source", ""),
            required_capabilities=kwargs.get("capabilities", []),
            estimated_eu_cost=kwargs.get("estimated_eu_cost", 1.0),
            membrane_contract=kwargs.get("membrane_contract"),
            min_bos_version=kwargs.get("min_bos_version", "10.0.0"),
            max_bos_version=kwargs.get("max_bos_version"),
        )

        # Generate content
        content = self._fill_template(template.template_content, manifest, kwargs)

        return {
            "manifest": manifest,
            "content": content,
            "filename": f"{name}.md",
            "required_fields": template.required_fields,
            "example": template.example_content,
        }

    def _fill_template(
        self, template: str, manifest: ArchetypeManifest, kwargs: dict
    ) -> str:
        """Fill template with values."""
        return template.format(
            name=manifest.name,
            version=manifest.version,
            author=manifest.author,
            description=manifest.description,
            capabilities="\n".join(f"- {cap}" for cap in manifest.required_capabilities),
            max_eu=manifest.estimated_eu_cost,
            timeout=kwargs.get("timeout", "30s"),
            class_name=self._to_class_name(manifest.name),
            extension_id=manifest.name.lower().replace(" ", "-"),
            tags=manifest.required_capabilities,
            domain=kwargs.get("domain", manifest.category),
            responsibilities=kwargs.get("responsibilities", "- TBD"),
            dependencies=kwargs.get("dependencies", "- None"),
            organs=kwargs.get("organs", "- TBD"),
            cell_type=kwargs.get("cell_type", "Generic"),
            implementation=kwargs.get("implementation", "# Implementation placeholder — populate during archetype review."),
        )

    def _to_class_name(self, name: str) -> str:
        """Convert name to CamelCase class name."""
        return "".join(word.capitalize() for word in name.replace("-", "_").split("_"))

    def validate_submission(self, package: dict[str, Any]) -> tuple[bool, list[str]]:
        """
        Validate a submission package.

        Returns:
            (is_valid, list of issues)
        """
        issues = []
        manifest = package.get("manifest")

        if not manifest:
            issues.append("Missing manifest")
            return False, issues

        # Check required fields
        if not manifest.name:
            issues.append("Missing name")
        if not manifest.description:
            issues.append("Missing description")
        if not manifest.author:
            issues.append("Missing author")
        if not manifest.required_capabilities:
            issues.append("Missing capabilities")

        # Validate category
        if manifest.category not in self.CATEGORIES:
            issues.append(f"Invalid category: {manifest.category}")

        # Validate version
        if not self._is_valid_version(manifest.version):
            issues.append(f"Invalid version: {manifest.version}")

        return len(issues) == 0, issues

    def _is_valid_version(self, version: str) -> bool:
        """Check if version string is valid semver."""
        import re
        pattern = r"^\d+\.\d+\.\d+$"
        return bool(re.match(pattern, version))

    def auto_fix(self, package: dict[str, Any]) -> dict[str, Any]:
        """
        Auto-fix common issues in submission.

        Args:
            package: Submission package

        Returns:
            Fixed package
        """
        manifest = package.get("manifest")
        if not manifest:
            return package

        # Fix name
        if manifest.name:
            # Normalize name
            manifest.name = manifest.name.lower().replace(" ", "-").replace("_", "-")

        # Fix version
        if not manifest.version:
            manifest.version = "1.0.0"

        # Fix capabilities
        if not manifest.required_capabilities:
            manifest.required_capabilities = ["generic"]

        return package

    def submit_package(
        self,
        contributor_id: str,
        package: dict[str, Any],
        source_files: list[Path] | None = None,
    ) -> ContributionProposal:
        """
        Submit a package to the GenomeExtensionGateway.

        Args:
            contributor_id: Contributor ID
            package: Submission package
            source_files: Optional source files

        Returns:
            ContributionProposal
        """
        manifest = package.get("manifest")
        content = package.get("content")

        # Write content to temp file if no source files provided
        if not source_files:
            temp_dir = Path(".runtime/submissions")
            temp_dir.mkdir(parents=True, exist_ok=True)

            temp_file = temp_dir / package.get("filename", f"{manifest.name}.md")
            temp_file.write_text(content)
            source_files = [temp_file]

        # Submit to gateway
        return self._gateway.submit_archetype(
            contributor_id=contributor_id,
            manifest=manifest,
            source_files=source_files,
            description=manifest.description,
        )

    def get_submission_status(self, proposal_id: str) -> dict[str, Any] | None:
        """Get status of a submission."""
        proposal = self._gateway.get_proposal(proposal_id)
        if not proposal:
            return None

        return {
            "proposal_id": proposal.proposal_id,
            "status": proposal.status.value,
            "title": proposal.title,
            "contributor": proposal.contributor_id,
            "created_at": proposal.created_at,
            "updated_at": proposal.updated_at,
            "validation_score": proposal.validation_score,
            "threat_level": proposal.threat_level,
            "reviewers": proposal.reviewers,
            "review_count": len(proposal.review_comments),
        }

    def list_categories(self) -> list[dict[str, str]]:
        """List available categories with descriptions."""
        descriptions = {
            "workers": "Agent workers that perform specific tasks",
            "cells": "Basic functional units with lifecycle",
            "organs": "Complete domain organs with multiple capabilities",
            "subsystems": "Cross-domain subsystems",
            "life": "Living system components",
            "consciousness": "Cognitive and decision-making components",
        }

        return [
            {
                "name": cat,
                "description": descriptions.get(cat, ""),
            }
            for cat in self.CATEGORIES
        ]


# Singleton
pipeline_instance: ArchetypeSubmissionPipeline | None = None


def get_archetype_submission_pipeline() -> ArchetypeSubmissionPipeline:
    """Get singleton instance."""
    global pipeline_instance
    if pipeline_instance is None:
        pipeline_instance = ArchetypeSubmissionPipeline()
    return pipeline_instance
