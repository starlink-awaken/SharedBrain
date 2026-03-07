#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2-Immunity
Constraint: "[!!] Scanner interface - modification requires architecture review"
Summary: Scanner protocol and base class for governance platform
Tags:
- governance
- scanner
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

from .. import Issue, ScanContext


@runtime_checkable
class Scanner(Protocol):
    """Protocol for governance scanners."""

    def scan(self, context: ScanContext) -> list[Issue]:
        """Scan codebase and return issues."""
        ...

    def get_severity(self, issue: Issue) -> str:
        """Determine issue severity."""
        ...

    def get_name(self) -> str:
        """Get scanner name."""
        ...


class BaseScanner(ABC):
    """Base class for scanners with common functionality."""

    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def _do_scan(self, context: ScanContext) -> list[Issue]:
        """Implementation-specific scan logic."""
        ...

    def scan(self, context: ScanContext) -> list[Issue]:
        """Scan and return issues."""
        issues = self._do_scan(context)
        # Set scanner name on all issues
        for issue in issues:
            issue.scanner = self.get_name()
        return issues

    def get_severity(self, issue: Issue) -> str:
        """Default severity implementation - override if needed."""
        return issue.severity

    def get_name(self) -> str:
        """Get scanner name."""
        return self.name

    def should_scan_file(self, file_path: str, context: ScanContext) -> bool:
        """Determine if a file should be scanned."""
        # If changed_files is specified, only scan those
        if context.changed_files:
            return file_path in context.changed_files
        return True
