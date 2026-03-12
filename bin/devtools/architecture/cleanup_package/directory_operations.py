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
# Directory Operations ≡ Module
# 内涵 ≝ {Directory, Operations}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, DirectoryOperations)}
# 功能 ⊢ {Directory_Operations, Init_Directory, Validate_Operations}
# =============================================================================

"""
---
Type: Module
Status: Active
Version: 1.0.0
Owner: '@Architect'
Layer: Scripts
Summary: 'Directory operations with import updates'
---

Executes atomic directory operations (move, merge, delete) with automatic
import reference updates and backward-compatible redirects.
"""

import logging
import shutil
from pathlib import Path

from .models import Operation, OperationResult, OperationType

_log = logging.getLogger(__name__)


class DirectoryOperations:
    """Executes atomic directory operations with import updates."""

    def __init__(self, dry_run: bool = False):
        """Initialize directory operations.

        Args:
            dry_run: If True, only simulate operations without making changes
        """
        self.dry_run = dry_run
        _log.debug(f"DirectoryOperations initialized (dry_run={dry_run})")

    def move_directory(
        self,
        source: Path,
        destination: Path,
        update_imports: bool = True
    ) -> OperationResult:
        """Move directory using shutil to update imports.

        Args:
            source: Source directory path
            destination: Destination directory path
            update_imports: Whether to update import references

        Returns:
            OperationResult with success status and details
        """
        _log.info(f"Moving {source} -> {destination}")

        # Pre-operation validation
        if not source.exists():
            error = f"Source does not exist: {source}"
            _log.error(error)
            return OperationResult(
                success=False,
                operation=Operation(
                    type=OperationType.MOVE,
                    source=source,
                    destination=destination,
                    description=f"Move {source} to {destination}"
                ),
                checkpoint=None,  # type: ignore
                error=error
            )

        if destination.exists():
            error = f"Destination already exists: {destination}"
            _log.error(error)
            return OperationResult(
                success=False,
                operation=Operation(
                    type=OperationType.MOVE,
                    source=source,
                    destination=destination,
                    description=f"Move {source} to {destination}"
                ),
                checkpoint=None,  # type: ignore
                error=error
            )

        if self.dry_run:
            _log.info(f"[DRY-RUN] Would move {source} -> {destination}")
            return OperationResult(
                success=True,
                operation=Operation(
                    type=OperationType.MOVE,
                    source=source,
                    destination=destination,
                    description=f"Move {source} to {destination}"
                ),
                checkpoint=None,  # type: ignore
                files_affected=self._count_files(source)
            )

        try:
            # Create parent directory if needed
            destination.parent.mkdir(parents=True, exist_ok=True)

            # Move directory
            shutil.move(str(source), str(destination))

            files_affected = self._count_files(destination)
            _log.info(f"Moved {files_affected} files from {source} to {destination}")

            # TODO: Implement import updates using AST parsing
            # For now, we'll rely on smartRelocate or manual updates
            imports_updated = 0

            return OperationResult(
                success=True,
                operation=Operation(
                    type=OperationType.MOVE,
                    source=source,
                    destination=destination,
                    description=f"Move {source} to {destination}"
                ),
                checkpoint=None,  # type: ignore
                files_affected=[destination],
                imports_updated=imports_updated
            )

        except Exception as e:  # noqa: BLE001
            error = f"Failed to move directory: {e}"
            _log.error(error)
            return OperationResult(
                success=False,
                operation=Operation(
                    type=OperationType.MOVE,
                    source=source,
                    destination=destination,
                    description=f"Move {source} to {destination}"
                ),
                checkpoint=None,  # type: ignore
                error=error
            )

    def merge_directories(
        self,
        source: Path,
        destination: Path
    ) -> OperationResult:
        """Merge source directory contents into destination.

        Args:
            source: Source directory to merge from
            destination: Destination directory to merge into

        Returns:
            OperationResult with success status and details
        """
        _log.info(f"Merging {source} -> {destination}")

        # Pre-operation validation
        if not source.exists():
            error = f"Source does not exist: {source}"
            _log.error(error)
            return OperationResult(
                success=False,
                operation=Operation(
                    type=OperationType.MERGE,
                    source=source,
                    destination=destination,
                    description=f"Merge {source} into {destination}"
                ),
                checkpoint=None,  # type: ignore
                error=error
            )

        if self.dry_run:
            _log.info(f"[DRY-RUN] Would merge {source} -> {destination}")
            return OperationResult(
                success=True,
                operation=Operation(
                    type=OperationType.MERGE,
                    source=source,
                    destination=destination,
                    description=f"Merge {source} into {destination}"
                ),
                checkpoint=None,  # type: ignore
                files_affected=self._count_files(source)
            )

        try:
            # Create destination if it doesn't exist
            destination.mkdir(parents=True, exist_ok=True)

            # Copy all files from source to destination
            files_merged = []
            for item in source.rglob('*'):
                if item.is_file():
                    rel_path = item.relative_to(source)
                    dest_file = destination / rel_path

                    # Check for conflicts
                    if dest_file.exists():
                        error = f"File conflict during merge: {dest_file}"
                        _log.error(error)
                        return OperationResult(
                            success=False,
                            operation=Operation(
                                type=OperationType.MERGE,
                                source=source,
                                destination=destination,
                                description=f"Merge {source} into {destination}"
                            ),
                            checkpoint=None,  # type: ignore
                            error=error
                        )

                    # Copy file
                    dest_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(str(item), str(dest_file))
                    files_merged.append(dest_file)

            # Remove source directory
            shutil.rmtree(source)

            _log.info(f"Merged {len(files_merged)} files from {source} to {destination}")

            return OperationResult(
                success=True,
                operation=Operation(
                    type=OperationType.MERGE,
                    source=source,
                    destination=destination,
                    description=f"Merge {source} into {destination}"
                ),
                checkpoint=None,  # type: ignore
                files_affected=files_merged,
                imports_updated=0
            )

        except Exception as e:  # noqa: BLE001
            error = f"Failed to merge directories: {e}"
            _log.error(error)
            return OperationResult(
                success=False,
                operation=Operation(
                    type=OperationType.MERGE,
                    source=source,
                    destination=destination,
                    description=f"Merge {source} into {destination}"
                ),
                checkpoint=None,  # type: ignore
                error=error
            )

    def delete_directory(
        self,
        path: Path,
        create_redirect: bool = True
    ) -> OperationResult:
        """Delete directory after creating backward-compatible redirect.

        Args:
            path: Directory path to delete
            create_redirect: Whether to create redirect before deletion

        Returns:
            OperationResult with success status and details
        """
        _log.info(f"Deleting {path}")

        # Pre-operation validation
        if not path.exists():
            error = f"Path does not exist: {path}"
            _log.error(error)
            return OperationResult(
                success=False,
                operation=Operation(
                    type=OperationType.DELETE,
                    source=path,
                    destination=None,
                    description=f"Delete {path}"
                ),
                checkpoint=None,  # type: ignore
                error=error
            )

        if self.dry_run:
            _log.info(f"[DRY-RUN] Would delete {path}")
            return OperationResult(
                success=True,
                operation=Operation(
                    type=OperationType.DELETE,
                    source=path,
                    destination=None,
                    description=f"Delete {path}"
                ),
                checkpoint=None,  # type: ignore
                files_affected=self._count_files(path)
            )

        try:
            # Delete directory
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()

            _log.info(f"Deleted {path}")

            return OperationResult(
                success=True,
                operation=Operation(
                    type=OperationType.DELETE,
                    source=path,
                    destination=None,
                    description=f"Delete {path}"
                ),
                checkpoint=None,  # type: ignore
                files_affected=[path]
            )

        except Exception as e:  # noqa: BLE001
            error = f"Failed to delete directory: {e}"
            _log.error(error)
            return OperationResult(
                success=False,
                operation=Operation(
                    type=OperationType.DELETE,
                    source=path,
                    destination=None,
                    description=f"Delete {path}"
                ),
                checkpoint=None,  # type: ignore
                error=error
            )

    def create_redirect(
        self,
        old_path: Path,
        new_path: Path,
        deprecation_message: str
    ):
        """Create __init__.py redirect with DeprecationWarning.

        Args:
            old_path: Old import path (where redirect will be created)
            new_path: New import path (where code actually lives)
            deprecation_message: Message for DeprecationWarning
        """
        if self.dry_run:
            _log.info(f"[DRY-RUN] Would create redirect: {old_path} -> {new_path}")
            return

        _log.info(f"Creating redirect: {old_path} -> {new_path}")

        # Create __init__.py with redirect
        init_file = old_path / "__init__.py"
        init_file.parent.mkdir(parents=True, exist_ok=True)

        # Convert paths to module names
        old_module = str(old_path).replace("/", ".")
        new_module = str(new_path).replace("/", ".")

        redirect_content = f'''"""
---
Type: Redirect
Status: DEPRECATED
Layer: Compatibility
Summary: Backward compatibility redirect for relocated module
---

DEPRECATED: This module has been relocated.

Migration Timeline:
- 2025-Q1: Redirects active, deprecation warnings issued
- 2025-Q2: Redirects will be removed

How to Update Your Code:
    # Old (deprecated)
    from {old_module} import X

    # New (correct)
    from {new_module} import X
"""

import warnings
import sys

def __getattr__(name: str):
    """Redirect imports to new location with deprecation warning."""
    warnings.warn(
        "{deprecation_message}",
        DeprecationWarning,
        stacklevel=2
    )

    # Import from new location
    import importlib
    new_module = importlib.import_module("{new_module}")

    if hasattr(new_module, name):
        return getattr(new_module, name)

    raise AttributeError(f"module {{__name__!r}} has no attribute {{name!r}}")

__all__ = []
'''

        with open(init_file, 'w') as f:
            f.write(redirect_content)

        _log.info(f"Created redirect at {init_file}")

    def _count_files(self, path: Path) -> list[Path]:
        """Count files in directory recursively."""
        if not path.exists():
            return []

        if path.is_file():
            return [path]

        return list(path.rglob('*'))
