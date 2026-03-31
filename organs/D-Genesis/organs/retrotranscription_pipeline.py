# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---
from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    class BaseMembrane:
        metadata_path = ""
        def __init__(self): pass
        def get_status(self): return {"status": "active"}
        def health_check(self): return True


class TranscriptionStage(Enum):
    CAPTURE = "capture"
    FILTER = "filter"
    TRANSFORM = "transform"
    INTEGRATE = "integrate"
    VERIFY = "verify"


_STAGE_ORDER = list(TranscriptionStage)


@dataclass
class TranscriptionItem:
    item_id: str
    source: str
    content: dict
    stage: TranscriptionStage = TranscriptionStage.CAPTURE
    processed: bool = False


class RetrotranscriptionPipeline(BaseMembrane):
    """Pipeline for retrotranscribing runtime insights back into the system genome."""

    def __init__(self) -> None:
        super().__init__()
        self._items: dict[str, TranscriptionItem] = {}

    def capture(self, source: str, content: dict) -> TranscriptionItem:
        item_id = uuid.uuid4().hex[:12]
        item = TranscriptionItem(
            item_id=item_id,
            source=source,
            content=content,
            stage=TranscriptionStage.CAPTURE,
        )
        self._items[item_id] = item
        logger.info("Captured item %s from %s", item_id, source)
        return item

    def _advance(self, item_id: str, expected: TranscriptionStage, target: TranscriptionStage) -> TranscriptionItem:
        item = self._items.get(item_id)
        if item is None:
            raise KeyError(f"Item {item_id} not found")
        if item.stage != expected:
            raise ValueError(f"Item is at stage '{item.stage.value}', expected '{expected.value}'")
        item.stage = target
        return item

    def filter_item(self, item_id: str, passed: bool) -> None:
        item = self._advance(item_id, TranscriptionStage.CAPTURE, TranscriptionStage.FILTER)
        if not passed:
            item.processed = True
        logger.info("Filtered item %s (passed=%s)", item_id, passed)

    def transform(self, item_id: str, transformed: dict) -> None:
        item = self._advance(item_id, TranscriptionStage.FILTER, TranscriptionStage.TRANSFORM)
        item.content = transformed
        logger.info("Transformed item %s", item_id)

    def integrate(self, item_id: str) -> None:
        self._advance(item_id, TranscriptionStage.TRANSFORM, TranscriptionStage.INTEGRATE)
        logger.info("Integrated item %s", item_id)

    def verify(self, item_id: str, verified: bool) -> None:
        item = self._advance(item_id, TranscriptionStage.INTEGRATE, TranscriptionStage.VERIFY)
        item.processed = True
        if not verified:
            logger.warning("Item %s failed verification", item_id)
        else:
            logger.info("Verified item %s", item_id)

    def get_item(self, item_id: str) -> TranscriptionItem | None:
        return self._items.get(item_id)

    def get_pipeline_status(self) -> dict:
        counts: dict[str, int] = {s.value: 0 for s in TranscriptionStage}
        for item in self._items.values():
            counts[item.stage.value] += 1
        return counts

    def list_items(self, stage: TranscriptionStage | None = None) -> list[TranscriptionItem]:
        items = list(self._items.values())
        if stage is not None:
            items = [i for i in items if i.stage == stage]
        return items

    def get_throughput(self) -> dict:
        total = len(self._items)
        processed = sum(1 for i in self._items.values() if i.processed)
        per_stage: dict[str, int] = {s.value: 0 for s in TranscriptionStage}
        for item in self._items.values():
            idx = _STAGE_ORDER.index(item.stage)
            for s in _STAGE_ORDER[: idx + 1]:
                per_stage[s.value] += 1
        return {"total": total, "processed": processed, "per_stage": per_stage}
