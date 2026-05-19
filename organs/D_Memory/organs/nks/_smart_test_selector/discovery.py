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
# Discovery ≡ Module
# 内涵 ≝ {Discovery}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Discovery)}
# 功能 ⊢ {Init_Discovery, Execute_Discovery, Validate_Discovery}
# =============================================================================

# ---
# domain: D-Memory
# layer: organ
# status: active
# ---

import logging
import os
from pathlib import Path

from .models import SelectionTestInfo

_log = logging.getLogger(__name__)


class DiscoveryMixin:
    """Test discovery and parsing helpers."""

    _test_discovery_cache: list[SelectionTestInfo] | None
    _test_patterns: list[str]

    def _estimate_test_duration(self, test_file: str) -> float:
        """Estimate test duration based on historical data or file size."""
        with self._get_history_connection() as conn:
            cursor = conn.execute(
                "SELECT AVG(duration) as avg_duration FROM test_history WHERE test_file = ?",
                (test_file,),
            )
            row = cursor.fetchone()
            if row and row["avg_duration"]:
                return max(row["avg_duration"], 0.1)

        try:
            file_path = Path(os.environ.get("BOS_ROOT", ".")) / test_file
            if file_path.exists():
                lines = len(file_path.read_text().splitlines())
                return max(lines * 0.01, 1.0)
        except (OSError, TypeError, ValueError):
            pass

        return 5.0

    def discover_tests(
        self, test_directory: str = "tests", pattern: str = "test_*.py"
    ) -> list[SelectionTestInfo]:
        """Discover all tests in the codebase."""
        if self._test_discovery_cache is not None:
            return self._test_discovery_cache

        tests: list[SelectionTestInfo] = []
        root_path = Path(os.environ.get("BOS_ROOT", "."))
        tests_dir = root_path / test_directory

        if not tests_dir.exists():
            self._test_discovery_cache = tests
            return tests

        test_patterns = [pattern] if pattern not in self._test_patterns else self._test_patterns
        for test_pattern in test_patterns:
            for test_file in tests_dir.rglob(test_pattern):
                tests.extend(self._parse_test_file(test_file, root_path))

        self._test_discovery_cache = tests
        self._deduct_metabolic_tax(amount=0.5 + len(tests) * 0.01)
        return tests

    def _parse_test_file(self, file_path: Path, root_path: Path) -> list[SelectionTestInfo]:
        """Parse a test file to extract test functions."""
        tests: list[SelectionTestInfo] = []
        relative_path = str(file_path.relative_to(root_path))
        last_modified = file_path.stat().st_mtime

        try:
            content = file_path.read_text()
            lines = content.splitlines()
            current_class: str | None = None
            decorators: list[str] = []

            for line_num, line in enumerate(lines, 1):
                stripped = line.strip()

                if stripped.startswith("class "):
                    class_match = stripped.split("class ")[1].split("(")[0].split(":")[0]
                    current_class = class_match.strip()
                    continue

                if stripped.startswith("@"):
                    decorators.append(stripped)
                    continue

                if stripped.startswith("def test_"):
                    func_name = stripped.split("def ")[1].split("(")[0].strip()
                    tests.append(
                        SelectionTestInfo(
                            test_file=relative_path,
                            test_function=func_name,
                            test_class=current_class,
                            line_number=line_num,
                            decorators=decorators.copy(),
                            estimated_duration=5.0,
                            last_modified=last_modified,
                            entity_mappings=[],
                        )
                    )
                    decorators = []
        except (OSError, SyntaxError, TypeError, ValueError) as exc:
            if os.environ.get("BOS_DEBUG"):
                _log.info("⚠️ [SmartTestSelector] Failed to parse %s: %s", file_path, exc)

        if not tests:
            tests.append(
                SelectionTestInfo(
                    test_file=relative_path,
                    test_function=None,
                    test_class=None,
                    line_number=0,
                    decorators=[],
                    estimated_duration=5.0,
                    last_modified=last_modified,
                    entity_mappings=[],
                )
            )

        return tests
