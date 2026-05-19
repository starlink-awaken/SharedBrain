# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

from typing import Protocol


class ArenaReviewProtocol(Protocol):
    def perform_final_review(self, vision_id: str) -> object: ...
