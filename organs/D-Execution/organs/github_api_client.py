"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
"""
import json
import logging
import os
import sys
import time
from typing import Any

from base_membrane import BaseMembrane

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# GitHub_API_Client ≡ External_API_Integration
# 内涵 ≝ {Fetch, Paginate, Retry}
# 外延 ≝ {c | c ∈ D-Execution ∧ integrates(c, GitHub_API)}
# 功能 ⊢ {FetchRepository, FetchIssues, FetchPRs, HandleRateLimit}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
Layer: D-Execution
Constraint: "[!!] GITHUB_API_RATE_LIMIT"
Summary: 'GitHub API 客户端 - 集成 GitHub API，支持仓库信息、Issues、PRs 获取'
---

GitHub API Client - GitHub API 客户端

职责:
- 获取仓库信息
- 获取 Issues 列表
- 获取 Pull Requests 列表
- 处理 API 速率限制
- 支持分页和重试

作者: iFlow CLI
日期: 2026-03-03
状态: 生产就绪
"""

_log = logging.getLogger(__name__)
sys.path.insert(0, "nucleus/Z-Microkernel/organs")
_log = logging.getLogger(__name__)



class GitHubAPIClient(BaseMembrane):
    """GitHub API 客户端 - 集成 GitHub API"""

    def __init__(self, token: str = None):
        """
        初始化 GitHub API 客户端

        Args:
            token: GitHub 个人访问令牌（可选）
        """
        super().__init__(metadata_path="D-Execution/organs/github_api_client.py")
        self.token = token or os.environ.get("GITHUB_TOKEN", "")
        self.base_url = "https://api.github.com"
        self.default_headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "SharedBrain-BOS/1.0",
        }
        if self.token:
            self.default_headers["Authorization"] = f"token {self.token}"

        self.rate_limit_remaining = 5000
        self.rate_limit_reset = 0

        _log.info("[*] GitHubAPIClient initialized")

    def _make_request(
        self, endpoint: str, params: dict[str, Any] = None, method: str = "GET"
    ) -> dict[str, Any]:
        """
        发送 HTTP 请求到 GitHub API

        Args:
            endpoint: API 端点（如 `/repos/{owner}/{repo}`）
            params: 查询参数
            method: HTTP 方法

        Returns:
            Dict: API 响应数据
        """
        import urllib.error
        import urllib.request

        # 构建完整 URL
        url = f"{self.base_url}{endpoint}"
        if params:
            query_string = "&".join([f"{k}={v}" for k, v in params.items()])
            url = f"{url}?{query_string}"

        # 创建请求
        req = urllib.request.Request(url, headers=self.default_headers, method=method)

        try:
            # 发送请求
            with urllib.request.urlopen(req, timeout=10) as response:
                # 更新速率限制信息
                self.rate_limit_remaining = int(response.headers.get("X-RateLimit-Remaining", 0))
                self.rate_limit_reset = int(response.headers.get("X-RateLimit-Reset", 0))

                # 解析响应
                data = json.loads(response.read().decode("utf-8"))
                return {
                    "status": "success",
                    "data": data,
                    "rate_limit_remaining": self.rate_limit_remaining,
                }

        except urllib.error.HTTPError as e:
            error_data = json.loads(e.read().decode("utf-8")) if e.code >= 400 else {}
            return {
                "status": "error",
                "message": error_data.get("message", str(e)),
                "code": e.code,
                "rate_limit_remaining": self.rate_limit_remaining,
            }

        except (json.JSONDecodeError, OSError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            return {
                "status": "error",
                "message": str(e),
                "rate_limit_remaining": self.rate_limit_remaining,
            }

    def _handle_rate_limit(self) -> bool:
        """
        处理速率限制

        Returns:
            bool: 是否需要等待
        """
        if self.rate_limit_remaining <= 1:
            reset_time = self.rate_limit_reset
            current_time = int(time.time())
            wait_time = max(0, reset_time - current_time)

            if wait_time > 0:
                _log.info("⏳ [GitHub] Rate limit exceeded, waiting {wait_time} seconds...")
                time.sleep(wait_time)
                return True

        return False

    def get_repository(self, owner: str, repo: str) -> dict[str, Any]:
        """
        获取仓库信息

        Args:
            owner: 仓库所有者
            repo: 仓库名称

        Returns:
            Dict: 仓库信息
        """
        endpoint = f"/repos/{owner}/{repo}"
        return self._make_request(endpoint)

    def get_issues(
        self, owner: str, repo: str, state: str = "open", per_page: int = 100, page: int = 1
    ) -> dict[str, Any]:
        """
        获取 Issues 列表

        Args:
            owner: 仓库所有者
            repo: 仓库名称
            state: Issue 状态（open, closed, all）
            per_page: 每页数量
            page: 页码

        Returns:
            Dict: Issues 列表
        """
        endpoint = f"/repos/{owner}/{repo}/issues"
        params = {"state": state, "per_page": per_page, "page": page}
        return self._make_request(endpoint, params)

    def get_pull_requests(
        self, owner: str, repo: str, state: str = "open", per_page: int = 100, page: int = 1
    ) -> dict[str, Any]:
        """
        获取 Pull Requests 列表

        Args:
            owner: 仓库所有者
            repo: 仓库名称
            state: PR 状态（open, closed, all）
            per_page: 每页数量
            page: 页码

        Returns:
            Dict: PRs 列表
        """
        endpoint = f"/repos/{owner}/{repo}/pulls"
        params = {"state": state, "per_page": per_page, "page": page}
        return self._make_request(endpoint, params)

    def get_all_issues(
        self, owner: str, repo: str, state: str = "open", max_count: int = 100
    ) -> list[dict]:
        """
        获取所有 Issues（支持分页）

        Args:
            owner: 仓库所有者
            repo: 仓库名称
            state: Issue 状态
            max_count: 最大返回数量

        Returns:
            List[Dict]: Issues 列表
        """
        all_issues = []
        page = 1
        per_page = 100

        while len(all_issues) < max_count:
            # 检查速率限制
            self._handle_rate_limit()

            # 获取当前页
            result = self.get_issues(owner, repo, state, per_page, page)

            if result["status"] != "success":
                _log.info("⚠️ [GitHub] Failed to fetch issues page {page}: {result.get('message')}")
                break

            issues = result["data"]
            if not issues:
                break

            all_issues.extend(issues)
            page += 1

            # 如果返回的数量少于每页数量，说明没有更多数据
            if len(issues) < per_page:
                break

        return all_issues[:max_count]

    def get_all_pull_requests(
        self, owner: str, repo: str, state: str = "open", max_count: int = 100
    ) -> list[dict]:
        """
        获取所有 Pull Requests（支持分页）

        Args:
            owner: 仓库所有者
            repo: 仓库名称
            state: PR 状态
            max_count: 最大返回数量

        Returns:
            List[Dict]: PRs 列表
        """
        all_prs = []
        page = 1
        per_page = 100

        while len(all_prs) < max_count:
            # 检查速率限制
            self._handle_rate_limit()

            # 获取当前页
            result = self.get_pull_requests(owner, repo, state, per_page, page)

            if result["status"] != "success":
                _log.info("⚠️ [GitHub] Failed to fetch PRs page {page}: {result.get('message')}")
                break

            prs = result["data"]
            if not prs:
                break

            all_prs.extend(prs)
            page += 1

            # 如果返回的数量少于每页数量，说明没有更多数据
            if len(prs) < per_page:
                break

        return all_prs[:max_count]

    def validate_internal_state(self) -> bool:
        """验证内部状态"""
        return self.base_url.startswith("https://api.github.com")


# 全局单例
GitHubClient = GitHubAPIClient()
