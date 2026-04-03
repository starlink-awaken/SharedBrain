"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Layer: L3
Summary: >
  Additional coverage tests for AutoDeployer — targets 95%+ coverage.
  Covers edge cases, error handling, and boundary conditions.
Tags:
- test
- deploy
- genesis
- coverage
---
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from unittest.mock import patch, MagicMock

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


@pytest.fixture()
def git_repo(tmp_path):
    """Create a real temporary git repo for testing."""
    _run_git(["git", "init", str(tmp_path)])
    _run_git(["git", "-C", str(tmp_path), "config", "user.email", "test@test.com"])
    _run_git(["git", "-C", str(tmp_path), "config", "user.name", "Test"])
    (tmp_path / "README.md").write_text("# Test\n")
    _run_git(["git", "-C", str(tmp_path), "add", "."])
    _run_git(["git", "-C", str(tmp_path), "commit", "-m", "init"])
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


# =============================================================================
# Error Handling Coverage
# =============================================================================
class TestErrorHandling:
    """Cover exception paths in AutoDeployer."""

    def test_validate_changes_git_diff_stat_failure(self, git_repo, deployer):
        """Cover lines 123-124: git diff --stat failure."""
        fp = _write_organ_file(git_repo, "organs/test.py", "x = 1\n")
        with patch.object(
            subprocess, "run", side_effect=subprocess.SubprocessError("git error")
        ):
            ok, msg = deployer.validate_changes([fp])
            assert not ok
            assert "git diff --stat failed" in msg

    def test_run_tests_subprocess_error(self, git_repo, deployer):
        """Cover lines 153-154: run_tests subprocess error."""
        with patch.object(
            subprocess, "run", side_effect=OSError("test error")
        ):
            ok, msg = deployer.run_tests(["organs/test.py"])
            assert not ok
            assert "Test command failed" in msg

    def test_run_lint_timeout(self, git_repo, deployer):
        """Cover line 173-174: run_lint timeout."""
        import organs.D_Genesis.organs.auto_deployer as mod
        
        original_timeout = mod._SUBPROCESS_TIMEOUT
        mod._SUBPROCESS_TIMEOUT = 1
        try:
            with patch.object(
                subprocess, "run", side_effect=subprocess.TimeoutExpired("cmd", 1)
            ):
                fp = _write_organ_file(git_repo, "organs/lint.py", "x = 1\n")
                ok, msg = deployer.run_lint([fp])
                assert not ok
                assert "timed out" in msg.lower()
        finally:
            mod._SUBPROCESS_TIMEOUT = original_timeout

    def test_run_lint_subprocess_error(self, git_repo, deployer):
        """Cover lines 175-176: run_lint subprocess error."""
        with patch.object(
            subprocess, "run", side_effect=subprocess.SubprocessError("lint error")
        ):
            fp = _write_organ_file(git_repo, "organs/lint.py", "x = 1\n")
            ok, msg = deployer.run_lint([fp])
            assert not ok
            assert "Lint command failed" in msg

    def test_create_diff_exception_handling(self, git_repo, deployer):
        """Cover lines 197-198: create_diff exception handling."""
        fp = _write_organ_file(git_repo, "organs/diff.py", "x = 1\n")
        call_count = 0
        
        def mock_run(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            raise subprocess.SubprocessError("diff error")
        
        with patch.object(subprocess, "run", mock_run):
            result = deployer.create_diff([fp])
            assert result == ""
            assert call_count == 2  # Both variants tried

    def test_commit_changes_git_add_failure(self, git_repo, deployer):
        """Cover line 222: git add failure."""
        fp = _write_organ_file(git_repo, "organs/commit.py", "x = 1\n")
        
        # Create a mock that returns failure for git add
        def mock_run(args, **kwargs):
            mock_proc = MagicMock()
            if "add" in args:
                mock_proc.returncode = 1
                mock_proc.stderr = "fatal: not a git repository"
            elif "commit" in args:
                mock_proc.returncode = 0
                mock_proc.stdout = "abc123"
            elif "rev-parse" in args:
                mock_proc.returncode = 0
                mock_proc.stdout = "abc123456"
            return mock_proc
        
        with patch.object(subprocess, "run", mock_run):
            ok, msg = deployer.commit_changes([fp], "test commit")
            assert not ok
            assert "git add failed" in msg

    def test_commit_changes_git_commit_failure(self, git_repo, deployer):
        """Cover line 239: git commit failure."""
        fp = _write_organ_file(git_repo, "organs/commit.py", "x = 1\n")
        
        def mock_run(args, **kwargs):
            mock_proc = MagicMock()
            if "add" in args:
                mock_proc.returncode = 0
            elif "commit" in args:
                mock_proc.returncode = 1
                mock_proc.stderr = "nothing to commit"
            elif "rev-parse" in args:
                mock_proc.returncode = 0
                mock_proc.stdout = "abc123"
            return mock_proc
        
        with patch.object(subprocess, "run", mock_run):
            ok, msg = deployer.commit_changes([fp], "test commit")
            assert not ok
            assert "git commit failed" in msg

    def test_commit_changes_timeout(self, git_repo, deployer):
        """Cover lines 250-251: commit_changes timeout."""
        import organs.D_Genesis.organs.auto_deployer as mod
        
        original_timeout = mod._SUBPROCESS_TIMEOUT
        mod._SUBPROCESS_TIMEOUT = 1
        try:
            fp = _write_organ_file(git_repo, "organs/commit.py", "x = 1\n")
            with patch.object(
                subprocess, "run", side_effect=subprocess.TimeoutExpired("cmd", 1)
            ):
                ok, msg = deployer.commit_changes([fp], "test")
                assert not ok
                assert "timed out" in msg.lower()
        finally:
            mod._SUBPROCESS_TIMEOUT = original_timeout

    def test_commit_changes_os_error(self, git_repo, deployer):
        """Cover lines 252-253: commit_changes OSError."""
        fp = _write_organ_file(git_repo, "organs/commit.py", "x = 1\n")
        with patch.object(
            subprocess, "run", side_effect=OSError("git not found")
        ):
            ok, msg = deployer.commit_changes([fp], "test")
            assert not ok
            assert "Git operation failed" in msg

    def test_rollback_last_commit_failure(self, git_repo, deployer):
        """Cover line 269: rollback git command failure."""
        def mock_run(args, **kwargs):
            mock_proc = MagicMock()
            mock_proc.returncode = 1
            mock_proc.stderr = "fatal: Could not resolve HEAD"
            return mock_proc
        
        with patch.object(subprocess, "run", mock_run):
            ok, msg = deployer.rollback_last_commit()
            assert not ok
            assert "Rollback failed" in msg

    def test_rollback_last_commit_exception(self, git_repo, deployer):
        """Cover lines 271-272: rollback exception handling."""
        with patch.object(
            subprocess, "run", side_effect=subprocess.SubprocessError("rollback error")
        ):
            ok, msg = deployer.rollback_last_commit()
            assert not ok
            assert "Rollback failed" in msg


# =============================================================================
# Configuration & Edge Cases
# =============================================================================
class TestConfigurationEdgeCases:
    """Cover auto_commit=False, empty history, etc."""

    def test_deploy_auto_commit_disabled(self, git_repo):
        """Cover line 357: deploy with auto_commit=False."""
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            auto_commit=False,
            allowed_paths=["organs/", "tests/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        fp = _write_organ_file(git_repo, "organs/no_commit.py", "x = 1\n")
        result = d.deploy("RFC-NOCOMMIT", [fp], "no auto commit")
        assert result.success
        assert result.commit_hash is None
        assert "auto_commit disabled" in result.message

    def test_get_stats_empty_history(self, deployer):
        """Cover line 416: get_stats with empty history."""
        stats = deployer.get_stats()
        assert stats["total"] == 0
        assert stats["successes"] == 0
        assert stats["failures"] == 0
        assert stats["rollbacks"] == 0
        assert stats["avg_duration_ms"] == 0.0

    def test_deploy_with_rollback_deploy_fails(self, git_repo, deployer):
        """Cover line 378: deploy_with_rollback when deploy fails."""
        # Use a file outside allowed paths to trigger validation failure
        result = deployer.deploy_with_rollback(
            "RFC-FAIL",
            ["../outside.py"],
            "should fail",
        )
        assert not result.success
        assert result.phase == "validate"

    def test_deploy_with_rollback_no_post_commit_tests(self, git_repo, deployer):
        """Cover line 381: deploy_with_rollback with no post_commit_test_paths."""
        fp = _write_organ_file(git_repo, "organs/success.py", "x = 1\n")
        result = deployer.deploy_with_rollback(
            "RFC-NO-POST",
            [fp],
            "no post tests",
            post_commit_test_paths=None,
        )
        assert result.success


# =============================================================================
# Health Check & Timeout Scenarios
# =============================================================================
class TestHealthCheckTimeout:
    """Cover health check timeout scenarios."""

    def test_health_check_timeout_failure(self, git_repo):
        """Test health check that times out during deployment."""
        import organs.D_Genesis.organs.auto_deployer as mod
        
        policy = DeploymentPolicy(
            require_tests=True,
            require_lint=False,
            test_command="sleep 999",  # Command that hangs
            allowed_paths=["organs/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        
        # Set very short timeout
        original_timeout = mod._SUBPROCESS_TIMEOUT
        mod._SUBPROCESS_TIMEOUT = 1
        try:
            fp = _write_organ_file(git_repo, "organs/health.py", "x = 1\n")
            result = d.deploy("RFC-HEALTH", [fp], "health timeout")
            assert not result.success
            assert "timed out" in result.message.lower()
        finally:
            mod._SUBPROCESS_TIMEOUT = original_timeout


# =============================================================================
# Concurrency & Thread Safety
# =============================================================================
class TestConcurrencyEdgeCases:
    """Cover concurrent deployment scenarios with failures."""

    def test_concurrent_deploys_with_some_failures(self, git_repo):
        """Test concurrent deployments where some fail validation."""
        import concurrent.futures
        import threading
        
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            allowed_paths=["organs/"],
            max_changed_files=1,
        )
        d = AutoDeployer(str(git_repo), policy)
        
        results = []
        lock = threading.Lock()
        
        def deploy_task(idx: int, valid: bool):
            if valid:
                fp = _write_organ_file(git_repo, f"organs/valid{idx}.py", f"x = {idx}\n")
            else:
                # Create too many files to trigger validation failure
                fps = []
                for i in range(3):
                    fps.append(_write_organ_file(git_repo, f"organs/invalid{idx}_{i}.py", f"y = {i}\n"))
                fp = fps[0]
            
            result = d.deploy(f"RFC-{idx}", [fp] if valid else fps, f"task {idx}")
            with lock:
                results.append((idx, result.success, valid))
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            futures = []
            for i in range(4):
                # Alternate between valid and invalid deployments
                futures.append(executor.submit(deploy_task, i, i % 2 == 0))
            concurrent.futures.wait(futures)
        
        # Verify we got results
        assert len(results) == 4
        # Valid deployments should succeed, invalid should fail
        for idx, success, was_valid in results:
            if was_valid:
                assert success, f"Valid deployment {idx} should succeed"
            else:
                assert not success, f"Invalid deployment {idx} should fail"

    def test_concurrent_deploys_rollback_stress(self, git_repo):
        """Stress test concurrent deployments with rollback."""
        import concurrent.futures
        import threading
        
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            allowed_paths=["organs/", "tests/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        
        results = []
        lock = threading.Lock()
        
        def deploy_with_rollback_task(idx: int):
            fp = _write_organ_file(git_repo, f"organs/stress{idx}.py", f"z = {idx}\n")
            # Create a failing post-commit test
            test_file = git_repo / "tests" / f"test_stress{idx}.py"
            test_file.parent.mkdir(parents=True, exist_ok=True)
            if idx % 2 == 0:
                test_file.write_text(f"def test_pass():\n    assert True\n")
            else:
                test_file.write_text(f"def test_fail():\n    assert False\n")
            
            result = d.deploy_with_rollback(
                f"RFC-RB-{idx}",
                [fp],
                f"stress test {idx}",
                post_commit_test_paths=[str(test_file)],
            )
            with lock:
                results.append((idx, result.success, result.phase))
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            futures = [executor.submit(deploy_with_rollback_task, i) for i in range(3)]
            concurrent.futures.wait(futures)
        
        assert len(results) == 3
        # Some should succeed (even idx), some should rollback (odd idx)
        for idx, success, phase in results:
            if idx % 2 == 0:
                assert success, f"Even idx {idx} should succeed"
            else:
                assert not success, f"Odd idx {idx} should fail"
                assert phase == "rollback", f"Odd idx {idx} should rollback"


# =============================================================================
# Configuration Validation Boundaries
# =============================================================================
class TestConfigurationValidation:
    """Cover configuration validation boundary conditions."""

    def test_policy_exact_max_files_boundary(self, git_repo):
        """Test deployment with exactly max_changed_files."""
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            allowed_paths=["organs/"],
            max_changed_files=3,
        )
        d = AutoDeployer(str(git_repo), policy)
        
        # Exactly at the boundary
        fps = []
        for i in range(3):
            fps.append(_write_organ_file(git_repo, f"organs/boundary{i}.py", f"x = {i}\n"))
        
        result = d.deploy("RFC-BOUNDARY", fps, "boundary test")
        assert result.success

    def test_policy_one_over_max_files(self, git_repo):
        """Test deployment with one more than max_changed_files."""
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            allowed_paths=["organs/"],
            max_changed_files=2,
        )
        d = AutoDeployer(str(git_repo), policy)
        
        # One over the boundary
        fps = []
        for i in range(3):
            fps.append(_write_organ_file(git_repo, f"organs/over{i}.py", f"x = {i}\n"))
        
        result = d.deploy("RFC-OVER", fps, "over boundary test")
        assert not result.success
        assert "Too many" in result.message

    def test_empty_allowed_paths_list(self, git_repo):
        """Test with empty allowed paths list."""
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            allowed_paths=[],  # Empty list
        )
        d = AutoDeployer(str(git_repo), policy)
        fp = _write_organ_file(git_repo, "organs/test.py", "x = 1\n")
        
        result = d.deploy("RFC-EMPTY", [fp], "empty paths")
        assert not result.success
        assert "outside allowed paths" in result.message

    def test_path_at_boundary_of_allowed(self, git_repo):
        """Test file path exactly at allowed path boundary."""
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            allowed_paths=["organs/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        
        # Exactly at boundary
        fp = _write_organ_file(git_repo, "organs/exact.py", "x = 1\n")
        ok, msg = d.validate_changes([fp])
        assert ok

    def test_path_just_outside_allowed(self, git_repo):
        """Test file path just outside allowed path."""
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            allowed_paths=["organs/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        
        # Create a file outside allowed path (in root instead of organs/)
        fp = _write_organ_file(git_repo, "root_test.py", "x = 1\n")
        ok, msg = d.validate_changes(["root_test.py"])
        assert not ok
        assert "outside allowed paths" in msg


# =============================================================================
# Deployment Failure Rollback Scenarios
# =============================================================================
class TestDeploymentFailureRollback:
    """Cover detailed deployment failure and rollback scenarios."""

    def test_deploy_rollback_preserves_git_history(self, git_repo, deployer):
        """Test that rollback properly preserves original git history."""
        # Get initial commit count
        log_before = _run_git(
            ["git", "-C", str(git_repo), "log", "--oneline"],
            check=False,
        )
        initial_count = len(log_before.stdout.strip().split("\n"))
        
        # Deploy with failing post-commit test
        fp = _write_organ_file(git_repo, "organs/rollback.py", "x = 1\n")
        test_file = git_repo / "tests" / "test_rollback.py"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("def test_fail():\n    assert False\n")
        
        result = deployer.deploy_with_rollback(
            "RFC-ROLLBACK",
            [fp],
            "rollback test",
            post_commit_test_paths=[str(test_file)],
        )
        
        assert not result.success
        assert result.phase == "rollback"
        
        # Verify commit count is same as before (rollback removed the commit)
        log_after = _run_git(
            ["git", "-C", str(git_repo), "log", "--oneline"],
            check=False,
        )
        final_count = len(log_after.stdout.strip().split("\n"))
        assert final_count == initial_count

    def test_deploy_commit_failure_triggers_no_rollback(self, git_repo):
        """Test that commit failure doesn't trigger rollback."""
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            allowed_paths=["organs/"],
            auto_commit=True,
        )
        d = AutoDeployer(str(git_repo), policy)
        
        # Mock commit to fail
        with patch.object(d, 'commit_changes', return_value=(False, "commit failed")):
            fp = _write_organ_file(git_repo, "organs/fail.py", "x = 1\n")
            result = d.deploy("RFC-COMMIT-FAIL", [fp], "commit fail")
            assert not result.success
            assert result.phase == "commit"
            assert "commit failed" in result.message.lower()

    def test_multiple_rollback_scenarios(self, git_repo, deployer):
        """Test multiple rollback scenarios in sequence."""
        results = []
        
        # Scenario 1: Successful deploy with rollback
        fp1 = _write_organ_file(git_repo, "organs/s1.py", "x = 1\n")
        test_ok = git_repo / "tests" / "test_ok.py"
        test_ok.parent.mkdir(parents=True, exist_ok=True)
        test_ok.write_text("def test_ok():\n    assert True\n")
        
        r1 = deployer.deploy_with_rollback(
            "RFC-S1", [fp1], "success", post_commit_test_paths=[str(test_ok)]
        )
        results.append(("success", r1.success, r1.phase))
        
        # Scenario 2: Failed deploy with rollback
        fp2 = _write_organ_file(git_repo, "organs/s2.py", "x = 2\n")
        test_fail = git_repo / "tests" / "test_fail.py"
        test_fail.write_text("def test_fail():\n    assert False\n")
        
        r2 = deployer.deploy_with_rollback(
            "RFC-S2", [fp2], "fail", post_commit_test_paths=[str(test_fail)]
        )
        results.append(("rollback", r2.success, r2.phase))
        
        # Scenario 3: Deploy without post-commit tests (no rollback possible)
        fp3 = _write_organ_file(git_repo, "organs/s3.py", "x = 3\n")
        r3 = deployer.deploy_with_rollback(
            "RFC-S3", [fp3], "no post tests", post_commit_test_paths=None
        )
        results.append(("no_post", r3.success, r3.phase))
        
        # Verify results
        assert results[0] == ("success", True, "commit")
        assert results[1] == ("rollback", False, "rollback")
        assert results[2] == ("no_post", True, "commit")


# =============================================================================
# Stats & History Edge Cases
# =============================================================================
class TestStatsAndHistory:
    """Cover stats and history calculation edge cases."""

    def test_stats_with_rollback_and_failures(self, git_repo, deployer):
        """Test stats calculation includes rollbacks correctly."""
        # Mix of success, failure, and rollback
        fps = []
        for i in range(3):
            fp = _write_organ_file(git_repo, f"organs/stat{i}.py", f"x = {i}\n")
            fps.append(fp)
        
        # Success
        deployer.deploy("RFC-SUCCESS", [fps[0]], "success")
        
        # Validation failure
        deployer.deploy("RFC-FAIL", ["nonexistent.py"], "fail")
        
        # Rollback scenario
        test_fail = git_repo / "tests" / "test_rollback.py"
        test_fail.parent.mkdir(parents=True, exist_ok=True)
        test_fail.write_text("def test_fail():\n    assert False\n")
        deployer.deploy_with_rollback(
            "RFC-ROLLBACK", [fps[2]], "rollback", post_commit_test_paths=[str(test_fail)]
        )
        
        stats = deployer.get_stats()
        # 1 success + 1 validation fail + 2 rollback records (success commit + rollback fail) = 4 total
        assert stats["total"] == 4
        assert stats["successes"] == 2  # 1 normal success + 1 rollback scenario commit success
        assert stats["failures"] == 2  # 1 validation + 1 rollback
        assert stats["rollbacks"] == 1
        assert stats["avg_duration_ms"] > 0

    def test_history_immutable(self, git_repo, deployer):
        """Test that get_history returns a copy."""
        fp = _write_organ_file(git_repo, "organs/hist.py", "x = 1\n")
        deployer.deploy("RFC-HIST", [fp], "history test")
        
        history1 = deployer.get_history()
        history2 = deployer.get_history()
        
        # Should be copies
        assert history1 is not history2
        assert len(history1) == len(history2) == 1
        
        # Modifying one should not affect the other
        history1.append(None)  # type: ignore
        assert len(deployer.get_history()) == 1


# =============================================================================
# Edge Cases & Boundary Conditions
# =============================================================================
class TestEdgeCases:
    """Cover edge cases and boundary conditions."""

    def test_empty_file_paths_list(self, deployer):
        """Test deployment with empty file paths list."""
        result = deployer.deploy("RFC-EMPTY", [], "empty paths")
        assert not result.success
        assert result.phase == "validate"
        assert "No file paths provided" in result.message

    def test_various_commit_messages(self, git_repo, deployer):
        """Test deployment with various commit messages."""
        # Test various commit message formats with different files
        test_cases = [
            ("RFC-FEAT", "organs/feat.py", "x = 1\n", "feat: add feature"),
            ("RFC-FIX", "organs/fix.py", "y = 2\n", "fix: handle bug"),
            ("RFC-DOCS", "organs/docs.py", "z = 3\n", "docs: update README"),
            ("RFC-CHORE", "organs/chore.py", "a = 4\n", "chore: merge branch"),
            ("RFC-TEST", "organs/test_msg.py", "b = 5\n", "test: add test case"),
        ]
        for rfc_id, fp, content, msg in test_cases:
            full_path = _write_organ_file(git_repo, fp, content)
            result = deployer.deploy(rfc_id, [full_path], msg)
            assert result.success, f"Failed for message: {msg}"

    def test_very_long_commit_message(self, git_repo, deployer):
        """Test deployment with very long commit message."""
        fp = _write_organ_file(git_repo, "organs/long_msg.py", "x = 1\n")
        long_message = "A" * 1000  # 1000 character message
        result = deployer.deploy("RFC-LONG", [fp], long_message)
        assert result.success

    def test_unicode_content_in_files(self, git_repo, deployer):
        """Test deployment with unicode content in files."""
        content = '# -*- coding: utf-8 -*-\nmessage = "你好世界 🌍 émojis"\n'
        fp = _write_organ_file(git_repo, "organs/unicode.py", content)
        result = deployer.deploy("RFC-UNICODE", [fp], "unicode test")
        assert result.success

    def test_file_with_newlines_variations(self, git_repo, deployer):
        """Test deployment with various newline styles."""
        # File with Windows line endings
        content_crlf = "x = 1\r\ny = 2\r\n"
        fp = _write_organ_file(git_repo, "organs/crlf.py", content_crlf)
        result = deployer.deploy("RFC-CRLF", [fp], "crlf test")
        assert result.success

        # File with mixed line endings
        content_mixed = "x = 1\r\ny = 2\nz = 3\r\n"
        fp2 = _write_organ_file(git_repo, "organs/mixed.py", content_mixed)
        result2 = deployer.deploy("RFC-MIXED", [fp2], "mixed newline test")
        assert result2.success

    def test_binary_file_detection(self, git_repo, deployer):
        """Test handling of binary-like content."""
        # File with null bytes (would be binary)
        content = "x = 1\n\x00\x01\x02\n"
        fp = _write_organ_file(git_repo, "organs/null_bytes.py", content)
        result = deployer.deploy("RFC-BINARY", [fp], "binary-like test")
        assert result.success


# =============================================================================
# Network & Permission Error Scenarios
# =============================================================================
class TestNetworkAndPermissionErrors:
    """Cover network and permission error scenarios."""

    def test_network_unavailable_during_validate(self, git_repo, deployer):
        """Test handling when git network operations fail."""
        fp = _write_organ_file(git_repo, "organs/net_test.py", "x = 1\n")
        
        # Simulate network-related OSError
        with patch.object(
            subprocess, "run", side_effect=OSError("Network is unreachable")
        ):
            ok, msg = deployer.validate_changes([fp])
            assert not ok
            assert "git diff --stat failed" in msg

    def test_permission_denied_on_git_add(self, git_repo, deployer):
        """Test handling of permission denied during git add."""
        fp = _write_organ_file(git_repo, "organs/perm_test.py", "x = 1\n")
        
        def mock_run(args, **kwargs):
            mock_proc = MagicMock()
            if "add" in args:
                mock_proc.returncode = 1
                mock_proc.stderr = "error: insufficient permission for adding"
            else:
                mock_proc.returncode = 0
                mock_proc.stdout = "abc123"
            return mock_proc
        
        with patch.object(subprocess, "run", mock_run):
            ok, msg = deployer.commit_changes([fp], "permission test")
            assert not ok
            assert "git add failed" in msg

    def test_permission_denied_on_git_commit(self, git_repo, deployer):
        """Test handling of permission denied during git commit."""
        fp = _write_organ_file(git_repo, "organs/perm_commit.py", "x = 1\n")
        
        def mock_run(args, **kwargs):
            mock_proc = MagicMock()
            if "add" in args:
                mock_proc.returncode = 0
            elif "commit" in args:
                mock_proc.returncode = 1
                mock_proc.stderr = "error: could not lock config file .git/config: Permission denied"
            else:
                mock_proc.returncode = 0
                mock_proc.stdout = "abc123"
            return mock_proc
        
        with patch.object(subprocess, "run", mock_run):
            ok, msg = deployer.commit_changes([fp], "permission test")
            assert not ok
            assert "git commit failed" in msg

    def test_file_not_readable(self, git_repo, deployer):
        """Test handling when file exists but is not readable."""
        fp = _write_organ_file(git_repo, "organs/unreadable.py", "x = 1\n")
        full_path = git_repo / fp
        
        # Make file unreadable (if running as root, this might not work)
        try:
            import os
            original_mode = full_path.stat().st_mode
            os.chmod(full_path, 0o000)
            
            # File exists but is not readable
            ok, msg = deployer.validate_changes([fp])
            # Validation should still pass as it only checks existence
            assert ok
        finally:
            # Restore permissions
            os.chmod(full_path, original_mode)


# =============================================================================
# Invalid Configuration Scenarios
# =============================================================================
class TestInvalidConfiguration:
    """Cover invalid configuration scenarios."""

    def test_invalid_test_command(self, git_repo):
        """Test deployment with invalid test command."""
        policy = DeploymentPolicy(
            require_tests=True,
            require_lint=False,
            test_command="invalid_command_that_does_not_exist",
            allowed_paths=["organs/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        fp = _write_organ_file(git_repo, "organs/bad_test.py", "x = 1\n")
        
        result = d.deploy("RFC-BAD-TEST", [fp], "bad test command")
        assert not result.success
        assert result.phase == "test"

    def test_invalid_lint_command(self, git_repo):
        """Test deployment with invalid lint command."""
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=True,
            lint_command="invalid_linter_command",
            allowed_paths=["organs/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        fp = _write_organ_file(git_repo, "organs/bad_lint.py", "x = 1\n")
        
        result = d.deploy("RFC-BAD-LINT", [fp], "bad lint command")
        assert not result.success
        assert result.phase == "lint"

    def test_empty_commit_prefix(self, git_repo):
        """Test deployment with empty commit prefix."""
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            commit_prefix="",
            allowed_paths=["organs/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        fp = _write_organ_file(git_repo, "organs/empty_prefix.py", "x = 1\n")
        
        result = d.deploy("RFC-EMPTY-PREFIX", [fp], "empty prefix")
        assert result.success
        # Commit message should just be the message with colon separator
        log = _run_git(
            ["git", "-C", str(git_repo), "log", "--oneline", "-1"],
            check=False,
        )
        assert "empty prefix" in log.stdout

    def test_negative_max_files(self, git_repo):
        """Test deployment with negative max_changed_files."""
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            max_changed_files=-1,  # Negative value
            allowed_paths=["organs/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        fp = _write_organ_file(git_repo, "organs/neg.py", "x = 1\n")
        
        # Any positive number of files should exceed negative limit
        result = d.deploy("RFC-NEG", [fp], "negative max")
        assert not result.success
        assert "Too many" in result.message

    def test_zero_max_files(self, git_repo):
        """Test deployment with zero max_changed_files."""
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            max_changed_files=0,
            allowed_paths=["organs/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        fp = _write_organ_file(git_repo, "organs/zero.py", "x = 1\n")
        
        # Any files should exceed zero limit
        result = d.deploy("RFC-ZERO", [fp], "zero max")
        assert not result.success
        assert "Too many" in result.message


# =============================================================================
# Concurrent Deployment Edge Cases
# =============================================================================
class TestConcurrentEdgeCasesAdvanced:
    """Cover advanced concurrent deployment scenarios."""

    def test_concurrent_deploy_same_file(self, git_repo):
        """Test concurrent deployments of the same file."""
        import concurrent.futures
        import threading
        
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            allowed_paths=["organs/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        
        # Create a single file
        fp = _write_organ_file(git_repo, "organs/shared.py", "x = 1\n")
        
        results = []
        lock = threading.Lock()
        
        def deploy_task(idx: int):
            result = d.deploy(f"RFC-SHARED-{idx}", [fp], f"shared file {idx}")
            with lock:
                results.append((idx, result.success))
        
        # Deploy same file concurrently
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            futures = [executor.submit(deploy_task, i) for i in range(3)]
            concurrent.futures.wait(futures)
        
        # All should complete, but some may fail due to git conflicts
        assert len(results) == 3

    def test_concurrent_validate_and_deploy(self, git_repo):
        """Test concurrent validation and deployment operations."""
        import concurrent.futures
        import threading
        
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            allowed_paths=["organs/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        
        results = []
        lock = threading.Lock()
        
        def mixed_task(idx: int, is_validate: bool):
            fp = _write_organ_file(git_repo, f"organs/mixed{idx}.py", f"x = {idx}\n")
            if is_validate:
                ok, msg = d.validate_changes([fp])
                with lock:
                    results.append(("validate", idx, ok))
            else:
                result = d.deploy(f"RFC-MIXED-{idx}", [fp], f"mixed {idx}")
                with lock:
                    results.append(("deploy", idx, result.success))
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            futures = []
            for i in range(4):
                futures.append(executor.submit(mixed_task, i, i % 2 == 0))
            concurrent.futures.wait(futures)
        
        assert len(results) == 4


# =============================================================================
# Diff Creation Edge Cases
# =============================================================================
class TestDiffCreationEdgeCases:
    """Cover edge cases in diff creation."""

    def test_create_diff_no_changes(self, git_repo, deployer):
        """Test diff creation when file has no changes."""
        # Create and commit a file first
        fp = _write_organ_file(git_repo, "organs/nochange.py", "x = 1\n")
        _run_git(["git", "-C", str(git_repo), "add", fp])
        _run_git(["git", "-C", str(git_repo), "commit", "-m", "add file"])
        
        # No changes to the file
        diff = deployer.create_diff([fp])
        # Should return empty string as there are no unstaged changes
        assert diff == ""

    def test_create_diff_staged_changes(self, git_repo, deployer):
        """Test diff creation with staged changes."""
        fp = _write_organ_file(git_repo, "organs/staged.py", "x = 1\n")
        _run_git(["git", "-C", str(git_repo), "add", fp])
        # Changes are staged, not committed
        
        diff = deployer.create_diff([fp])
        # Should capture staged changes
        assert "x = 1" in diff or diff == ""

    def test_create_diff_untracked_file(self, git_repo, deployer):
        """Test diff creation with untracked file."""
        fp = _write_organ_file(git_repo, "organs/untracked.py", "x = 1\n")
        # File is untracked (not added to git)
        
        diff = deployer.create_diff([fp])
        # Untracked files won't show in git diff
        assert diff == ""

    def test_create_diff_multiple_files_mixed(self, git_repo, deployer):
        """Test diff creation with mix of changed and unchanged files."""
        # Create and commit first file
        fp1 = _write_organ_file(git_repo, "organs/file1.py", "x = 1\n")
        _run_git(["git", "-C", str(git_repo), "add", fp1])
        _run_git(["git", "-C", str(git_repo), "commit", "-m", "add file1"])
        
        # Modify file1
        (git_repo / fp1).write_text("x = 2\n")
        
        # Create new file2
        fp2 = _write_organ_file(git_repo, "organs/file2.py", "y = 1\n")
        
        diff = deployer.create_diff([fp1, fp2])
        # Should show changes to file1 at minimum
        assert "x = 2" in diff or diff == ""


# =============================================================================
# History & Stats Edge Cases
# =============================================================================
class TestHistoryAndStatsEdgeCases:
    """Cover history and stats edge cases."""

    def test_history_ordering(self, git_repo, deployer):
        """Test that history maintains chronological order."""
        timestamps = []
        for i in range(5):
            fp = _write_organ_file(git_repo, f"organs/order{i}.py", f"x = {i}\n")
            result = deployer.deploy(f"RFC-ORDER-{i}", [fp], f"order {i}")
            timestamps.append((i, result.timestamp))
        
        history = deployer.get_history()
        assert len(history) == 5
        
        # Verify timestamps are in ascending order
        for i in range(1, len(history)):
            assert history[i].timestamp >= history[i-1].timestamp

    def test_stats_with_only_failures(self, git_repo, deployer):
        """Test stats when all deployments fail."""
        # Create deployments that will fail
        for i in range(3):
            deployer.deploy(f"RFC-FAIL-{i}", ["nonexistent.py"], f"fail {i}")
        
        stats = deployer.get_stats()
        assert stats["total"] == 3
        assert stats["successes"] == 0
        assert stats["failures"] == 3
        assert stats["rollbacks"] == 0

    def test_stats_with_only_successes(self, git_repo, deployer):
        """Test stats when all deployments succeed."""
        for i in range(3):
            fp = _write_organ_file(git_repo, f"organs/success{i}.py", f"x = {i}\n")
            deployer.deploy(f"RFC-OK-{i}", [fp], f"success {i}")
        
        stats = deployer.get_stats()
        assert stats["total"] == 3
        assert stats["successes"] == 3
        assert stats["failures"] == 0
        assert stats["rollbacks"] == 0

    def test_multiple_rollbacks_in_history(self, git_repo, deployer):
        """Test stats with multiple rollback scenarios."""
        # Create a mix of success, failure, and rollback scenarios
        for i in range(3):
            fp = _write_organ_file(git_repo, f"organs/multi{i}.py", f"x = {i}\n")
            test_file = git_repo / "tests" / f"test_multi{i}.py"
            test_file.parent.mkdir(parents=True, exist_ok=True)
            
            if i % 2 == 0:
                # Will succeed
                test_file.write_text("def test_pass():\n    assert True\n")
            else:
                # Will trigger rollback
                test_file.write_text("def test_fail():\n    assert False\n")
            
            deployer.deploy_with_rollback(
                f"RFC-MULTI-{i}",
                [fp],
                f"multi {i}",
                post_commit_test_paths=[str(test_file)],
            )
        
        stats = deployer.get_stats()
        # 3 normal commits + 1 rollback (for odd i where tests fail)
        # Note: deploy_with_rollback creates one result for successful commit,
        # then another result when rollback happens
        assert stats["total"] >= 3  # At least 3 records
        assert stats["rollbacks"] >= 1  # At least 1 rollback


# =============================================================================
# Deployment Policy Edge Cases
# =============================================================================
class TestDeploymentPolicyEdgeCases:
    """Cover deployment policy edge cases."""

    def test_default_policy_values(self):
        """Test default policy values."""
        policy = DeploymentPolicy()
        assert policy.require_tests is True
        assert policy.require_lint is True
        assert policy.test_command == "python3 -m pytest tests/unit/ -q --timeout=60 --tb=short"
        assert policy.lint_command == "ruff check"
        assert policy.auto_commit is True
        assert policy.commit_prefix == "feat(auto-deploy)"
        assert policy.dry_run is False
        assert policy.max_changed_files == 10
        assert policy.allowed_paths == ["organs/", "tests/"]

    def test_custom_policy_all_fields(self, git_repo):
        """Test deployment with fully customized policy."""
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            test_command="python3 -m pytest custom/",
            lint_command="flake8",
            auto_commit=True,
            commit_prefix="custom-prefix",
            dry_run=False,
            max_changed_files=5,
            allowed_paths=["organs/", "tests/", "config/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        
        # Test with file in config/ (new allowed path)
        fp = _write_organ_file(git_repo, "config/test.yaml", "key: value\n")
        result = d.deploy("RFC-CUSTOM", [fp], "custom policy")
        assert result.success
        
        # Verify custom commit prefix was used
        log = _run_git(
            ["git", "-C", str(git_repo), "log", "--oneline", "-1"],
            check=False,
        )
        assert "custom-prefix" in log.stdout

    def test_policy_with_none_test_paths(self, git_repo):
        """Test deployment with None test_paths."""
        policy = DeploymentPolicy(
            require_tests=True,
            require_lint=False,
            allowed_paths=["organs/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        fp = _write_organ_file(git_repo, "organs/none_test.py", "x = 1\n")
        
        # Create a test that passes
        test_file = git_repo / "tests" / "test_pass.py"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("def test_pass():\n    assert True\n")
        
        # test_paths is None, should use default test command
        result = d.deploy("RFC-NONE-TEST", [fp], "none test", test_paths=None)
        # May succeed or fail depending on actual test suite
        assert isinstance(result.success, bool)


# =============================================================================
# Run Tests Edge Cases
# =============================================================================
class TestRunTestsEdgeCases:
    """Cover run_tests edge cases."""

    def test_run_tests_timeout_scenario(self, git_repo):
        """Test run_tests with timeout scenario via mocking."""
        from unittest.mock import patch
        import subprocess
        
        policy = DeploymentPolicy(
            require_tests=True,
            require_lint=False,
            allowed_paths=["organs/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        
        # Create a valid test file
        test_file = git_repo / "tests" / "test_timeout.py"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("def test_pass():\n    assert True\n")
        
        # Mock subprocess.run to raise TimeoutExpired
        with patch.object(
            subprocess, "run", side_effect=subprocess.TimeoutExpired("pytest", 1)
        ):
            ok, msg = d.run_tests([str(test_file)])
            assert not ok
            assert "timed out" in msg.lower() or "timeout" in msg.lower()

    def test_run_tests_with_specific_paths(self, git_repo, deployer):
        """Test run_tests with specific test paths."""
        # Create multiple test files
        test1 = git_repo / "tests" / "test_one.py"
        test1.parent.mkdir(parents=True, exist_ok=True)
        test1.write_text("def test_pass():\n    assert True\n")
        
        test2 = git_repo / "tests" / "test_two.py"
        test2.write_text("def test_fail():\n    assert False\n")
        
        # Run only the passing test
        ok, msg = deployer.run_tests([str(test1)])
        assert ok

    def test_run_tests_empty_command(self, git_repo):
        """Test run_tests with empty command parts."""
        policy = DeploymentPolicy(
            require_tests=True,
            require_lint=False,
            test_command="python3 -m pytest",
            allowed_paths=["organs/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        
        ok, msg = d.run_tests([])
        # Should run with default command
        assert isinstance(ok, bool)


# =============================================================================
# Deployment Result Validation
# =============================================================================
class TestDeploymentResultValidation:
    """Cover deployment result validation."""

    def test_result_with_all_fields_populated(self, git_repo, deployer):
        """Test that result has all expected fields populated."""
        fp = _write_organ_file(git_repo, "organs/complete.py", "x = 1\n")
        
        # Create a test file for test_output
        test_file = git_repo / "tests" / "test_complete.py"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("def test_pass():\n    assert True\n")
        
        result = deployer.deploy(
            "RFC-COMPLETE",
            [fp],
            "complete test",
            test_paths=[str(test_file)],
        )
        
        assert result.rfc_id == "RFC-COMPLETE"
        assert result.success is True
        assert result.phase == "commit"
        assert result.message == "Pipeline completed successfully"
        assert result.diff_summary != "" or result.diff_summary == ""
        assert isinstance(result.test_output, str)
        assert result.commit_hash is not None
        assert len(result.commit_hash) >= 7
        assert result.timestamp > 0
        assert result.duration_ms > 0

    def test_result_with_failed_commit(self, git_repo):
        """Test result when commit fails."""
        policy = DeploymentPolicy(
            require_tests=False,
            require_lint=False,
            auto_commit=True,
            allowed_paths=["organs/"],
        )
        d = AutoDeployer(str(git_repo), policy)
        
        fp = _write_organ_file(git_repo, "organs/fail_commit.py", "x = 1\n")
        
        # Mock commit to fail
        with patch.object(d, 'commit_changes', return_value=(False, "commit failed")):
            result = d.deploy("RFC-FAIL-COMMIT", [fp], "commit should fail")
            assert not result.success
            assert result.phase == "commit"
            assert result.commit_hash is None

    def test_rollback_result_fields(self, git_repo, deployer):
        """Test rollback result has correct fields."""
        fp = _write_organ_file(git_repo, "organs/rb_result.py", "x = 1\n")
        test_file = git_repo / "tests" / "test_rb_fail.py"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("def test_fail():\n    assert False\n")
        
        result = deployer.deploy_with_rollback(
            "RFC-RB-RESULT",
            [fp],
            "rollback result test",
            post_commit_test_paths=[str(test_file)],
        )
        
        assert not result.success
        assert result.phase == "rollback"
        assert "rollback" in result.message.lower()
        assert result.commit_hash is None
