from dataclasses import dataclass

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Execution.organs.semantic_index import SemanticIndex as SemanticIndex

@dataclass
class RoleMatchResult:
    role_id: str
    match_mode: str
    total_score: float
    confidence: float
    matched_materials: list
    is_fallback: bool = ...

class SemanticMatcher(BaseMembrane):
    semantic_needs: Incomplete
    semantic_index: Incomplete
    fallback_map: Incomplete
    def __init__(self) -> None: ...
    def match_role_for_need(self, need_id: str, threshold: float = 0.85) -> RoleMatchResult: ...
