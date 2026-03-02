"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.3.0
Owner: '@Sage'
Authority:
  Primary: Z-Spore/dna/R0-ACT-SYS-AX01-09_cognitive_cpu_axiom.md
  Secondary: [Z-Spore/dna/R0-ACT-SYS-ST01-05_llm_interface_standard.md]
Layer: L3
Constraint: "[!!] COGNITIVE_CENTER"
---
"""
# 🧠 语义总线 (Cognitive Bus - CB-01) v1.3.0
# 职责: 物理实现"语义 CPU"的跨模式调度。
# 合并历史: v1.1.2 (set_persona) + v1.0.1 (scribe/distill) → v1.2.0 → v1.3.0 (LLM 集成)

import os
import sys
import json
from pathlib import Path

from base_membrane import BaseMembrane
from env_resolver import Config


VALID_PERSONAS = frozenset(["@Builder", "@Devil", "@Sage", "@Keeper", "@Board"])


class CognitiveBus(BaseMembrane):
    """[!!] 系统的语义中枢：统一分发推理请求"""

    def __init__(self, mode="Possession"):
        super().__init__(metadata_path="Z-Microkernel/organs/cognitive_bus.py")
        self.mode = mode  # "Possession" or "Self"
        self.config = Config
        self.active_persona = "@Sage"

    def validate_internal_state(self):
        """校验总线连通性"""
        return True

    # --- 🎭 人格切换 ---

    def set_persona(self, persona_name: str) -> None:
        """切换推理人格。有效值: @Builder / @Devil / @Sage / @Keeper / @Board"""
        if persona_name not in VALID_PERSONAS:
            raise ValueError(f"Unknown persona '{persona_name}'. Valid: {sorted(VALID_PERSONAS)}")
        self.active_persona = persona_name
        print(f"🎭 [CognitiveBus] 意识流已切换至: {persona_name}")

    # --- 🛠️ 语义接口 (S-CPU Interfaces) ---

    def think(self, prompt: str, context=None, schema=None):
        """核心推理接口 — 产生认知输出（Possession 模式打印信号，Self 模式调用 LLM）"""
        self._constraint_check(f"THINK: {prompt[:30]}...")
        persona_prompt = f"[System Persona: {self.active_persona}]\n{prompt}"

        if self.mode == "Possession":
            print(f"\n📡 [CognitiveBus] >>> MODE: POSSESSION <<<")
            print(f"   [Persona]: {self.active_persona}")
            print(f"   [Request]: {prompt}")
            if schema:
                print(f"   [Schema]: {schema}")
            return None
        else:
            return self._call_internal_adapter(persona_prompt, context, schema)

    def scribe(self, intent: str, constraints=None) -> dict:
        """逻辑转录接口 — 将意图结构化并写入认知拓扑记录。
        返回 {"intent": ..., "constraints": ..., "persona": ...} 供上游写入拓扑节点。
        """
        self._constraint_check(f"SCRIBE: {intent[:30]}...")
        record = {
            "intent": intent,
            "constraints": constraints or [],
            "persona": self.active_persona,
            "mode": self.mode,
        }
        if self.mode == "Possession":
            print(f"📝 [CognitiveBus] SCRIBE → {intent[:60]}")
        return record

    def distill(self, raw_data, focus: str = "Logic") -> dict:
        """语义压缩接口 — 从原始数据提炼核心洞察。
        Self 模式调用 LLM；Possession 模式打印信号并返回 pass-through 结构。
        """
        self._constraint_check(f"DISTILL: {focus}")
        if self.mode == "Possession":
            print(f"🔬 [CognitiveBus] DISTILL [focus={focus}] — awaiting host agent cognition")
            return {"focus": focus, "raw": raw_data, "distilled": None, "mode": "Possession"}

        # Self 模式：调用 LLM 进行语义压缩
        prompt = (
            f"Distill the following data with focus on '{focus}'. "
            f"Return a concise insight in JSON with keys: summary, key_points (list), confidence.\n\n"
            f"Data: {json.dumps(raw_data) if not isinstance(raw_data, str) else raw_data}"
        )
        result = self._call_internal_adapter(prompt, context=None, schema={"type": "json_object"})
        return {"focus": focus, "distilled": result.get("response"), "mode": "Self"}

    def _call_internal_adapter(self, prompt: str, context, schema) -> dict:
        """Self 模式的内部 LLM 调用 — 通过 llm_adapter.StandardAdapter 执行。"""
        print(f"⚙️ [S-CPU] 发起 LLM 调用 [persona={self.active_persona}]...")
        try:
            from llm_adapter import get_default_adapter
            adapter = get_default_adapter()
            return adapter.chat(prompt, context=context, schema=schema)
        except ImportError:
            print("⚠️ [S-CPU] llm_adapter 不可用，降级至 mock 响应。")
            return {"status": "degraded", "response": f"[DEGRADED] {prompt[:60]}"}


# 模块级全局单例
Bus = CognitiveBus()

