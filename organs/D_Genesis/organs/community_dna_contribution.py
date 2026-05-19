from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Domain: D-Genesis
Summary: 'Community DNA Contribution - Structured workflow for DNA rule contributions'
Tags: [dna, contribution, community, mutation, governance]
Authority: organs/D-Genesis/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Genesis_Organ ≡ Community_DNA_Contribution
# 内涵 ≝ {Propose, Validate, Mutate, Crystallize}
# 外延 ≝ {c | c ∈ D-Genesis ∧ manages(c, DNA_Contributions)}
# 功能 ⊢ {Rule_Proposals, Mutation_Testing, Impact_Analysis, Governance}
# =============================================================================
import logging
import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any

import yaml

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Genesis.organs.genome_extension_gateway import (
    get_genome_extension_gateway,
)

_log = logging.getLogger(__name__)


class DNARuleType(Enum):
    """Types of DNA rules."""

    AXIOM = "axiom"           # Fundamental system axioms
    PRINCIPLE = "principle"   # Design principles
    CONSTRAINT = "constraint" # System constraints
    PROTOCOL = "protocol"     # Interaction protocols
    STANDARD = "standard"     # Implementation standards


@dataclass
class DNARuleTemplate:
    """Template for DNA rule contribution."""

    rule_type: DNARuleType
    title: str
    description: str
    rationale: str
    implications: list[str]
    examples: list[str]
    related_rules: list[str]


