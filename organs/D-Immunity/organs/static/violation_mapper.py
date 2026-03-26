"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Immunity/AGENTS.md
Layer: L3
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Violation Mapper ≡ Module
# 内涵 ≝ {Violation, Mapper}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, ViolationMapper)}
# 功能 ⊢ {Violation_Mapper, Init_Violation, Validate_Mapper}
# =============================================================================

# ---
# Type: Guard
# Status: Active
# Layer: L3
# Summary: Maps architecture violations to immunity threat levels for ImmunityGuard
# Owner: bos-core
# Version: 1.0.0
# module: violation_mapper
# organ: D-Immunity
# ---
#
# Violation Mapper Component
#
# This module provides the ViolationMapper class that maps detected architecture
# violations to threat levels and formats them for the ImmunityGuard system.
#
# Key Features:
# - Maps violations to threat levels (TL1-TL5) using GovernanceRules
# - Formats violations for ImmunityGuard.respond_to_threat() interface
# - Provides ArchitectureViolation dataclass for violation representation

import logging
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from time import time

from .governance_rules import GovernanceRules

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


_log = logging.getLogger(__name__)


@dataclass
class ArchitectureViolation:
    """Represents a detected architecture violation.

    Attributes:
        violation_id: Unique identifier for this violation (UUID)
        timestamp: Unix timestamp when violation was detected
        file_path: Path to the file containing the violation
        violation_type: Type of violation (e.g., "NUCLEUS_CONTAMINATION")
        threat_level: Threat level (TL1-TL5) assigned by governance rules
        category: Category of violation (e.g., "nucleus_purity", "test_centralization")
        description: Human-readable description of the violation
        fix_instructions: Instructions for remediating the violation
        justification: Explanation of why this threat level was assigned
        line_number: Optional line number where violation occurs
        context: Optional additional context information
    """

    violation_id: str
    timestamp: float
    file_path: Path
    violation_type: str
    threat_level: int
    category: str
    description: str
    fix_instructions: str
    justification: str
    line_number: int | None = None
    context: dict | None = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Validate violation data after initialization."""
        # Ensure threat_level is in valid range
        if not 1 <= self.threat_level <= 5:
            _log.warning(
                f"Invalid threat level {self.threat_level} for violation {self.violation_id}, "
                f"clamping to range [1, 5]"
            )
            self.threat_level = max(1, min(5, self.threat_level))

        # Ensure file_path is a Path object
        if not isinstance(self.file_path, Path):
            self.file_path = Path(self.file_path)

        # Ensure context is a dict
        if self.context is None:
            self.context = {}


class ViolationMapper(BaseMembrane):
    """Maps architecture violations to immunity threat levels.

    This class bridges the architecture validation system with the immunity
    system by mapping detected violations to threat levels and formatting
    them for ImmunityGuard.respond_to_threat().
    """

    def __init__(self, governance_rules: GovernanceRules) -> None:
        """Initialize ViolationMapper with governance rules.

        super().__init__()
        Args:
            governance_rules: GovernanceRules instance for threat level mapping
        """
        self.rules = governance_rules
        _log.info("ViolationMapper initialized")

    def map_violation(
        self,
        file_path: Path,
        violation_type: str,
        description: str,
        line_number: int | None = None,
        context: dict | None = None,
    ) -> ArchitectureViolation:
        """Map a detected violation to an ArchitectureViolation with threat level.

        This method takes raw violation data and enriches it with threat level,
        category, fix instructions, and justification from the governance rules.

        Args:
            file_path: Path to the file containing the violation
            violation_type: Type of violation (e.g., "NUCLEUS_CONTAMINATION")
            description: Human-readable description of the violation
            line_number: Optional line number where violation occurs
            context: Optional additional context information

        Returns:
            ArchitectureViolation with all fields populated
        """
        # Generate unique violation ID
        violation_id = str(uuid.uuid4())

        # Get threat level and metadata from governance rules
        threat_level = self.rules.get_threat_level(violation_type)
        category = self.rules.get_category(violation_type)
        fix_instructions = self.rules.get_fix_instructions(violation_type)
        justification = self.rules.get_justification(violation_type)

        # Create violation object
        violation = ArchitectureViolation(
            violation_id=violation_id,
            timestamp=time(),
            file_path=file_path,
            violation_type=violation_type,
            threat_level=threat_level,
            category=category,
            description=description,
            fix_instructions=fix_instructions,
            justification=justification,
            line_number=line_number,
            context=context or {},
        )

        _log.debug(
            f"Mapped violation {violation_type} in {file_path} to TL{threat_level} "
            f"(category: {category})"
        )

        return violation

    def format_for_immunity(self, violation: ArchitectureViolation) -> tuple[str, str, tuple, int]:
        """Format violation for ImmunityGuard.respond_to_threat().

        Converts an ArchitectureViolation into the format expected by
        ImmunityGuard.respond_to_threat(agent_id, event, args, threat_level).

        Args:
            violation: ArchitectureViolation to format

        Returns:
            Tuple of (agent_id, event, args, threat_level) where:
                - agent_id: "ARCHITECTURE_VALIDATOR"
                - event: violation_type (e.g., "NUCLEUS_CONTAMINATION")
                - args: tuple of (file_path, details_dict)
                - threat_level: TL1-TL5
        """
        agent_id = "ARCHITECTURE_VALIDATOR"
        event = violation.violation_type

        # Build details dictionary for args
        details = {
            "violation_id": violation.violation_id,
            "timestamp": violation.timestamp,
            "file_path": str(violation.file_path),
            "category": violation.category,
            "description": violation.description,
            "fix_instructions": violation.fix_instructions,
            "justification": violation.justification,
        }

        # Add optional fields if present
        if violation.line_number is not None:
            details["line_number"] = violation.line_number

        if violation.context:
            details["context"] = violation.context

        # Args tuple: (file_path, details)
        args = (str(violation.file_path), details)

        threat_level = violation.threat_level

        _log.debug(
            f"Formatted violation {violation.violation_id} for ImmunityGuard: "
            f"agent={agent_id}, event={event}, TL={threat_level}"
        )

        return (agent_id, event, args, threat_level)
