from typing import Any

from organs.D_Logos.organs.meta_validate_types import ConfidenceScore as ConfidenceScore
from organs.D_Logos.organs.meta_validate_types import FalseNegative as FalseNegative
from organs.D_Logos.organs.meta_validate_types import FalseNegativeType as FalseNegativeType
from organs.D_Logos.organs.meta_validate_types import FalsePositive as FalsePositive
from organs.D_Logos.organs.meta_validate_types import FalsePositiveType as FalsePositiveType
from organs.D_Logos.organs.meta_validate_types import GroundTruth as GroundTruth

class _MetaVerifyMixin:
    def calculate_confidence(self, alignment_report: Any) -> ConfidenceScore: ...
