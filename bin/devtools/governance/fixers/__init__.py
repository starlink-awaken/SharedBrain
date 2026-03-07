#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2-Immunity
Constraint: "[!!] Fixer interface - modification requires architecture review"
Summary: Fixer protocol and base class for governance platform
Tags:
- governance
- fixer
- protocol
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================


from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable

from .. import FixResult, Issue


@runtime_checkable
class Fixer(Protocol):
    """Protocol for governance fixers."""

    def can_fix(self, issue: Issue) -> bool:
        """Check if issue can be automatically fixed."""
        ...

    def fix(self, issue: Issue, dry_run: bool = False) -> FixResult:
        """Apply fix and return result."""
        ...

    def revert(self, fix_result: FixResult) -> bool:
        """Revert a previously applied fix."""
        ...

    def get_name(self) -> str:
        """Get fixer name."""
        ...


class BaseFixer(ABC):
    """Base class for fixers with common functionality."""

    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def _can_fix_issue(self, issue: Issue) -> bool:
        """Implementation-specific can_fix logic."""
        ...

    @abstractmethod
    def _do_fix(self, issue: Issue, dry_run: bool = False) -> FixResult:
        """Implementation-specific fix logic."""
        ...

    @abstractmethod
    def _do_revert(self, fix_result: FixResult) -> bool:
        """Implementation-specific revert logic."""
        ...

    def can_fix(self, issue: Issue) -> bool:
        """Check if issue can be automatically fixed."""
        return self._can_fix_issue(issue)

    def fix(self, issue: Issue, dry_run: bool = False) -> FixResult:
        """Apply fix and return result."""
        result = self._do_fix(issue, dry_run)
        result.fixer = self.get_name()
        return result

    def revert(self, fix_result: FixResult) -> bool:
        """Revert a previously applied fix."""
        return self._do_revert(fix_result)

    def get_name(self) -> str:
        """Get fixer name."""
        return self.name

    def validate_fix(self, fix_result: FixResult) -> bool:
        """Validate that a fix was applied correctly."""
        # Override in subclasses for custom validation
        return fix_result.success
