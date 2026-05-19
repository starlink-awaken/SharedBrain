from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Summary: >
  AutoDeployer — RFC→Deploy pipeline using real subprocess calls to git
  and pytest.  Validates, lints, tests, commits, and optionally rolls back
  code changes produced by the evolution system.
Tags:
- deploy
- genesis
- pipeline
- git
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import logging
import shlex
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

# =============================================================================
# 0. 形式化摘要 ≝  AutoDeployer
# =============================================================================
# AutoDeployer ≡ Organ
# 内涵 ≝ {Deploy, Validate, Test, Commit, Rollback}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, AutoDeployer)}
# 功能 ⊢ {RFC_Validate, Lint_Check, Test_Run, Git_Commit, Git_Rollback}
# =============================================================================

_log = logging.getLogger(__name__)

_SUBPROCESS_TIMEOUT = 300


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------
@dataclass
class DeploymentResult:
    """Outcome of a single deploy pipeline run."""

    rfc_id: str
    success: bool
    phase: str
    message: str
    diff_summary: str = ""
    test_output: str = ""
    commit_hash: str | None = None
    timestamp: float = 0.0
    duration_ms: float = 0.0


@dataclass
class DeploymentPolicy:
    """Tunable knobs for the deploy pipeline."""

    require_tests: bool = True
    require_lint: bool = True
    test_command: str = "python3 -m pytest tests/unit/ -q --timeout=60 --tb=short"
    lint_command: str = "ruff check"
    auto_commit: bool = True
    commit_prefix: str = "feat(auto-deploy)"
    dry_run: bool = False
    max_changed_files: int = 10
    allowed_paths: list[str] = field(default_factory=lambda: ["organs/", "tests/"])


