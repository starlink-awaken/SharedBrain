from typing import Any

from _typeshed import Incomplete

class RefactoringEngine:
    LOGIC_SURGERY_AXIOM: str
    L3_ORGAN_TEMPLATE: str
    templates: Incomplete
    def __init__(self) -> None: ...
    def perform_surgery(self, legacy_code: str, gateway: object | None = None) -> str: ...
    def apply_template(
        self, template_name: str, legacy_code: str, metadata: dict[str, Any]
    ) -> str: ...
    def validate_internal_state(self) -> bool: ...
