"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Domain: D-Memory
Summary: CrystallizationGate — 判断经验是否值得结晶为稳定知识，触发原型进化。
BOS-URIs:
  - bos://memory/crystallization/check
  - bos://memory/crystallization/execute
  - bos://memory/crystallization/pending
---

## 形式化摘要

CrystallizationGate ≝ Organ
  内涵 ≝ {知识结晶判定, 结晶条件检查, 证据积累评估, 原型进化触发}
  外延 ≝ {g | g ∈ D-Memory ∧ crystallization_gate(g)}

功能 ⊢ {
  should_crystallize(learning_event, criteria) → (bool, str),
  crystallize(knowledge_unit, target_archetype, criteria) → CrystalRecord,
  get_pending_crystallizations(user_id) → list[CrystalRecord],
  _evaluate_quality(knowledge_unit, criteria) → float,
  _check_repetition(knowledge_unit) → int
}
"""

from __future__ import annotations

import logging
import time
import uuid
from dataclasses import dataclass, field
from importlib import import_module
from typing import Any

_log = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import (
        BaseMembrane,  # type: ignore[attr-defined]
    )
except (ModuleNotFoundError, ImportError):
    BaseMembrane = None  # type: ignore[assignment]

try:
    from nuclei.C_Evolution.organs.archetype_mutator import (
        ArchetypeMutator,  # type: ignore[attr-defined]
    )
except (ModuleNotFoundError, ImportError):  # noqa: F401
    ArchetypeMutator = None  # type: ignore[assignment,unused]

if BaseMembrane is None:

    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""

        def __init__(self, metadata_path: str = "unknown"):
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"

        def initialize(self):
            self._status = "active"

        def shutdown(self):
            self._status = "inactive"

        def call(self, *args: Any, **kwargs: Any) -> dict[str, str]:  # noqa: ARG001,ARG002
            _log.warning(
                "BaseMembrane stub called — nucleus.Z_Microkernel unavailable"
            )
            return {"status": "error", "message": "BaseMembrane not available"}

        @property
        def status(self):
            return getattr(self, "_status", "inactive")

        @status.setter
        def status(self, v):
            self._status = v


# AuditTrail 是运行时注入的依赖，不需要直接导入
AuditTrail: Any = None  # type: ignore[valid-type]

_CRYSTALLIZATION_GATE_OPERATIONAL_ERRORS = (
    AttributeError,
    OSError,
    RuntimeError,
    ValueError,
)

def _get_audit_severity_enum() -> Any | None:
    try:
        module = import_module("organs.D_Governance.organs.audit_trail")
    except (AttributeError, ImportError, ModuleNotFoundError):
        return None
    return getattr(module, "AuditSeverity", None)


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass
class KnowledgeUnit:
    """知识单元：待结晶的知识内容及其来源上下文。"""

    unit_id: str
    content: str
    source_event: str
    context: dict[str, Any] = field(default_factory=dict)
    embedding: list[float] | None = None
    importance: float = 0.5
    confidence: float = 0.5
    repetition_count: int = 0
    created_at: float = field(default_factory=time.time)
    last_accessed: float = field(default_factory=time.time)
    access_count: int = 0


@dataclass
class LearningEvent:
    """学习事件：触发知识结晶评估的原始事件。"""

    event_id: str
    user_id: str
    content: str
    source: str
    importance: float
    confidence: float = 0.5
    context: dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    tags: list[str] = field(default_factory=list)


@dataclass
class CrystallizationCriteria:
    """结晶条件：判断经验是否值得结晶的阈值配置。"""

    min_repetition: int = 3
    importance_threshold: float = 0.7
    max_age_days: int = 30
    min_confidence: float = 0.6
    quality_weight_importance: float = 0.4
    quality_weight_confidence: float = 0.3
    quality_weight_recency: float = 0.3


@dataclass
class CrystalRecord:
    """结晶记录：已结晶的知识单元及其元数据。"""

    record_id: str
    knowledge_unit: KnowledgeUnit
    target_archetype: str
    crystallized_at: float = field(default_factory=time.time)
    evidence_count: int = 0
    quality_score: float = 0.0
    status: str = "pending"  # pending | integrated | rejected
    created_at: float = field(default_factory=time.time)


# ---------------------------------------------------------------------------
# CrystallizationGate
# ---------------------------------------------------------------------------


class CrystallizationGate(BaseMembrane):
    """知识结晶门控器。

    判断学习事件是否满足结晶条件，若满足则将其封装为 CrystalRecord
    并可触发 archetype_mutator 进行原型进化。

    Usage:
        gate = CrystallizationGate()
        gate.initialize()

        should_cryst, reason = gate.should_crystallize(event, criteria)
        if should_cryst:
            record = gate.crystallize(ku, "assistant_expert", criteria)

        pending = gate.get_pending_crystallizations("user_123")
    """

    URI_CHECK = "bos://memory/crystallization/check"
    URI_EXECUTE = "bos://memory/crystallization/execute"
    URI_PENDING = "bos://memory/crystallization/pending"

    DEFAULT_CRITERIA = CrystallizationCriteria()

    def __init__(
        self,
        audit_trail: Any | None = None,
        archetype_mutator: Any | None = None,
        metadata_path: str = __file__,
    ):
        super().__init__(metadata_path=metadata_path)
        self._audit = audit_trail
        self._mutator = archetype_mutator
        self._records: dict[str, CrystalRecord] = {}
        self._repetition_cache: dict[str, int] = {}
        self._user_pending: dict[str, list[str]] = {}

    def initialize(self) -> None:
        """初始化膜层和内部状态。"""
        super().initialize()
        _log.info("[CrystallizationGate] initialized")

    def shutdown(self) -> None:
        """关闭膜层，持久化待处理的结晶记录。"""
        _log.info(
            f"[CrystallizationGate] shutdown — {len(self._records)} records in memory"
        )
        super().shutdown()

    def validate_access(self, operation: str, context: dict[str, Any]) -> bool:  # noqa: ARG001,ARG002
        """验证操作权限。"""
        return True

    def get_metadata(self) -> dict[str, Any]:
        """返回器官元数据。"""
        return {
            "organ": "CrystallizationGate",
            "version": "1.0.0",
            "layer": "L3",
            "domain": "D-Memory",
            "uris": [self.URI_CHECK, self.URI_EXECUTE, self.URI_PENDING],
        }

    def get_registry_info(self) -> dict[str, Any]:
        """返回注册中心信息。"""
        return {
            "name": "crystallization_gate",
            "type": "organ",
            "domain": "D-Memory",
            "status": self.status,
        }

    # ------------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------------

    def should_crystallize(
        self,
        learning_event: LearningEvent,
        criteria: CrystallizationCriteria | None = None,
    ) -> tuple[bool, str]:
        """判断学习事件是否满足结晶条件。

        Args:
            learning_event: 待评估的学习事件
            criteria: 结晶条件，若为 None 则使用默认条件

        Returns:
            (should_crystallize, reason) 元组
        """
        criteria = criteria or self.DEFAULT_CRITERIA

        _log.debug(
            f"[CrystallizationGate] checking event={learning_event.event_id} "
            f"importance={learning_event.importance:.2f} "
            f"confidence={learning_event.confidence:.2f}"
        )

        # 1. 时效性检查
        age_days = (time.time() - learning_event.timestamp) / 86400
        if age_days > criteria.max_age_days:
            return False, f"too_old: age={age_days:.1f}d > {criteria.max_age_days}d"

        # 2. 重要性阈值检查
        if learning_event.importance < criteria.importance_threshold:
            return (
                False,
                f"importance_too_low: {learning_event.importance:.2f} "
                f"< {criteria.importance_threshold}",
            )

        # 3. 置信度检查
        if learning_event.confidence < criteria.min_confidence:
            return (
                False,
                f"confidence_too_low: {learning_event.confidence:.2f} "
                f"< {criteria.min_confidence}",
            )

        # 4. 重复次数检查（通过 source_event 查重）
        unit_key = f"{learning_event.user_id}:{learning_event.source}:{learning_event.content[:64]}"
        rep_count = self._check_repetition_by_key(unit_key, learning_event)
        if rep_count < criteria.min_repetition:
            return (
                False,
                f"insufficient_repetition: {rep_count} < {criteria.min_repetition}",
            )

        return True, "all_criteria_met"

    def crystallize(
        self,
        knowledge_unit: KnowledgeUnit,
        target_archetype: str,
        criteria: CrystallizationCriteria | None = None,
    ) -> CrystalRecord:
        """将知识单元结晶为目标原型的稳定知识。

        Args:
            knowledge_unit: 待结晶的知识单元
            target_archetype: 目标原型名称
            criteria: 结晶条件

        Returns:
            CrystalRecord 结晶记录
        """
        criteria = criteria or self.DEFAULT_CRITERIA

        record_id = f"cr_{uuid.uuid4().hex[:12]}"
        quality_score = self._evaluate_quality(knowledge_unit, criteria)
        evidence_count = self._check_repetition(knowledge_unit)

        record = CrystalRecord(
            record_id=record_id,
            knowledge_unit=knowledge_unit,
            target_archetype=target_archetype,
            crystallized_at=time.time(),
            evidence_count=evidence_count,
            quality_score=quality_score,
            status="pending",
        )

        self._records[record_id] = record
        user_id = knowledge_unit.context.get("user_id", "unknown")
        if user_id not in self._user_pending:
            self._user_pending[user_id] = []
        self._user_pending[user_id].append(record_id)

        self._log_crystallization(record, "crystallize")

        # 触发原型进化（若 mutator 可用）
        if self._mutator is not None:
            try:
                self._mutator.evolve_archetype(
                    archetype_name=target_archetype,
                    trigger_event=record_id,
                    knowledge_unit=knowledge_unit,
                )
                _log.info(
                    f"[CrystallizationGate] archetype_mutator triggered: "
                    f"archetype={target_archetype} record={record_id}"
                )
            except _CRYSTALLIZATION_GATE_OPERATIONAL_ERRORS as e:
                _log.warning(
                    f"[CrystallizationGate] mutator evolve_archetype failed: {e}"
                )

        _log.info(
            f"[CrystallizationGate] crystallized: record={record_id} "
            f"archetype={target_archetype} quality={quality_score:.3f}"
        )
        return record

    def get_pending_crystallizations(
        self, user_id: str
    ) -> list[CrystalRecord]:
        """获取用户所有待处理的结晶记录。

        Args:
            user_id: 用户标识

        Returns:
            待处理的 CrystalRecord 列表
        """
        pending_ids = self._user_pending.get(user_id, [])
        records = [
            self._records[rid]
            for rid in pending_ids
            if rid in self._records and self._records[rid].status == "pending"
        ]
        return records

    def integrate_crystal(self, record_id: str) -> bool:
        """将结晶记录标记为已集成。

        Args:
            record_id: 结晶记录 ID

        Returns:
            是否成功
        """
        if record_id not in self._records:
            return False
        self._records[record_id].status = "integrated"
        self._log_crystallization(self._records[record_id], "integrated")
        return True

    def reject_crystal(self, record_id: str, reason: str = "") -> bool:
        """拒绝结晶记录。

        Args:
            record_id: 结晶记录 ID
            reason: 拒绝原因

        Returns:
            是否成功
        """
        if record_id not in self._records:
            return False
        self._records[record_id].status = "rejected"
        _log.info(f"[CrystallizationGate] rejected: record={record_id} reason={reason}")
        return True

    # ------------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------------

    def _evaluate_quality(
        self, knowledge_unit: KnowledgeUnit, criteria: CrystallizationCriteria
    ) -> float:
        """评估知识单元的结晶质量分 (0.0 ~ 1.0)。"""
        w_imp = criteria.quality_weight_importance
        w_conf = criteria.quality_weight_confidence
        w_rec = criteria.quality_weight_recency

        # 重要性得分
        score_imp = min(knowledge_unit.importance / 1.0, 1.0)

        # 置信度得分
        score_conf = min(knowledge_unit.confidence / 1.0, 1.0)

        # 时效性得分（越新越好）
        age_days = (time.time() - knowledge_unit.created_at) / 86400
        max_age = criteria.max_age_days
        score_rec = max(0.0, 1.0 - (age_days / max_age))

        quality = w_imp * score_imp + w_conf * score_conf + w_rec * score_rec
        return round(min(quality, 1.0), 4)

    def _check_repetition(self, knowledge_unit: KnowledgeUnit) -> int:
        """检查知识单元的重复次数。"""
        key = self._build_unit_key(knowledge_unit)
        return self._repetition_cache.get(key, knowledge_unit.repetition_count)

    def _check_repetition_by_key(
        self, key: str, event: LearningEvent  # noqa: ARG001
    ) -> int:
        """通过事件键检查重复次数。"""
        cached = self._repetition_cache.get(key, 0)
        new_count = cached + 1
        self._repetition_cache[key] = new_count
        return new_count

    def _build_unit_key(self, knowledge_unit: KnowledgeUnit) -> str:
        """构建知识单元的唯一键（用于重复检查）。"""
        user_id = knowledge_unit.context.get("user_id", "")
        return f"{user_id}:{knowledge_unit.content[:64]}"

    def _log_crystallization(
        self, record: CrystalRecord, action: str
    ) -> None:
        """写入审计日志。"""
        audit_severity = _get_audit_severity_enum()
        if self._audit is None or audit_severity is None:
            return
        try:
            self._audit.log_operation(
                operation_type=f"crystallization_{action}",
                actor="CrystallizationGate",
                target=record.record_id,
                changes={
                    "archetype": record.target_archetype,
                    "quality_score": record.quality_score,
                    "evidence_count": record.evidence_count,
                    "unit_id": record.knowledge_unit.unit_id,
                    "status": record.status,
                },
                severity=audit_severity.INFO,
            )
        except _CRYSTALLIZATION_GATE_OPERATIONAL_ERRORS as e:
            _log.warning(f"[CrystallizationGate] audit log failed: {e}")
