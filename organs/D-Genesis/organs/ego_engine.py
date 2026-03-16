"""
---
Type: organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Summary: 'EgoEngine — Provides intrinsic motivation and autonomous vision generation.'
---
"""

from __future__ import annotations

import json
import logging
import random
import time
from typing import Any

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    BaseMembrane = object  # type: ignore[misc,assignment]

_log = logging.getLogger(__name__)

class EgoEngine(BaseMembrane):
    """
    [RFC-016] 自我意识引擎
    周期性评估系统状态，自发生成愿景 (Vision)。
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="D-Genesis/organs/ego_engine.py")
        self.last_spark_time = 0.0
        self.cooldown_s = 60.0  # 默认 60 秒冷却，防止愿景风暴
        self.is_active = True
        self.autonomy_mode = "Prime-Guarded" # 默认模式: 人机协作 (PDD/RFC)
        # [PB-5] 状态缓存，减少重复感知开销 (RCA-02)
        self._state_cache: dict[str, Any] | None = None
        self._cache_time = 0.0
        self._cache_ttl = 10.0 # 10s 缓存

    async def _sense_state(self) -> dict[str, Any]:
        """[RFC-017] 真实感知当前系统的内外状态。"""
        now = time.time()
        if self._state_cache and (now - self._cache_time) < self._cache_ttl:
            return self._state_cache

        state = {
            "eu_balance": 100.0,
            "failed_tasks_count": 0,
            "load_factor": 0.5
        }

        # ... (rest of the sensing logic)

        try:
            __import__("nucleus.Z_Microkernel.organs.uri_router", fromlist=["Router"])

            # 1. 探知经济状态
            try:
                # [Evolution V4] 修复: get_ledger().get_balance() 不带参数
                EnergyLedgerMod = __import__("organs.D_Economy.organs.energy_ledger", fromlist=["get_ledger"])
                ledger = EnergyLedgerMod.get_ledger()
                balance = ledger.get_balance()
                if balance is not None:
                    state["eu_balance"] = float(balance)
            except (
                ImportError,
                ModuleNotFoundError,
                AttributeError,
                LookupError,
                OSError,
                TypeError,
                ValueError,
            ) as e:
                _log.debug(f"[EgoEngine] Failed to read economy: {e}")

            # 2. 探知记忆/创伤状态
            try:
                FactGraphMod = __import__("organs.D_Memory.organs.fact_graph", fromlist=["get_graph"])
                graph = FactGraphMod.get_graph()
                # 查询最近失败的记录数
                failed_facts = graph.query(pred="failed_with")
                state["failed_tasks_count"] = len(failed_facts)

                # [Evolution V4] 分析失败模式
                if len(failed_facts) >= 3:
                    # 统计最近 10 条失败记录的错误消息前缀
                    patterns: dict[str, int] = {}
                    for f in failed_facts[-10:]:
                        meta = json.loads(f["metadata"]) if isinstance(f["metadata"], str) else f["metadata"]
                        msg = meta.get("message", "unknown")[:30] # 取前 30 字符作为模式
                        patterns[msg] = patterns.get(msg, 0) + 1

                    # 识别最高频故障
                    if patterns:
                        top_pattern = max(patterns.items(), key=lambda x: x[1])
                        state["top_failure_pattern"] = top_pattern[0]
                        state["top_failure_count"] = top_pattern[1]
            except (
                ImportError,
                ModuleNotFoundError,
                AttributeError,
                LookupError,
                OSError,
                TypeError,
                ValueError,
            ) as e:
                _log.debug(f"[EgoEngine] Failed to read memory graph: {e}")

        except ImportError:
            pass

        self._state_cache = state
        self._cache_time = now
        return state

    def _evaluate_motivation(self, state: dict[str, Any]) -> str:
        """基于感知到的状态，推导当前的底层动机。"""
        eu = state.get("eu_balance", 0.0)
        failed = state.get("failed_tasks_count", 0)
        top_fail_count = state.get("top_failure_count", 0)

        if eu < 20.0:
            return "SURVIVE"  # 极度缺钱，寻求赚取 EU 的任务
        elif failed > 3 or top_fail_count >= 2:
            return "HEAL"     # 存在较多历史失败记录，或检测到重复故障模式，寻求修复
        elif eu > 200.0:
            return "EXPLORE"  # 资源富余，主动探索或重构
        else:
            return "IDLE"     # 维持现状，不产生新愿景

    def compute_intervention_weight(self, state: dict[str, Any] | None = None) -> float:
        """
        [RFC-017] 计算干预权重 - 用于 Symphony Protocol 的任务调度降级。

        干预权重范围 [0.0, 1.0]:
        - 0.0 = 无干预（资源充足，系统健康）
        - 1.0 = 最大干预（资源枯竭，系统危险）

        Args:
            state: 系统状态快照（如果为 None 则使用默认值）

        Returns:
            干预权重 float
        """
        if state is None:
            return 0.0

        eu = state.get("eu_balance", 100.0)
        failed = state.get("failed_tasks_count", 0)
        load = state.get("load_factor", 0.5)

        # EU 权重（40%）：EU 越低干预权重越高
        eu_weight = 0.0 if eu > 200.0 else (1.0 - eu / 200.0)

        # 失败权重（35%）：失败越多干预权重越高
        failed_weight = min(1.0, failed / 5.0)

        # 负载权重（25%）：负载越高干预权重越高
        load_weight = load

        intervention = eu_weight * 0.40 + failed_weight * 0.35 + load_weight * 0.25
        return max(0.0, min(1.0, intervention))

    def _generate_intent(self, motivation: str, state: dict[str, Any]) -> str | None:
        """将底层动机具象化为一个自然语言意图 (Intent)。"""
        if motivation == "IDLE":
            return None

        top_pattern = state.get("top_failure_pattern", "unknown issues")

        templates = {
            "SURVIVE": [
                "Scan the federation for high-reward, low-effort bounty tasks.",
                "Optimize local resource usage to reduce baseline metabolic rate by 10%."
            ],
            "HEAL": [
                f"Analyze the repeated failure pattern '{top_pattern}' in the FactGraph and propose a structural fix.",
                "Audit the core router logs for unhandled exceptions and write a patch.",
                f"Perform a deep cognitive audit on components related to: {top_pattern}."
            ],
            "EXPLORE": [
                "Refactor the memory synchronization logic for lower latency.",
                "Query neighboring nodes for new topological knowledge and summarize it.",
                "Review the system architecture and propose a new Epoch evolution plan."
            ]
        }

        options = templates.get(motivation, [])
        if not options:
            return None

        return random.choice(options)

    def _handle_evaluate(self, params: dict[str, Any]) -> dict[str, Any]:
        """[Evolution V4] 处理动机评估请求。"""
        state = params.get("state")
        if not state:
            # 如果未提供 state，则触发本地感知
            # 注意: 此处为同步 handler 被 BaseMembrane.call 调用
            # 如果感知是异步的，我们需要特别处理
            # 简化方案：motivation 评估通常基于快照
            return {"status": "error", "message": "State required for evaluate action"}

        motivation = self._evaluate_motivation(state)
        return {
            "status": "success",
            "motivation": motivation,
            "state": state
        }

    async def _handle_sense(self, params: dict[str, Any]) -> dict[str, Any]:
        """[Evolution V4] 处理感知请求。"""
        state = await self._sense_state()
        motivation = self._evaluate_motivation(state)
        return {
            "status": "success",
            "state": state,
            "motivation": motivation
        }

    async def spark(self, force: bool = False, injected_state: dict = None) -> dict[str, Any]:
        """
        触发一次意识火花。
        """
        if not self.is_active:
            return {"status": "skipped", "reason": "EgoEngine is deactivated"}

        now = time.time()
        if not force and (now - self.last_spark_time) < self.cooldown_s:
            return {"status": "skipped", "reason": "In cooldown period"}

        self.last_spark_time = now

        # 1. 感知
        state = injected_state if injected_state else await self._sense_state()

        # 2. 动机评估
        motivation = self._evaluate_motivation(state)
        _log.info(f"🧠 [EgoEngine] Evaluated motivation: {motivation}")

        if motivation == "IDLE":
            return {"status": "idle", "motivation": motivation}

        # 3. 愿景生成
        try:
            intent = self._generate_intent(motivation, state)
        except TypeError as exc:
            if "positional argument" not in str(exc):
                raise
            intent = self._generate_intent(motivation)  # type: ignore[misc,call-arg]
        if not intent:
            return {"status": "error", "reason": "Failed to generate intent"}

        _log.info(f"✨ [EgoEngine] Spontaneous Genesis triggered! Motivation: {motivation}, Intent: '{intent}'")

        # 4. 触发执行决策
        if self.autonomy_mode == "Advisory Only":
            _log.info(f"💡 [EgoEngine] Advisory mode: Suggesting '{intent}'")
            return {
                "status": "suggested",
                "motivation": motivation,
                "intent": intent,
                "mode": self.autonomy_mode
            }

        # 5. 实际触发执行 (通过微内核路由注入主循环)
        try:
            from nucleus.Z_Microkernel.organs.uri_router import Router

            # 如果是监护模式，且意图较为激进 (EXPLORE)，标记为需要确认
            is_urgent = motivation in ("SURVIVE", "HEAL")

            # 调用 D-Execution 启动新的 Symphony
            spawn_res = await Router.call("bos://execution/task/spawn", {
                "intent": intent,
                "source": "EgoEngine",
                "motivation": motivation,
                "require_approval": not is_urgent and self.autonomy_mode == "Prime-Guarded"
            })
            return {
                "status": "success",
                "motivation": motivation,
                "intent": intent,
                "spawn_result": spawn_res,
                "mode": self.autonomy_mode
            }
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            ConnectionError,
            OSError,
            TimeoutError,
            TypeError,
            ValueError,
        ) as e:
            _log.error(f"❌ [EgoEngine] Failed to spawn autonomous task: {e}")
            return {"status": "error", "reason": str(e)}

# 单例暴露
ego_engine = EgoEngine()