class CommunityDNAContribution(BaseMembrane):
    """
    Community DNA Contribution - Structured workflow for DNA contributions.

    Features:
    - DNA rule templates
    - Impact analysis
    - Mutation testing integration
    - Governance workflow
    """

    # DNA naming convention
    DNA_NAME_PATTERN = re.compile(
        r"^R(?P<ring>\d+)-(?P<status>ACT|HER|ARC)-(?P<domain>[A-Z]+)-(?P<name>[a-z_]+)$"
    )

    # Valid domains for DNA rules
    VALID_DOMAINS = [
        "SYS",  # System
        "MEM",  # Memory
        "ECO",  # Economy
        "IMM",  # Immunity
        "EXE",  # Execution
        "EXC",  # Excretion
        "GEN",  # Genesis
        "GOV",  # Governance
    ]

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Genesis/organs/community_dna_contribution.py")

        self._gateway = get_genome_extension_gateway()
        self._dna_base = Path("nucleus/Z-Spore/dna")

    def generate_rule_template(
        self,
        rule_type: DNARuleType,
        title: str,
        domain: str,
        ring: int = 2,
    ) -> str:
        """
        Generate a DNA rule template.

        Args:
            rule_type: Type of rule
            title: Rule title
            domain: Domain code (e.g., 'SYS', 'MEM')
            ring: Protection ring (0-5)

        Returns:
            Markdown content for the rule
        """
        template = f"""---
Type: {rule_type.value.capitalize()}
Status: PROPOSED
Version: 1.0.0
Owner: @Contributor
Layer: L{ring}
Constraint: '[!!]'
Summary: '{title}'
Tags: [dna, {rule_type.value}, {domain.lower()}]
Authority: nucleus/Z-Spore/dna/
---

# {title}

## Statement

[Clear, concise statement of the rule]

## Rationale

[Why this rule exists - the problem it solves]

## Implications

### For System Design
- [Implication 1]
- [Implication 2]

### For Implementation
- [Implementation guidance]

### For Evolution
- [How this rule affects future changes]

## Examples

### ✅ Compliant
```
[Example of compliant code/design]
```

### ❌ Non-Compliant
```
[Example of non-compliant code/design]
```

## Related Rules

- [Link to related DNA rules]

## Evolution History

- **v1.0.0** (PROPOSED): Initial proposal

---

*This rule was proposed through the Community DNA Contribution system*
"""

        return template

    def validate_rule_format(self, rule_content: str) -> tuple[bool, list[str]]:
        """
        Validate DNA rule format.

        Returns:
            (is_valid, list of issues)
        """
        issues = []

        # Check YAML frontmatter
        if not rule_content.startswith("---"):
            issues.append("Missing YAML frontmatter")
            return False, issues

        # Split frontmatter and content
        parts = rule_content.split("---", 2)
        if len(parts) < 3:
            issues.append("Invalid format: missing frontmatter or content")
            return False, issues

        # Parse YAML
        try:
            metadata = yaml.safe_load(parts[1])
        except yaml.YAMLError as e:
            issues.append(f"Invalid YAML: {e}")
            return False, issues

        # Check required fields
        required = ["Type", "Status", "Owner", "Layer"]
        for field in required:
            if field not in metadata:
                issues.append(f"Missing required field: {field}")

        # Check Type is valid
        if metadata.get("Type"):
            valid_types = ["Axiom", "Principle", "Constraint", "Protocol", "Standard"]
            if metadata["Type"] not in valid_types:
                issues.append(f"Invalid Type: {metadata['Type']}")

        # Check Status is valid
        if metadata.get("Status"):
            valid_status = ["PROPOSED", "DRAFT", "ACTIVE", "HERITAGE", "ARCHIVED"]
            if metadata["Status"] not in valid_status:
                issues.append(f"Invalid Status: {metadata['Status']}")

        # Check Layer is valid
        if metadata.get("Layer") is not None:
            if not isinstance(metadata["Layer"], int) or metadata["Layer"] < 0 or metadata["Layer"] > 5:
                issues.append(f"Invalid Layer: {metadata['Layer']}")

        return len(issues) == 0, issues

    def analyze_impact(self, rule_content: str) -> dict[str, Any]:
        """
        Analyze the impact of a proposed DNA rule.

        Returns:
            Impact analysis report
        """
        impact = {
            "scope": "unknown",
            "affected_domains": [],
            "breaking_changes": False,
            "migration_required": False,
            "risk_level": "low",
            "estimated_review_time": "1 week",
        }

        # Parse rule
        parts = rule_content.split("---", 2)
        if len(parts) < 3:
            return impact

        try:
            metadata = yaml.safe_load(parts[1])
        except yaml.YAMLError:
            return impact

        # Analyze scope based on Layer
        layer = metadata.get("Layer")
        if layer is not None:
            if layer == 0:
                impact["scope"] = "fundamental"
                impact["risk_level"] = "critical"
                impact["estimated_review_time"] = "1 month"
            elif layer == 1:
                impact["scope"] = "architectural"
                impact["risk_level"] = "high"
                impact["estimated_review_time"] = "2 weeks"
            elif layer == 2:
                impact["scope"] = "domain"
                impact["risk_level"] = "medium"
            else:
                impact["scope"] = "organ"
                impact["risk_level"] = "low"

        # Analyze constraint level
        constraint = metadata.get("Constraint", "")
        if "[!!]" in constraint:
            impact["breaking_changes"] = True
            impact["risk_level"] = "high"

        # Extract affected domains from content
        content = parts[2].lower()
        domain_keywords = {
            "memory": "D-Memory",
            "economy": "D-Economy",
            "immunity": "D-Immunity",
            "execution": "D-Execution",
            "genesis": "D-Genesis",
            "governance": "D-Governance",
        }

        for keyword, domain in domain_keywords.items():
            if keyword in content:
                impact["affected_domains"].append(domain)

        # Check for migration indicators
        if "migration" in content or "deprecat" in content:
            impact["migration_required"] = True

        return impact

    def check_conflicts(self, rule_content: str) -> list[dict[str, Any]]:
        """
        Check for conflicts with existing DNA rules.

        Returns:
            List of potential conflicts
        """
        conflicts = []

        # Parse proposed rule
        parts = rule_content.split("---", 2)
        if len(parts) < 3:
            return conflicts

        try:
            metadata = yaml.safe_load(parts[1])
        except yaml.YAMLError:
            return conflicts

        # Get proposed rule type and domain
        rule_type = metadata.get("Type", "").lower()

        # Scan existing DNA rules
        if self._dna_base.exists():
            for dna_file in self._dna_base.glob("*.md"):
                try:
                    existing_content = dna_file.read_text()
                    existing_parts = existing_content.split("---", 2)
                    if len(existing_parts) >= 3:
                        existing_metadata = yaml.safe_load(existing_parts[1])

                        # Check for similar rules
                        if existing_metadata.get("Type", "").lower() == rule_type:
                            # Simple similarity check
                            proposed_keywords = set(parts[2].lower().split())
                            existing_keywords = set(existing_parts[2].lower().split())
                            similarity = len(proposed_keywords & existing_keywords) / len(proposed_keywords | existing_keywords)

                            if similarity > 0.7:
                                conflicts.append({
                                    "file": str(dna_file),
                                    "title": existing_metadata.get("Summary", "Unknown"),
                                    "similarity": similarity,
                                    "reason": "High semantic similarity",
                                })
                except (OSError, TypeError, ValueError, yaml.YAMLError, ZeroDivisionError) as e:
                    _log.debug("Failed to check %s: %s", dna_file, e)

        return conflicts

    def submit_dna_rule(
        self,
        contributor_id: str,
        rule_content: str,
        rationale: str,
    ) -> object:
        """
        Submit a DNA rule for community review.

        Args:
            contributor_id: Contributor ID
            rule_content: Full rule content (with YAML frontmatter)
            rationale: Detailed rationale

        Returns:
            ContributionProposal
        """
        # Validate format first
        is_valid, issues = self.validate_rule_format(rule_content)
        if not is_valid:
            raise ValueError(f"Invalid rule format: {'; '.join(issues)}")

        # Analyze impact
        impact = self.analyze_impact(rule_content)

        # Check conflicts
        conflicts = self.check_conflicts(rule_content)
        if conflicts:
            _log.warning("Potential conflicts detected: %s", conflicts)

        # Write to temp file
        temp_dir = Path(".runtime/dna_proposals")
        temp_dir.mkdir(parents=True, exist_ok=True)

        # Extract title for filename
        parts = rule_content.split("---", 2)
        metadata = yaml.safe_load(parts[1])
        title = metadata.get("Summary", "untitled")
        name = title.lower().replace(" ", "_")[:50]

        temp_file = temp_dir / f"dna_{name}.md"
        temp_file.write_text(rule_content)

        # Submit to gateway
        proposal = self._gateway.submit_dna_rule(
            contributor_id=contributor_id,
            rule_file=temp_file,
            description=title,
            rationale=rationale,
        )

        # Add impact analysis to metadata
        proposal.metadata["impact_analysis"] = impact
        proposal.metadata["conflicts"] = conflicts

        return proposal

    def get_dna_templates(self) -> dict[str, str]:
        """Get available DNA rule templates."""
        templates = {}

        for rule_type in DNARuleType:
            templates[rule_type.value] = self.generate_rule_template(
                rule_type=rule_type,
                title=f"Example {rule_type.value.capitalize()}",
                domain="SYS",
            )

        return templates

    # Expose DNARuleType for convenience
    DNARuleType = DNARuleType

    def get_naming_guidelines(self) -> dict[str, Any]:
        """Get DNA naming guidelines."""
        return {
            "pattern": "R{ring}-{status}-{domain}-{name}.md",
            "components": {
                "ring": "Protection ring (0-5)",
                "status": "ACT (active), HER (heritage), ARC (archived)",
                "domain": "SYS, MEM, ECO, IMM, EXE, EXC, GEN, GOV",
                "name": "Descriptive name in snake_case",
            },
            "examples": [
                "R0-ACT-SYS-microkernel_fractal_axiom.md",
                "R2-ACT-ECO-nectar_resource_model.md",
                "R3-ACT-EXE-worker_lifecycle_protocol.md",
            ],
            "constraints": [
                "Ring 0-1: Requires @Prime approval",
                "Ring 2-3: Standard review process",
                "Ring 4-5: Domain owner approval",
            ],
        }

    def list_active_rules(self, domain: str | None = None) -> list[dict[str, Any]]:
        """List active DNA rules."""
        rules = []

        if not self._dna_base.exists():
            return rules

        for dna_file in self._dna_base.glob("*.md"):
            try:
                content = dna_file.read_text()
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    metadata = yaml.safe_load(parts[1])

                    # Filter by domain if specified
                    if domain:
                        filename = dna_file.stem
                        if f"-{domain}-" not in filename:
                            continue

                    rules.append({
                        "file": dna_file.name,
                        "title": metadata.get("Summary", "Unknown"),
                        "type": metadata.get("Type", "Unknown"),
                        "status": metadata.get("Status", "Unknown"),
                        "layer": metadata.get("Layer", "Unknown"),
                        "owner": metadata.get("Owner", "Unknown"),
                    })
            except (OSError, TypeError, ValueError, yaml.YAMLError) as e:
                _log.debug("Failed to parse %s: %s", dna_file, e)

        return sorted(rules, key=lambda r: r["file"])


# Singleton
contribution_instance: CommunityDNAContribution | None = None


def get_community_dna_contribution() -> CommunityDNAContribution:
    """Get singleton instance."""
    global contribution_instance
    if contribution_instance is None:
        contribution_instance = CommunityDNAContribution()
    return contribution_instance
