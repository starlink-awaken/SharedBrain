from __future__ import annotations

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
# Harvest Trigger ≡ Module
# 内涵 ≝ {Harvest, Trigger}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, HarvestTrigger)}
# 功能 ⊢ {Harvest_Trigger, Init_Harvest, Validate_Trigger}
# =============================================================================


"""
---
domain: D-Genesis
layer: organ
status: active
Version: 1.0.0
Owner: '@Copilot'
Summary: HarvestEvolutionTrigger - subscribes to HARVEST_COMPLETED and triggers RetrotranscriptionPipeline.
---

收割进化触发器 - 订阅 HARVEST_COMPLETED 事件，触发进化分析
"""

import logging
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from organs.D_Genesis.organs.retrotranscription_pipeline import ExperienceRecord

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.event_bus import (
    BosEvent,
    EventBus,
    EventType,
)

_log = logging.getLogger(__name__)

__all__ = ["HarvestEvolutionTrigger"]


class HarvestEvolutionTrigger(BaseMembrane):
    """收割进化触发器 - 订阅 HARVEST_COMPLETED 事件"""

    _instance: HarvestEvolutionTrigger | None = None
    EVOLUTION_THRESHOLD: int = 5  # 至少需要多少发现才触发进化
    _MAX_CONCURRENT_TRIGGERS: int = 3  # 最大并发触发数量（backpressure）
    _HARVEST_CONFIDENCE: float = 0.7  # 收割知识的默认置信度

    def __init__(self, evolution_threshold: int | None = None) -> None:
        super().__init__(metadata_path="organs/D-Genesis/organs/harvest_trigger.py")
        if evolution_threshold is not None:
            self.EVOLUTION_THRESHOLD = evolution_threshold
        self._triggered_count: int = 0
        self._skipped_count: int = 0
        self._active_triggers: int = 0
        self._backpressure_count: int = 0
        self._setup_subscriptions()

    @classmethod
    def get_instance(cls) -> HarvestEvolutionTrigger:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _setup_subscriptions(self) -> None:
        """订阅收割完成事件"""
        event_bus = EventBus()
        event_bus.subscribe(
            EventType.HARVEST_COMPLETED,
            self._on_harvest_completed,
        )
        _log.info("[HarvestEvolutionTrigger] Subscribed to HARVEST_COMPLETED events")

    def _on_harvest_completed(self, event: BosEvent) -> None:
        """处理收割完成事件 - 触发进化分析"""
        harvest_id = event.payload.get("harvest_id", "unknown")
        findings_count = event.payload.get("findings_count", 0)

        _log.info(
            "[HarvestEvolutionTrigger] Harvest %s completed, %d findings",
            harvest_id,
            findings_count,
        )

        # 只有发现足够新知识时才触发进化
        if findings_count >= self.EVOLUTION_THRESHOLD:
            # Backpressure: skip if too many triggers are running
            if self._active_triggers >= self._MAX_CONCURRENT_TRIGGERS:
                self._backpressure_count += 1
                _log.warning(
                    "[HarvestEvolutionTrigger] Backpressure: skipping %s (active=%d, max=%d)",
                    harvest_id,
                    self._active_triggers,
                    self._MAX_CONCURRENT_TRIGGERS,
                )
                return
            self._triggered_count += 1
            self._active_triggers += 1
            try:
                self._trigger_evolution_analysis(event.payload, event.trace_id)
            finally:
                self._active_triggers -= 1
        else:
            self._skipped_count += 1
            _log.debug(
                "[HarvestEvolutionTrigger] Skipping evolution for %s (findings=%d < threshold=%d)",
                harvest_id,
                findings_count,
                self.EVOLUTION_THRESHOLD,
            )

    def _trigger_evolution_analysis(self, harvest_data: dict[str, Any], trace_id: str | None) -> None:
        """触发进化分析 - 将收获的知识送入 RetrotranscriptionPipeline"""
        try:
            from organs.D_Genesis.organs.retrotranscription_pipeline import (
                RetrotranscriptionPipeline,
            )

            # 获取 pipeline 实例
            pipeline = RetrotranscriptionPipeline()

            # 将收获转换为 ExperienceRecord
            experiences = self._convert_harvest_to_experiences(harvest_data)

            if not experiences:
                _log.debug(
                    "[HarvestEvolutionTrigger] No experiences extracted from harvest %s",
                    harvest_data.get("harvest_id"),
                )
                return

            # 批量摄入经验
            pipeline.ingest_batch(records=experiences)

            # 运行进化周期
            proposals = pipeline.run_cycle()

            _log.info(
                "[HarvestEvolutionTrigger] Generated %d evolution proposals from harvest %s",
                len(proposals),
                harvest_data.get("harvest_id"),
            )

            # 发布进化提议事件
            self._publish_evolution_proposals(proposals, trace_id)

        except ImportError as e:
            _log.warning(
                "[HarvestEvolutionTrigger] RetrotranscriptionPipeline not available: %s",
                e,
            )
        except (AttributeError, RuntimeError, TypeError, ValueError) as e:
            _log.error(
                "[HarvestEvolutionTrigger] Failed to trigger evolution analysis: %s",
                e,
            )

    def _convert_harvest_to_experiences(self, harvest_data: dict[str, Any]) -> list[ExperienceRecord]:
        """将收获数据转换为 ExperienceRecord 列表"""
        import time
        import uuid

        experiences = []

        findings = harvest_data.get("findings", [])
        harvest_id = harvest_data.get("harvest_id", "unknown")

        for finding in findings:
            exp = ExperienceRecord(
                record_id=str(uuid.uuid4()),
                source="harvest",
                context={
                    "harvest_id": harvest_id,
                    "finding": finding,
                    "category": harvest_data.get("category", "unknown"),
                },
                outcome="positive",  # 收获的都是正向知识
                confidence=self._HARVEST_CONFIDENCE,
                timestamp=time.time(),
            )
            experiences.append(exp)

        return experiences

    def _publish_evolution_proposals(self, proposals: list, trace_id: str | None) -> None:
        """发布进化提议事件"""
        if not proposals:
            return

        try:
            from nucleus.Z_Microkernel.organs.event_bus import BosEvent

            event_bus = EventBus()
            proposal_event = BosEvent(
                event_type=EventType.EVOLUTION_PROPOSED,
                source="harvest_evolution_trigger",
                payload={
                    "proposal_count": len(proposals),
                    "proposals": [
                        {"proposal_id": p.proposal_id, "target": p.target, "action": p.action}
                        for p in proposals
                    ],
                },
                trace_id=trace_id,
            )
            event_bus.publish_sync(proposal_event)
        except (AttributeError, RuntimeError, TypeError, ValueError) as e:
            _log.debug("[HarvestEvolutionTrigger] Could not publish proposal event: %s", e)

    def get_trigger_stats(self) -> dict[str, Any]:
        """获取触发统计"""
        return {
            "triggered_count": self._triggered_count,
            "skipped_count": self._skipped_count,
            "evolution_threshold": self.EVOLUTION_THRESHOLD,
        }
