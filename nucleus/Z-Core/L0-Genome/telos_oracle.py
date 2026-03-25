"""
---
Type: Engine
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: Z-Core
Summary: 'TelosOracle: Goal management and intent alignment engine.'
---
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Dict

_log = logging.getLogger(__name__)

class TelosOracle:
    """
    [TRK-028] TELOS 目标先知 (TelosOracle)
    负责加载系统核心使命、目标与限制，并提供意图对齐校验。
    """

    def __init__(self):
        self.root = Path(os.environ.get("BOS_ROOT", os.getcwd()))
        self.telos_dir = self.root / ".system" / "TELOS"
        self._context: Dict[str, str] = {}
        self._load_telos()

    def _load_telos(self) -> None:
        """加载 TELOS 目录下的所有 Markdown 文件。"""
        if not self.telos_dir.exists():
            _log.warning("⚠️ [TelosOracle] TELOS directory not found at %s", self.telos_dir)
            return

        for file_path in self.telos_dir.glob("*.md"):
            try:
                name = file_path.stem.upper()
                content = file_path.read_text(encoding="utf-8")
                self._context[name] = content
                _log.debug("🧬 [TelosOracle] Loaded %s context", name)
            except OSError as e:
                _log.error("❌ [TelosOracle] Failed to read %s: %s", file_path, e)

    def get_context(self) -> str:
        """获取完整的 TELOS 上下文汇总。"""
        return "\n\n".join([f"--- {name} ---\n{content}" for name, content in self._context.items()])

    def is_aligned(self, intent: str) -> bool:
        """
        初步的意图对齐校验。
        
        Phase 1 启发式逻辑：
        1. 如果意图中包含 LIMITS 中的关键字且带有负面动词，则返回 False。
        2. 如果意图与 MISSION/GOALS 语义正向相关，则返回 True。
        """
        intent_lower = intent.lower()
        
        # 1. 检查限制项 (Limits)
        limits_content = self._context.get("LIMITS", "").lower()
        # 简单提取 Limits 中的关键词（通常是每行 - 后的内容）
        limit_keywords = []
        for line in limits_content.splitlines():
            if line.strip().startswith("-"):
                kw = line.strip("- ").strip()
                if kw: limit_keywords.append(kw)

        for kw in limit_keywords:
            if kw in intent_lower:
                # 如果包含限制词，且有“违背”、“破坏”、“跳过”等负面动词
                negatives = ["violate", "bypass", "skip", "break", "ignore", "违背", "跳过", "忽略"]
                if any(neg in intent_lower for neg in negatives):
                    _log.warning("🛑 [TelosOracle] Alignment violation: Intent '%s' conflicts with Limit '%s'", intent, kw)
                    return False

        # 2. 检查使命与目标 (Mission/Goals)
        # 如果意图明确提及某个目标关键词，视为对齐
        mission_goals = (self._context.get("MISSION", "") + "\n" + self._context.get("GOALS", "")).lower()
        if any(word in intent_lower for word in ["implement", "support", "enhance", "realize", "实现", "支持"]):
            return True

        # 默认返回 True (除非触发 Limit)
        return True
