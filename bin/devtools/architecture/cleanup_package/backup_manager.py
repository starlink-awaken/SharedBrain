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
# Backup Manager ≡ Manager
# 内涵 ≝ {Backup, Manager}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, BackupManager)}
# 功能 ⊢ {Backup_Manager, Init_Backup, Validate_Manager}
# =============================================================================

"""
---
Type: Module
Status: Active
Version: 1.0.0
Owner: '@Architect'
Layer: Scripts
Summary: 'Git-based backup and rollback manager'
---

Manages Git checkpoints for safe rollback of cleanup operations.
"""

import logging
import subprocess
from datetime import datetime
from pathlib import Path

from .models import Checkpoint, Phase

_log = logging.getLogger(__name__)


class BackupManager:
    """Manages Git-based backups for rollback capability."""

    def __init__(self, repo_path: Path | str = "."):
        """Initialize backup manager.

        Args:
            repo_path: Path to Git repository root
        """
        self.repo_path = Path(repo_path)
        self.checkpoints: list[Checkpoint] = []

        # Verify Git repository
        if not (self.repo_path / ".git").exists():
            raise ValueError(f"Not a Git repository: {self.repo_path}")

        _log.debug(f"BackupManager initialized for {self.repo_path}")

    def create_checkpoint(self, phase: Phase, operation: str) -> Checkpoint:
        """Create Git commit checkpoint before operation.

        Args:
            phase: Cleanup phase (P0, P1, P2)
            operation: Description of operation

        Returns:
            Checkpoint with commit hash and metadata
        """
        timestamp = datetime.now()
        message = f"CLEANUP-{phase.value}: Before {operation}"

        try:
            # Stage all changes
            subprocess.run(
                ["git", "add", "-A"],
                cwd=self.repo_path,
                check=True,
                capture_output=True,
                text=True
            )

            # Create commit (skip pre-commit hooks for cleanup operations)
            result = subprocess.run(
                ["git", "commit", "-m", message, "--allow-empty", "--no-verify"],
                cwd=self.repo_path,
                check=True,
                capture_output=True,
                text=True
            )

            # Get commit hash
            result = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=self.repo_path,
                check=True,
                capture_output=True,
                text=True
            )
            commit_hash = result.stdout.strip()

            checkpoint = Checkpoint(
                commit_hash=commit_hash,
                phase=phase,
                operation=operation,
                timestamp=timestamp,
                message=message
            )

            self.checkpoints.append(checkpoint)
            _log.info(f"Created checkpoint: {commit_hash[:8]} - {operation}")

            return checkpoint

        except subprocess.CalledProcessError as e:
            _log.error(f"Failed to create checkpoint: {e.stderr}")
            raise RuntimeError(f"Git checkpoint failed: {e.stderr}") from e

    def rollback_to_checkpoint(self, checkpoint: Checkpoint):
        """Rollback to specific checkpoint using Git reset.

        Args:
            checkpoint: Checkpoint to rollback to
        """
        try:
            # Verify checkpoint exists
            result = subprocess.run(
                ["git", "cat-file", "-t", checkpoint.commit_hash],
                cwd=self.repo_path,
                check=True,
                capture_output=True,
                text=True
            )

            if result.stdout.strip() != "commit":
                raise ValueError(f"Invalid checkpoint: {checkpoint.commit_hash}")

            # Reset to checkpoint
            subprocess.run(
                ["git", "reset", "--hard", checkpoint.commit_hash],
                cwd=self.repo_path,
                check=True,
                capture_output=True,
                text=True
            )

            _log.warning(
                f"Rolled back to checkpoint: {checkpoint.commit_hash[:8]} - "
                f"{checkpoint.operation}"
            )

        except subprocess.CalledProcessError as e:
            _log.error(f"Failed to rollback: {e.stderr}")
            raise RuntimeError(f"Git rollback failed: {e.stderr}") from e

    def get_checkpoint_history(self) -> list[Checkpoint]:
        """Return list of all checkpoints created during cleanup.

        Returns:
            List of checkpoints in chronological order
        """
        return self.checkpoints.copy()

    def get_current_commit(self) -> str:
        """Get current Git commit hash.

        Returns:
            Current commit hash
        """
        try:
            result = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=self.repo_path,
                check=True,
                capture_output=True,
                text=True
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            _log.error(f"Failed to get current commit: {e.stderr}")
            raise RuntimeError(f"Git command failed: {e.stderr}") from e

    def has_uncommitted_changes(self) -> bool:
        """Check if there are uncommitted changes.

        Returns:
            True if there are uncommitted changes
        """
        try:
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=self.repo_path,
                check=True,
                capture_output=True,
                text=True
            )
            return bool(result.stdout.strip())
        except subprocess.CalledProcessError as e:
            _log.error(f"Failed to check Git status: {e.stderr}")
            raise RuntimeError(f"Git command failed: {e.stderr}") from e
