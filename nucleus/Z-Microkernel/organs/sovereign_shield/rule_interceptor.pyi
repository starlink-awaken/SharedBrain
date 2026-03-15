from typing import Any

from _typeshed import Incomplete

class _GatewayProxy:
    def __getattr__(self, name: str) -> Any: ...

Gateway: Incomplete

class RuleInterceptor:
    root: Incomplete
    matrix_path: Incomplete
    rules: Incomplete
    def __init__(self, root_dir=None) -> None: ...
    def audit_pre_action(self, worker_id: str, action_name: str, context: dict) -> bool: ...
    def audit_post_action(self, worker_id: str, action_name: str, result: dict) -> bool: ...

interceptor_instance: Incomplete

def sovereign_audit(action_name: str) -> Any: ...
