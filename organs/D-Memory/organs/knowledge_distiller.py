"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: organs/D-Memory/AGENTS.md
Layer: L3
Constraint: "[!!] LLM_DRIVEN_DISTILLATION"
Summary: '知识提纯器 (重构版)：利用大模型将原始任务日志与系统快照提炼为长期记忆与进化报告。'
---
"""

from __future__ import annotations

# 🧠 知识提纯器 (Knowledge Distiller - KD-01)
import logging
import os
import time
from pathlib import Path

_log = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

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

        def call(self, *a, **kw):
            _log.warning("BaseMembrane stub called — nucleus.Z_Microkernel unavailable")
            return {"status": "error", "message": "BaseMembrane not available"}

        @property
        def status(self):
            return getattr(self, "_status", "inactive")

        @status.setter
        def status(self, v):
            self._status = v


try:
    from cognitive_gateway import Gateway
except (ModuleNotFoundError, ImportError):
    Gateway = None  # type: ignore[assignment]


class KnowledgeDistiller(BaseMembrane):
    def __init__(self):
        super().__init__(metadata_path="organs/D-Memory/organs/knowledge_distiller.py")
        self.root = Path(os.environ.get("BOS_ROOT", os.getcwd()))
        self.output_dir = self.root / "data/organs/memory/distilled"
        os.makedirs(self.output_dir, exist_ok=True)

    def distill_intelligence(self, context: str, source_type: str = "general") -> str:
        """Execute semantic distillation."""
        _log.info("🧠 [Distiller] 启动语义提纯 (Source: %s)...", source_type)
        if Gateway is None:
            return ""
        prompt = f"""你是一个 B-OS 知识提纯专家。
请分析以下原始内容，提取出具备"长期价值"的知识点、架构决策或演化模式。

原始内容:
{context}
"""
        res = Gateway.call(prompt, iq_req=8.0, spec="general")
        if res.get("status") == "success":
            distilled_content = res.get("content", "")
            self._save_knowledge(distilled_content, source_type)
            return distilled_content
        _log.error("❌ [Distiller] 提纯失败: %s", res.get("message"))
        return ""

    def _save_knowledge(self, content: str, source_type: str) -> None:
        ts = int(time.time())
        filename = f"knowledge_{source_type}_{ts}.md"
        path = self.output_dir / filename
        if not content.startswith("---"):
            header = f"---\nType: Knowledge\nStatus: ACTIVE\nVersion: 1.0.0\nSource: {source_type}\n---\n"
            content = header + "\n" + content
        path.write_text(content, encoding="utf-8")
        _log.info("✅ [Distiller] 提纯产物已落盘: %s", path)

    def validate_internal_state(self) -> bool:
        return True


Distiller = KnowledgeDistiller()

if __name__ == "__main__":
    test_context = "用户刚才指出我过分乐观，要求我实事求是。我因此重构了整个基因和编译器。"
    Distiller.distill_intelligence(test_context, source_type="self_reflection")
