# ---
# domain: bin
# layer: test
# status: active
# ---
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

import bin.devtools.architecture.cleanup_package.orchestrator as orchestrator_mod
from bin.devtools.architecture.cleanup_package.models import (
    Checkpoint,
    CleanupConfig,
    Phase,
)


class ExternalRollbackError(OSError):
    """OSError raised by an external rollback integration."""


def _make_checkpoint() -> Checkpoint:
    return Checkpoint(
        commit_hash="abc12345",
        phase=Phase.P0,
        operation="demo rollback",
        timestamp=datetime.now(),
        message="demo",
    )


def _make_orchestrator(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[orchestrator_mod.CleanupOrchestrator, SimpleNamespace]:
    fake_backup = SimpleNamespace()
    monkeypatch.setattr(orchestrator_mod, "BackupManager", lambda _root: fake_backup)
    monkeypatch.setattr(orchestrator_mod, "DirectoryOperations", lambda _dry_run: SimpleNamespace())
    monkeypatch.setattr(orchestrator_mod, "ValidatorEngine", lambda _root: SimpleNamespace())
    monkeypatch.setattr(orchestrator_mod, "TestRunner", lambda _root: SimpleNamespace())
    orchestrator = orchestrator_mod.CleanupOrchestrator(
        CleanupConfig(dry_run=True), root_path=tmp_path
    )
    return orchestrator, fake_backup


def test_rollback_operation_propagates_external_os_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    orchestrator, fake_backup = _make_orchestrator(tmp_path, monkeypatch)

    def _raise_external_error(_checkpoint: Checkpoint) -> None:
        raise ExternalRollbackError("rollback boom")

    fake_backup.rollback_to_checkpoint = _raise_external_error

    with pytest.raises(ExternalRollbackError, match="rollback boom"):
        orchestrator._rollback_operation(_make_checkpoint())


def test_rollback_operation_wraps_supported_runtime_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    orchestrator, fake_backup = _make_orchestrator(tmp_path, monkeypatch)

    def _raise_runtime_error(_checkpoint: Checkpoint) -> None:
        raise RuntimeError("rollback failed")

    fake_backup.rollback_to_checkpoint = _raise_runtime_error

    with pytest.raises(RuntimeError, match="CRITICAL: Rollback failed: rollback failed"):
        orchestrator._rollback_operation(_make_checkpoint())