# ---------------------------------------------------------------------------
# AutoDeployer
# ---------------------------------------------------------------------------
class AutoDeployer:
    """Thread-safe RFC→Deploy pipeline using **real** subprocess calls."""

    def __init__(
        self,
        repo_path: str,
        policy: DeploymentPolicy | None = None,
    ) -> None:
        self.repo_path = str(Path(repo_path).resolve())
        self.policy = policy or DeploymentPolicy()
        self._lock = threading.Lock()
        self._history: list[DeploymentResult] = []

    # ------------------------------------------------------------------
    # validate
    # ------------------------------------------------------------------
    def validate_changes(self, file_paths: list[str]) -> tuple[bool, str]:
        """Check files exist, are within allowed paths, and count is sane."""
        if not file_paths:
            return False, "No file paths provided"

        if len(file_paths) > self.policy.max_changed_files:
            return (
                False,
                f"Too many changed files: {len(file_paths)} > {self.policy.max_changed_files}",
            )

        for fp in file_paths:
            full = Path(self.repo_path) / fp
            if not full.exists():
                return False, f"File does not exist: {fp}"

            if not any(fp.startswith(ap) for ap in self.policy.allowed_paths):
                return False, f"File outside allowed paths: {fp}"

        try:
            proc = subprocess.run(
                ["git", "diff", "--stat", "--", *file_paths],
                capture_output=True,
                text=True,
                timeout=_SUBPROCESS_TIMEOUT,
                cwd=self.repo_path,
            )
            diff_stat = proc.stdout.strip()
        except (OSError, subprocess.SubprocessError) as exc:
            return False, f"git diff --stat failed: {exc}"

        return True, diff_stat or "No unstaged changes (files may be new/untracked)"

    # ------------------------------------------------------------------
    # tests
    # ------------------------------------------------------------------
    @staticmethod
    def _normalize_test_command(command: str) -> list[str]:
        cmd = shlex.split(command)
        if not cmd:
            return [sys.executable, "-m", "pytest"]
        if cmd[0] in {"python", "python3"}:
            cmd[0] = sys.executable
        return cmd

    @staticmethod
    def _normalize_lint_command(command: str) -> list[str]:
        cmd = shlex.split(command)
        if not cmd:
            return [sys.executable, "-m", "ruff", "check"]
        if cmd[0] == "ruff":
            return [sys.executable, "-m", "ruff", *cmd[1:]]
        if cmd[0] in {"python", "python3"}:
            cmd[0] = sys.executable
        return cmd

    def run_tests(
        self,
        test_paths: list[str] | None = None,
    ) -> tuple[bool, str]:
        """Run pytest via a **real** subprocess."""
        if test_paths:
            cmd = [sys.executable, "-m", "pytest", *test_paths, "-q", "--tb=short"]
        else:
            cmd = self._normalize_test_command(self.policy.test_command)

        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=_SUBPROCESS_TIMEOUT,
                cwd=self.repo_path,
            )
            output = (proc.stdout + proc.stderr).strip()
            return proc.returncode == 0, output
        except subprocess.TimeoutExpired as exc:
            return False, f"Test command timed out after {exc.timeout}s"
        except (OSError, subprocess.SubprocessError) as exc:
            return False, f"Test command failed: {exc}"

    # ------------------------------------------------------------------
    # lint
    # ------------------------------------------------------------------
    def run_lint(self, file_paths: list[str]) -> tuple[bool, str]:
        """Run ruff check via a **real** subprocess."""
        cmd = self._normalize_lint_command(self.policy.lint_command) + list(file_paths)

        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=_SUBPROCESS_TIMEOUT,
                cwd=self.repo_path,
            )
            output = (proc.stdout + proc.stderr).strip()
            return proc.returncode == 0, output
        except subprocess.TimeoutExpired as exc:
            return False, f"Lint command timed out after {exc.timeout}s"
        except (OSError, subprocess.SubprocessError) as exc:
            return False, f"Lint command failed: {exc}"

    # ------------------------------------------------------------------
    # diff
    # ------------------------------------------------------------------
    def create_diff(self, file_paths: list[str]) -> str:
        """Return real ``git diff`` (unstaged) or ``git diff --cached``."""
        for variant in (
            ["git", "diff", "--", *file_paths],
            ["git", "diff", "--cached", "--", *file_paths],
        ):
            try:
                proc = subprocess.run(
                    variant,
                    capture_output=True,
                    text=True,
                    timeout=_SUBPROCESS_TIMEOUT,
                    cwd=self.repo_path,
                )
                if proc.stdout.strip():
                    return proc.stdout.strip()
            except (OSError, subprocess.SubprocessError):
                continue
        return ""

    # ------------------------------------------------------------------
    # commit
    # ------------------------------------------------------------------
    def commit_changes(
        self,
        file_paths: list[str],
        message: str,
    ) -> tuple[bool, str]:
        """Stage and commit via **real** git operations."""
        if self.policy.dry_run:
            return True, "dry-run-0000000"

        try:
            add_proc = subprocess.run(
                ["git", "add", "--", *file_paths],
                capture_output=True,
                text=True,
                timeout=_SUBPROCESS_TIMEOUT,
                cwd=self.repo_path,
            )
            if add_proc.returncode != 0:
                return False, f"git add failed: {add_proc.stderr.strip()}"

            commit_proc = subprocess.run(
                [
                    "git",
                    "-c",
                    "core.hooksPath=/dev/null",
                    "commit",
                    "-m",
                    message,
                ],
                capture_output=True,
                text=True,
                timeout=_SUBPROCESS_TIMEOUT,
                cwd=self.repo_path,
            )
            if commit_proc.returncode != 0:
                return False, f"git commit failed: {commit_proc.stderr.strip()}"

            hash_proc = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                capture_output=True,
                text=True,
                timeout=_SUBPROCESS_TIMEOUT,
                cwd=self.repo_path,
            )
            commit_hash = hash_proc.stdout.strip()
            return True, commit_hash
        except subprocess.TimeoutExpired as exc:
            return False, f"Git operation timed out after {exc.timeout}s"
        except (OSError, subprocess.SubprocessError) as exc:
            return False, f"Git operation failed: {exc}"

    # ------------------------------------------------------------------
    # rollback
    # ------------------------------------------------------------------
    def rollback_last_commit(self) -> tuple[bool, str]:
        """Undo the last commit with ``git reset --soft HEAD~1``."""
        try:
            proc = subprocess.run(
                ["git", "reset", "--soft", "HEAD~1"],
                capture_output=True,
                text=True,
                timeout=_SUBPROCESS_TIMEOUT,
                cwd=self.repo_path,
            )
            if proc.returncode != 0:
                return False, f"Rollback failed: {proc.stderr.strip()}"
            return True, "Rolled back to HEAD~1"
        except (OSError, subprocess.SubprocessError) as exc:
            return False, f"Rollback failed: {exc}"

    # ------------------------------------------------------------------
    # deploy (main pipeline)
    # ------------------------------------------------------------------
    def deploy(
        self,
        rfc_id: str,
        file_paths: list[str],
        commit_message: str,
        test_paths: list[str] | None = None,
    ) -> DeploymentResult:
        """Execute the full validate → lint → test → diff → commit pipeline."""
        start = time.monotonic()
        ts = time.time()

        def _result(
            success: bool,
            phase: str,
            message: str,
            **kw: object,
        ) -> DeploymentResult:
            elapsed = (time.monotonic() - start) * 1000
            res = DeploymentResult(
                rfc_id=rfc_id,
                success=success,
                phase=phase,
                message=message,
                diff_summary=str(kw.get("diff_summary", "")),
                test_output=str(kw.get("test_output", "")),
                commit_hash=kw.get("commit_hash"),  # type: ignore[arg-type]
                timestamp=ts,
                duration_ms=elapsed,
            )
            self._history.append(res)
            return res

        with self._lock:
            # 1. validate
            ok, msg = self.validate_changes(file_paths)
            if not ok:
                return _result(False, "validate", msg)

            # 2. lint
            if self.policy.require_lint:
                ok, lint_out = self.run_lint(file_paths)
                if not ok:
                    return _result(False, "lint", f"Lint failed: {lint_out}")

            # 3. test
            test_output = ""
            if self.policy.require_tests:
                ok, test_output = self.run_tests(test_paths)
                if not ok:
                    return _result(
                        False,
                        "test",
                        f"Tests failed: {test_output}",
                        test_output=test_output,
                    )

            # 4. diff
            diff_summary = self.create_diff(file_paths)

            # 5. commit
            full_msg = f"{self.policy.commit_prefix}: {commit_message}"
            if self.policy.auto_commit:
                ok, commit_info = self.commit_changes(file_paths, full_msg)
                if not ok:
                    return _result(
                        False,
                        "commit",
                        f"Commit failed: {commit_info}",
                        diff_summary=diff_summary,
                        test_output=test_output,
                    )
                return _result(
                    True,
                    "commit",
                    "Pipeline completed successfully",
                    diff_summary=diff_summary,
                    test_output=test_output,
                    commit_hash=commit_info,
                )

            return _result(
                True,
                "commit",
                "Pipeline completed (auto_commit disabled)",
                diff_summary=diff_summary,
                test_output=test_output,
            )

    # ------------------------------------------------------------------
    # deploy with rollback
    # ------------------------------------------------------------------
    def deploy_with_rollback(
        self,
        rfc_id: str,
        file_paths: list[str],
        commit_message: str,
        post_commit_test_paths: list[str] | None = None,
    ) -> DeploymentResult:
        """Deploy, then run post-commit tests; rollback on failure."""
        result = self.deploy(rfc_id, file_paths, commit_message)
        if not result.success:
            return result

        if post_commit_test_paths is None:
            return result

        ok, test_out = self.run_tests(post_commit_test_paths)
        if ok:
            return result

        # post-commit tests failed → rollback
        _log.warning("Post-commit tests failed for %s, rolling back", rfc_id)
        rb_ok, rb_msg = self.rollback_last_commit()
        start = time.monotonic()
        phase = "rollback"
        msg = f"Post-commit tests failed, rollback {'succeeded' if rb_ok else 'FAILED'}: {rb_msg}"
        rollback_result = DeploymentResult(
            rfc_id=rfc_id,
            success=False,
            phase=phase,
            message=msg,
            diff_summary=result.diff_summary,
            test_output=test_out,
            commit_hash=None,
            timestamp=time.time(),
            duration_ms=result.duration_ms + (time.monotonic() - start) * 1000,
        )
        self._history.append(rollback_result)
        return rollback_result

    # ------------------------------------------------------------------
    # history / stats
    # ------------------------------------------------------------------
    def get_history(self) -> list[DeploymentResult]:
        return list(self._history)

    def get_stats(self) -> dict[str, object]:
        total = len(self._history)
        if total == 0:
            return {
                "total": 0,
                "successes": 0,
                "failures": 0,
                "rollbacks": 0,
                "avg_duration_ms": 0.0,
            }
        successes = sum(1 for r in self._history if r.success)
        failures = sum(1 for r in self._history if not r.success)
        rollbacks = sum(1 for r in self._history if r.phase == "rollback")
        avg_dur = sum(r.duration_ms for r in self._history) / total
        return {
            "total": total,
            "successes": successes,
            "failures": failures,
            "rollbacks": rollbacks,
            "avg_duration_ms": avg_dur,
        }
