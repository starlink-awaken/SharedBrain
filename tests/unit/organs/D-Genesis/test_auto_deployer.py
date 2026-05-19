from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Layer: L3
Summary: >
  Tests for AutoDeployer — uses real temporary git repos and real subprocess
  calls; no mocking of subprocess.
Tags:
- test
- deploy
- genesis
- git
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import subprocess
import textwrap
import threading
from pathlib import Path

import pytest

from organs.D_Genesis.organs.auto_deployer import (
    AutoDeployer,
    DeploymentPolicy,
    DeploymentResult,
)


def _run_git(args: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
    """Run git, but skip when the host environment cannot execute git at all."""
    try:
        result = subprocess.run(
            args,
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        pytest.skip("git is not available in this test environment")

    stderr = result.stderr or ""
    if "Xcode license agreements" in stderr or "xcodebuild -license" in stderr:
        pytest.skip("git is unavailable until the Xcode license is accepted on this host")

    if check and result.returncode != 0:
        raise subprocess.CalledProcessError(
            result.returncode,
            result.args,
            output=result.stdout,
            stderr=result.stderr,
        )

    return result


# =============================================================================
# 0. 形式化摘要 ≝  TestAutoDeployer
# =============================================================================
# TestAutoDeployer ≡ Test
# 内涵 ≝ {Test, Deploy, Pipeline}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestAutoDeployer)}
# 功能 ⊢ {Validate, Lint, Test, Commit, Rollback, Pipeline}
# =============================================================================


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------
@pytest.fixture()
def git_repo(tmp_path):
    """Create a real temporary git repo for testing."""
    _run_git(
        ["git", "init", str(tmp_path)],
    )
    _run_git(
        ["git", "-C", str(tmp_path), "config", "user.email", "test@test.com"],
    )
    _run_git(
        ["git", "-C", str(tmp_path), "config", "user.name", "Test"],
    )
    # Initial commit so HEAD exists
    (tmp_path / "README.md").write_text("# Test\n")
    _run_git(
        ["git", "-C", str(tmp_path), "add", "."],
    )
    _run_git(
        ["git", "-C", str(tmp_path), "commit", "-m", "init"],
    )
    return tmp_path


@pytest.fixture()
def deployer(git_repo):
    """AutoDeployer pointed at the temp git repo with lint/test disabled."""
    policy = DeploymentPolicy(
        require_tests=False,
        require_lint=False,
        allowed_paths=["organs/", "tests/"],
    )
    return AutoDeployer(repo_path=str(git_repo), policy=policy)


def _write_organ_file(repo: Path, relpath: str, content: str) -> str:
    """Helper: write a file inside the repo and return its relative path."""
    full = repo / relpath
    full.parent.mkdir(parents=True, exist_ok=True)
    full.write_text(content)
    return relpath


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
class TestValidation:
    def test_validate_within_allowed_paths(self, git_repo, deployer):
        fp = _write_organ_file(git_repo, "organs/hello.py", "x = 1\n")
        ok, _msg = deployer.validate_changes([fp])
        assert ok

    def test_validate_outside_allowed_paths(self, git_repo, deployer):
        fp = _write_organ_file(git_repo, "etc/evil.py", "x = 1\n")
        ok, msg = deployer.validate_changes([fp])
        assert not ok
        assert "outside allowed paths" in msg

    def test_validate_too_many_files(self, git_repo, deployer):
        deployer.policy.max_changed_files = 2
        paths = []
        for i in range(3):
            paths.append(_write_organ_file(git_repo, f"organs/f{i}.py", f"x = {i}\n"))
        ok, msg = deployer.validate_changes(paths)
        assert not ok
        assert "Too many" in msg

    def test_nonexistent_file_validation(self, git_repo, deployer):
        ok, msg = deployer.validate_changes(["organs/ghost.py"])
        assert not ok
        assert "does not exist" in msg

    def test_validate_empty_list(self, git_repo, deployer):
        ok, msg = deployer.validate_changes([])
        assert not ok


# ---------------------------------------------------------------------------
# Tests / Lint
# ---------------------------------------------------------------------------
class TestRunTests:
    def test_run_tests_success(self, git_repo, deployer):
        test_file = git_repo / "tests" / "test_ok.py"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text(
            textwrap.dedent("""\
                def test_pass():
                    assert 1 + 1 == 2
            """)
        )
        ok, out = deployer.run_tests([str(test_file)])
        assert ok, f"Expected tests to pass: {out}"

    def test_run_tests_failure(self, git_repo, deployer):
        test_file = git_repo / "tests" / "test_fail.py"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text(
            textwrap.dedent("""\
                def test_fail():
                    assert False, "intentional failure"
            """)
        )
        ok, out = deployer.run_tests([str(test_file)])
        assert not ok
        assert "fail" in out.lower() or "FAILED" in out


class TestRunLint:
    def test_run_lint_clean(self, git_repo, deployer):
        fp = _write_organ_file(git_repo, "organs/clean.py", 'x = 1\ny = "hello"\n')
        ok, _out = deployer.run_lint([fp])
        assert ok

    def test_run_lint_errors(self, git_repo, deployer):
        # Unused import triggers F401
        fp = _write_organ_file(
            git_repo,
            "organs/dirty.py",
            "import os\nimport sys\nx = 1\n",
        )
        ok, out = deployer.run_lint([fp])
        assert not ok
        assert "F401" in out or "unused" in out.lower() or out != ""


# ---------------------------------------------------------------------------
# Diff / Commit / Rollback
# ---------------------------------------------------------------------------
class TestGitOperations:
    def test_create_diff(self, git_repo, deployer):
        fp = _write_organ_file(git_repo, "organs/mod.py", "a = 1\n")
        _run_git(
            ["git", "-C", str(git_repo), "add", fp],
        )
        _run_git(
            ["git", "-C", str(git_repo), "commit", "-m", "add mod"],
        )
        # Modify tracked file
        (git_repo / fp).write_text("a = 2\n")
        diff = deployer.create_diff([fp])
        assert "a = 2" in diff or "mod.py" in diff

    def test_commit_changes(self, git_repo, deployer):
        fp = _write_organ_file(git_repo, "organs/new.py", "z = 42\n")
        ok, commit_hash = deployer.commit_changes([fp], "test commit")
        assert ok
        assert len(commit_hash) >= 7

        # Verify with git log
        log = _run_git(
            ["git", "-C", str(git_repo), "log", "--oneline", "-1"],
            check=False,
        )
        assert "test commit" in log.stdout

    def test_commit_hash_returned(self, git_repo, deployer):
        fp = _write_organ_file(git_repo, "organs/hashed.py", "h = 1\n")
        ok, commit_hash = deployer.commit_changes([fp], "hash check")
        assert ok
        # Must be a valid hex SHA
        assert all(c in "0123456789abcdef" for c in commit_hash)

    def test_rollback_last_commit(self, git_repo, deployer):
        fp = _write_organ_file(git_repo, "organs/rb.py", "r = 1\n")
        deployer.commit_changes([fp], "will rollback")

        before = _run_git(
            ["git", "-C", str(git_repo), "rev-parse", "HEAD"],
            check=False,
        ).stdout.strip()

        ok, msg = deployer.rollback_last_commit()
        assert ok
        assert "Rolled back" in msg

        after = _run_git(
            ["git", "-C", str(git_repo), "rev-parse", "HEAD"],
            check=False,
        ).stdout.strip()

        assert before != after


# ---------------------------------------------------------------------------
# Full pipeline
# ---------------------------------------------------------------------------
class TestDeployPipeline:
    def test_deploy_full_pipeline(self, git_repo, deployer):
        fp = _write_organ_file(git_repo, "organs/pipe.py", "p = 1\n")
        result = deployer.deploy("RFC-001", [fp], "pipeline test")
        assert result.success
        assert result.phase == "commit"
        assert result.commit_hash is not None

    def test_deploy_lint_failure_stops(self, git_repo):
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=True,
            allowed_paths=["organs/", "tests/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        fp = _write_organ_file(git_repo, "organs/bad_lint.py", "import os\nimport sys\nx = 1\n")
        result = d.deploy("RFC-002", [fp], "lint fail")
        assert not result.success
        assert result.phase == "lint"

        # No commit should have been made
        log = _run_git(
            ["git", "-C", str(git_repo), "log", "--oneline"],
            check=False,
        )
        assert "lint fail" not in log.stdout

    def test_deploy_test_failure_stops(self, git_repo):
        test_file = git_repo / "tests" / "test_boom.py"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("def test_boom():\n    assert False\n")

        policy = DeploymentPolicy(
            require_tests=True,
            require_lint=False,
            allowed_paths=["organs/", "tests/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        fp = _write_organ_file(git_repo, "organs/ok.py", "x = 1\n")
        result = d.deploy("RFC-003", [fp], "test fail", test_paths=[str(test_file)])
        assert not result.success
        assert result.phase == "test"

    def test_deploy_dry_run(self, git_repo):
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            dry_run=True,
            allowed_paths=["organs/", "tests/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        fp = _write_organ_file(git_repo, "organs/dry.py", "d = 1\n")
        result = d.deploy("RFC-DRY", [fp], "dry run")
        assert result.success
        assert result.commit_hash == "dry-run-0000000"

        # No real commit should exist
        log = _run_git(
            ["git", "-C", str(git_repo), "log", "--oneline"],
            check=False,
        )
        assert "dry run" not in log.stdout

    def test_deploy_result_fields(self, git_repo, deployer):
        fp = _write_organ_file(git_repo, "organs/fields.py", "f = 1\n")
        result = deployer.deploy("RFC-F", [fp], "fields check")
        assert isinstance(result, DeploymentResult)
        assert result.rfc_id == "RFC-F"
        assert isinstance(result.success, bool)
        assert isinstance(result.phase, str)
        assert isinstance(result.message, str)
        assert isinstance(result.diff_summary, str)
        assert isinstance(result.test_output, str)
        assert isinstance(result.timestamp, float)
        assert isinstance(result.duration_ms, float)

    def test_deploy_duration_tracked(self, git_repo, deployer):
        fp = _write_organ_file(git_repo, "organs/dur.py", "t = 1\n")
        result = deployer.deploy("RFC-DUR", [fp], "duration")
        assert result.duration_ms > 0


# ---------------------------------------------------------------------------
# Deploy with rollback
# ---------------------------------------------------------------------------
class TestDeployWithRollback:
    def test_deploy_with_rollback_success(self, git_repo, deployer):
        fp = _write_organ_file(git_repo, "organs/keep.py", "k = 1\n")
        test_file = git_repo / "tests" / "test_post_ok.py"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("def test_ok():\n    assert True\n")

        result = deployer.deploy_with_rollback(
            "RFC-RB-OK",
            [fp],
            "keep commit",
            post_commit_test_paths=[str(test_file)],
        )
        assert result.success
        assert result.commit_hash is not None

    def test_deploy_with_rollback_failure(self, git_repo, deployer):
        fp = _write_organ_file(git_repo, "organs/revert.py", "v = 1\n")
        test_file = git_repo / "tests" / "test_post_fail.py"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("def test_fail():\n    assert False\n")

        head_before = _run_git(
            ["git", "-C", str(git_repo), "rev-parse", "HEAD"],
            check=False,
        ).stdout.strip()

        result = deployer.deploy_with_rollback(
            "RFC-RB-FAIL",
            [fp],
            "revert commit",
            post_commit_test_paths=[str(test_file)],
        )
        assert not result.success
        assert result.phase == "rollback"

        head_after = _run_git(
            ["git", "-C", str(git_repo), "rev-parse", "HEAD"],
            check=False,
        ).stdout.strip()

        assert head_before == head_after


# ---------------------------------------------------------------------------
# History / stats
# ---------------------------------------------------------------------------
class TestHistoryAndStats:
    def test_history_tracking(self, git_repo, deployer):
        for i in range(3):
            fp = _write_organ_file(git_repo, f"organs/h{i}.py", f"h = {i}\n")
            deployer.deploy(f"RFC-H{i}", [fp], f"hist {i}")
        assert len(deployer.get_history()) == 3

    def test_stats_computation(self, git_repo, deployer):
        fp1 = _write_organ_file(git_repo, "organs/s1.py", "s = 1\n")
        deployer.deploy("RFC-S1", [fp1], "stat ok")

        result = deployer.deploy("RFC-S2", ["organs/ghost.py"], "stat fail")
        assert not result.success

        stats = deployer.get_stats()
        assert stats["total"] == 2
        assert stats["successes"] == 1
        assert stats["failures"] == 1
        assert stats["avg_duration_ms"] > 0


# ---------------------------------------------------------------------------
# Concurrency
# ---------------------------------------------------------------------------
class TestConcurrency:
    def test_concurrent_deploys(self, git_repo, deployer):
        results: list[DeploymentResult] = []
        errors: list[Exception] = []

        def _do_deploy(idx: int) -> None:
            try:
                fp = _write_organ_file(git_repo, f"organs/c{idx}.py", f"c = {idx}\n")
                r = deployer.deploy(f"RFC-C{idx}", [fp], f"concurrent {idx}")
                results.append(r)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=_do_deploy, args=(i,)) for i in range(3)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=60)

        assert not errors, f"Thread errors: {errors}"
        assert len(results) == 3


# ---------------------------------------------------------------------------
# Custom policy
# ---------------------------------------------------------------------------
class TestCustomPolicy:
    def test_custom_policy(self, git_repo):
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            commit_prefix="chore(custom)",
            max_changed_files=1,
            allowed_paths=["organs/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        fp = _write_organ_file(git_repo, "organs/custom.py", "c = 1\n")
        result = d.deploy("RFC-CUS", [fp], "custom policy")
        assert result.success

        log = _run_git(
            ["git", "-C", str(git_repo), "log", "--oneline", "-1"],
            check=False,
        )
        assert "chore(custom)" in log.stdout


# ---------------------------------------------------------------------------
# Timeout handling
# ---------------------------------------------------------------------------
class TestTimeout:
    def test_subprocess_timeout(self, git_repo):
        policy = DeploymentPolicy(
            require_tests=True,
            require_lint=False,
            test_command="sleep 999",
            allowed_paths=["organs/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        # Override module-level timeout for this test
        import organs.D_Genesis.organs.auto_deployer as mod

        original = mod._SUBPROCESS_TIMEOUT
        mod._SUBPROCESS_TIMEOUT = 1
        try:
            fp = _write_organ_file(git_repo, "organs/slow.py", "s = 1\n")
            result = d.deploy("RFC-SLOW", [fp], "timeout test")
            assert not result.success
            assert "timed out" in result.message.lower() or "timeout" in result.message.lower()
        finally:
            mod._SUBPROCESS_TIMEOUT = original
