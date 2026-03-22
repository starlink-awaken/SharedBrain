from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class GitHubAPIClient(BaseMembrane):
    token: Incomplete
    base_url: str
    default_headers: Incomplete
    rate_limit_remaining: int
    rate_limit_reset: int
    def __init__(self, token: str = None) -> None: ...
    def get_repository(self, owner: str, repo: str) -> dict[str, Any]: ...
    def get_issues(
        self, owner: str, repo: str, state: str = "open", per_page: int = 100, page: int = 1
    ) -> dict[str, Any]: ...
    def get_pull_requests(
        self, owner: str, repo: str, state: str = "open", per_page: int = 100, page: int = 1
    ) -> dict[str, Any]: ...
    def get_all_issues(
        self, owner: str, repo: str, state: str = "open", max_count: int = 100
    ) -> list[dict]: ...
    def get_all_pull_requests(
        self, owner: str, repo: str, state: str = "open", max_count: int = 100
    ) -> list[dict]: ...
    def validate_internal_state(self) -> bool: ...

GitHubClient: Incomplete
