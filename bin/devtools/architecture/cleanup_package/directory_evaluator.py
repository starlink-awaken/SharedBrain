"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Directory Evaluator ≡ Module
# 内涵 ≝ {Directory, Evaluator}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, DirectoryEvaluator)}
# 功能 ⊢ {Directory_Evaluator, Init_Directory, Validate_Evaluator}
# =============================================================================

"""
---
Type: Module
Status: Active
Version: 1.0.0
Owner: '@Architect'
Layer: Scripts
Summary: 'Directory evaluation logic for architecture cleanup'
---

Evaluates directories to determine appropriate cleanup actions.
"""

import logging
from pathlib import Path

_log = logging.getLogger(__name__)


class DirectoryEvaluator:
    """Evaluates directories to determine if they should be moved, merged, or deleted."""

    def __init__(self, root_path: Path | None = None):
        """
        Initialize directory evaluator.

        Args:
            root_path: Root path of the repository (defaults to current directory)
        """
        self.root_path = root_path or Path.cwd()
        _log.info(f"DirectoryEvaluator initialized with root path: {self.root_path}")

    def is_empty_or_obsolete(self, dir_path: Path) -> bool:
        """
        Check if directory is empty or contains only obsolete content.

        A directory is considered empty/obsolete if:
        - It contains no files
        - It only contains empty subdirectories
        - It only contains __pycache__ or other build artifacts

        Args:
            dir_path: Path to directory to evaluate

        Returns:
            True if directory is empty or obsolete
        """
        if not dir_path.exists():
            _log.warning(f"Directory does not exist: {dir_path}")
            return True

        if not dir_path.is_dir():
            _log.warning(f"Path is not a directory: {dir_path}")
            return False

        # Get all items in directory
        items = list(dir_path.iterdir())

        if not items:
            _log.info(f"Directory is empty: {dir_path}")
            return True

        # Filter out build artifacts
        build_artifacts = {'__pycache__', '.pytest_cache', '.mypy_cache', '.ruff_cache'}
        significant_items = [
            item for item in items
            if item.name not in build_artifacts
        ]

        if not significant_items:
            _log.info(f"Directory contains only build artifacts: {dir_path}")
            return True

        # Check if all remaining items are empty directories
        all_empty = True
        for item in significant_items:
            if item.is_file():
                _log.debug(f"Found file: {item}")
                all_empty = False
                break
            elif item.is_dir():
                if not self.is_empty_or_obsolete(item):
                    _log.debug(f"Found non-empty directory: {item}")
                    all_empty = False
                    break

        if all_empty:
            _log.info(f"Directory contains only empty subdirectories: {dir_path}")

        return all_empty

    def has_python_code(self, dir_path: Path) -> bool:
        """
        Check if directory contains actual Python code files.

        Args:
            dir_path: Path to directory to evaluate

        Returns:
            True if directory contains .py files with actual code
        """
        if not dir_path.exists() or not dir_path.is_dir():
            return False

        # Recursively find all .py files
        py_files = list(dir_path.rglob("*.py"))

        # Filter out __init__.py and __pycache__
        code_files = [
            f for f in py_files
            if f.name != "__init__.py" and "__pycache__" not in f.parts
        ]

        if code_files:
            _log.info(f"Directory contains {len(code_files)} Python code files: {dir_path}")
            return True

        _log.info(f"Directory contains no Python code files: {dir_path}")
        return False

    def evaluate_directory(self, dir_path: Path) -> dict:
        """
        Evaluate directory and provide recommendation.

        Args:
            dir_path: Path to directory to evaluate

        Returns:
            Dictionary with evaluation results:
            - action: "keep", "delete", "move", or "merge"
            - reason: Explanation for the recommendation
            - has_code: Whether directory contains Python code
            - is_empty: Whether directory is empty/obsolete
        """
        abs_path = self.root_path / dir_path if not dir_path.is_absolute() else dir_path

        _log.info(f"Evaluating directory: {dir_path}")

        # Check if directory exists
        if not abs_path.exists():
            return {
                "action": "skip",
                "reason": "Directory does not exist",
                "has_code": False,
                "is_empty": True
            }

        # Check if empty or obsolete
        is_empty = self.is_empty_or_obsolete(abs_path)
        has_code = self.has_python_code(abs_path)

        # Determine action
        if is_empty:
            action = "delete"
            reason = "Directory is empty or contains only build artifacts"
        elif has_code:
            action = "keep"
            reason = "Directory contains Python code"
        else:
            action = "evaluate"
            reason = "Directory contains files but no Python code - manual review needed"

        result = {
            "action": action,
            "reason": reason,
            "has_code": has_code,
            "is_empty": is_empty
        }

        _log.info(f"Evaluation result for {dir_path}: {result}")
        return result

    def evaluate_test_directory(self, dir_path: Path) -> dict:
        """
        Evaluate test directory specifically.

        Test directories ending with .py/ are considered obsolete if they
        contain no actual test files.

        Args:
            dir_path: Path to test directory to evaluate

        Returns:
            Dictionary with evaluation results
        """
        abs_path = self.root_path / dir_path if not dir_path.is_absolute() else dir_path

        _log.info(f"Evaluating test directory: {dir_path}")

        if not abs_path.exists():
            return {
                "action": "skip",
                "reason": "Directory does not exist",
                "has_tests": False,
                "is_empty": True
            }

        # Check for test files (test_*.py or *_test.py)
        test_files = list(abs_path.rglob("test_*.py")) + list(abs_path.rglob("*_test.py"))
        test_files = [f for f in test_files if "__pycache__" not in f.parts]

        has_tests = len(test_files) > 0
        is_empty = self.is_empty_or_obsolete(abs_path)

        if is_empty or not has_tests:
            action = "delete"
            reason = "Test directory is empty or contains no test files"
        else:
            action = "keep"
            reason = f"Test directory contains {len(test_files)} test files"

        result = {
            "action": action,
            "reason": reason,
            "has_tests": has_tests,
            "is_empty": is_empty,
            "test_count": len(test_files)
        }

        _log.info(f"Test directory evaluation result for {dir_path}: {result}")
        return result
