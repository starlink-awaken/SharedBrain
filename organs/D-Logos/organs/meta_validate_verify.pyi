from organs.D_Logos.organs.meta_validate_types import ConfidenceScore as ConfidenceScore, FalseNegative as FalseNegative, FalseNegativeType as FalseNegativeType, FalsePositive as FalsePositive, FalsePositiveType as FalsePositiveType, GroundTruth as GroundTruth
from typing import Any

class _MetaVerifyMixin:
    def calculate_confidence(self, alignment_report: Any) -> ConfidenceScore: ...
