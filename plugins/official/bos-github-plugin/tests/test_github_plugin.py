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
# Test Github Plugin ≡ Test
# 内涵 ≝ {Test, Github, Plugin}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGithubPlugin)}
# 功能 ⊢ {Test_Github, Github_Plugin, Plugin_Init}
# =============================================================================

"""Tests for GitHub plugin."""

from unittest.mock import Mock, patch

from bos_github_plugin import GitHubPlugin


class TestGitHubPlugin:
    """Test GitHub plugin functionality."""

    def test_plugin_metadata(self):
        plugin = GitHubPlugin()
        meta = plugin.get_metadata()

        assert meta["id"] == "bos-github-plugin"
        assert meta["version"] == "1.0.0"
        assert "github" in meta["tags"]
        assert "issue-management" in meta["capabilities"]

    def test_configure_with_token(self):
        plugin = GitHubPlugin()
        plugin.configure({"token": "ghp_test_token"})
        assert plugin._client is not None

    def test_execute_without_config(self):
        plugin = GitHubPlugin()
        result = plugin.execute("get_repo", owner="test", repo="repo")
        assert result["status"] == "error"
        assert "Not configured" in result["error"]

    @patch("bos_github_plugin.plugin.Github")
    def test_get_repo_success(self, mock_github):
        mock_repo = Mock()
        mock_repo.name = "test-repo"
        mock_repo.full_name = "owner/test-repo"
        mock_repo.description = "Test description"
        mock_repo.stargazers_count = 100
        mock_repo.forks_count = 50
        mock_repo.open_issues_count = 10
        mock_repo.language = "Python"
        mock_repo.html_url = "https://github.com/owner/test-repo"

        mock_client = Mock()
        mock_client.get_repo.return_value = mock_repo
        mock_github.return_value = mock_client

        plugin = GitHubPlugin()
        plugin.configure({"token": "test"})
        result = plugin.execute("get_repo", owner="owner", repo="test-repo")

        assert result["status"] == "success"
        assert result["repo"]["name"] == "test-repo"
        assert result["repo"]["stars"] == 100

    @patch("bos_github_plugin.plugin.Github")
    def test_list_issues(self, mock_github):
        mock_issue = Mock()
        mock_issue.number = 42
        mock_issue.title = "Test Issue"
        mock_issue.state = "open"
        mock_issue.html_url = "https://github.com/owner/repo/issues/42"

        mock_repo = Mock()
        mock_repo.get_issues.return_value = [mock_issue]

        mock_client = Mock()
        mock_client.get_repo.return_value = mock_repo
        mock_github.return_value = mock_client

        plugin = GitHubPlugin()
        plugin.configure({"token": "test"})
        result = plugin.execute("list_issues", owner="owner", repo="repo")

        assert result["status"] == "success"
        assert len(result["issues"]) == 1
        assert result["issues"][0]["number"] == 42

    @patch("bos_github_plugin.plugin.Github")
    def test_health_check(self, mock_github):
        mock_rate = Mock()
        mock_rate.core.remaining = 4999

        mock_client = Mock()
        mock_client.get_rate_limit.return_value = mock_rate
        mock_github.return_value = mock_client

        plugin = GitHubPlugin()
        plugin.configure({"token": "test"})
        health = plugin.health_check()

        assert health["status"] == "healthy"
        assert health["github_api"] == "healthy"
        assert health["rate_limit_remaining"] == 4999
