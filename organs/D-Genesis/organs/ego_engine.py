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

import collections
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

    # [TRK-016] Boredom detection threshold (1 hour)
    BOREDOM_THRESHOLD_SECONDS: float = 3600.0

    # [TRK-016] Metacognition constants
    EXPLORATION_HISTORY_LIMIT: int = 20
    DECISION_HISTORY_LIMIT: int = 100
    DEFAULT_EVALUATION_LIMIT: int = 10
    BIAS_THRESHOLD_PERCENTAGE: float = 50.0
    HIGH_EXPLORATION_THRESHOLD: int = 15

    # [TRK-016] Decision result constants
    DECISION_SUCCESS: str = "success"
    DECISION_ERROR: str = "error"
    DECISION_IDLE: str = "idle"
    DECISION_UNKNOWN: str = "unknown"

    # [TRK-017] Dopamine mechanism constants
    DOPAMINE_DURATION = 300  # 5 minutes of reduced cooldown after success
    MAX_CONSECUTIVE_SUCCESS = 5  # Mandatory rest after this many consecutive wins
    MAX_HISTORY_SIZE = 100  # Max entries per motivation type in trigger history
    MIN_ADAPTATION_ATTEMPTS = 5  # Minimum attempts before adapting thresholds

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

        # [TRK-016] Self-awareness: boredom detection and metacognition
        self.last_active_time: float = time.time()
        # Use deque for automatic size management (O(1) vs O(n) pop(0))
        self.exploration_history: collections.deque[str] = collections.deque(maxlen=self.EXPLORATION_HISTORY_LIMIT)
        self.decision_history: collections.deque[dict[str, Any]] = collections.deque(maxlen=self.DECISION_HISTORY_LIMIT)

        # [TRK-017] Dopamine mechanism state
        self.consecutive_success_count = 0
        self.overall_success_rate = 0.5
        self.total_attempts = 0
        self.total_successes = 0
        self._dopamine_active_until = 0.0
        self.motivation_type_trigger_history: dict[str, list[dict[str, Any]]] = {}
        self._pending_task_id: str | None = None
        self._pending_task_motivation: str | None = None
        self._base_cooldown_s = 60.0  # Store original cooldown for restoration

    async def _sense_state(self) -> dict[str, Any]:
        """[RFC-017] 真实感知当前系统的内外状态。"""
        now = time.time()
        if self._state_cache and (now - self._cache_time) < self._cache_ttl:
            return self._state_cache

        # [TRK-016] Calculate idle time for boredom detection
        idle_time = now - self.last_active_time

        state = {
            "eu_balance": 100.0,
            "failed_tasks_count": 0,
            "load_factor": 0.5,
            "idle_duration": idle_time,  # [TRK-016] Include idle duration
            "is_bored": idle_time > self.BOREDOM_THRESHOLD_SECONDS  # [TRK-016] Boredom flag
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

        # [TRK-017] Apply adaptive thresholds based on success rate
        eu_threshold = self._get_adaptive_eu_threshold()
        failed_threshold = self._get_adaptive_failed_threshold()

        if eu < eu_threshold:
            return "SURVIVE"  # 极度缺钱，寻求赚取 EU 的任务
        elif failed > failed_threshold or top_fail_count >= 2:
            return "HEAL"     # 存在较多历史失败记录，或检测到重复故障模式，寻求修复
        elif eu > 200.0:
            return "EXPLORE"  # 资源富余，主动探索或重构
        else:
            return "IDLE"     # 维持现状，不产生新愿景

    # [TRK-017] Adaptive threshold methods
    def _get_adaptive_eu_threshold(self) -> float:
        """Calculate adaptive EU threshold based on success rate."""
        if self.total_attempts < self.MIN_ADAPTATION_ATTEMPTS:
            return 20.0  # Default threshold

        # Higher success rate -> higher threshold (harder to trigger SURVIVE)
        if self.overall_success_rate > 0.7:
            return 30.0
        elif self.overall_success_rate < 0.3:
            return 10.0
        else:
            return 20.0

    def _get_adaptive_failed_threshold(self) -> float:
        """Calculate adaptive failed tasks threshold based on success rate."""
        if self.total_attempts < self.MIN_ADAPTATION_ATTEMPTS:
            return 3  # Default threshold

        # Lower success rate -> lower threshold (easier to trigger HEAL)
        if self.overall_success_rate > 0.7:
            return 4  # Require more failures to trigger HEAL when successful
        elif self.overall_success_rate < 0.3:
            return 2  # Trigger HEAL more easily when struggling
        else:
            return 3

    def _check_dopamine_expiry(self) -> None:
        """[TRK-017] Check if dopamine effect has expired and restore base cooldown."""
        now = time.time()
        if now > self._dopamine_active_until and self.cooldown_s != self._base_cooldown_s:
            self.cooldown_s = self._base_cooldown_s
            _log.info(f"⏰ [EgoEngine] Dopamine expired, restored cooldown to {self.cooldown_s}s")

    def _enforce_mandatory_rest(self) -> None:
        """[TRK-017] Enforce mandatory rest period after consecutive successes."""
        self.cooldown_s = 300.0  # 5 minutes rest
        self.consecutive_success_count = 0
        _log.warning(f"😴 [EgoEngine] Mandatory rest enforced after {self.MAX_CONSECUTIVE_SUCCESS} consecutive successes")

    def _update_overall_success_rate(self) -> None:
        """[TRK-017] Update overall success rate from counters."""
        if self.total_attempts == 0:
            self.overall_success_rate = 0.5
        else:
            self.overall_success_rate = self.total_successes / self.total_attempts
        _log.debug(f"📊 [EgoEngine] Success rate updated: {self.overall_success_rate:.2f} ({self.total_successes}/{self.total_attempts})")

    def _record_motivation_outcome(self, motivation: str, success: bool) -> None:
        """[TRK-017] Record motivation type outcome for effectiveness tracking."""
        if motivation not in self.motivation_type_trigger_history:
            self.motivation_type_trigger_history[motivation] = []

        record = {
            "success": success,
            "timestamp": time.time()
        }
        self.motivation_type_trigger_history[motivation].append(record)

        # Enforce max history size to prevent memory leak
        if len(self.motivation_type_trigger_history[motivation]) > self.MAX_HISTORY_SIZE:
            self.motivation_type_trigger_history[motivation].pop(0)

    def analyze_motivation_effectiveness(self) -> list[tuple[str, float]]:
        """
        [TRK-017] Analyze which motivation types are most effective.

        Returns:
            List of (motivation_type, success_rate) tuples sorted by effectiveness descending
        """
        effectiveness = []

        for motivation, history in self.motivation_type_trigger_history.items():
            if not history:
                effectiveness.append((motivation, 0.0))
                continue

            successes = sum(1 for record in history if record["success"])
            success_rate = successes / len(history)
            effectiveness.append((motivation, success_rate))

        # Sort by success rate descending
        effectiveness.sort(key=lambda x: x[1], reverse=True)
        return effectiveness

    async def _check_task_completion(self) -> tuple[str, str, str] | None:
        """
        [TRK-017] Check if pending task completed and return (task_id, state, motivation).

        Returns:
            (task_id, state, motivation) tuple where state is "completed" or "failed", or None if no pending task
        """
        if not self._pending_task_id:
            return None

        try:
            # Try to query TaskStore via Router
            from nucleus.Z_Microkernel.organs.uri_router import Router
            result = await Router.call("bos://execution/task/query", {
                "task_id": self._pending_task_id
            })

            if isinstance(result, dict):
                state = result.get("state")
                if state in ("completed", "failed"):
                    task_id = self._pending_task_id
                    motivation = self._pending_task_motivation or "UNKNOWN"
                    self._pending_task_id = None
                    self._pending_task_motivation = None
                    return (task_id, state, motivation)

        except Exception as e:  # noqa: BLE001
            _log.debug(f"[EgoEngine] Failed to query task status: {e}")

        return None

    def _handle_task_success(self, motivation: str) -> None:
        """[TRK-017] Handle successful task completion with dopamine reward."""
        # Reduce cooldown from 60s to 30s for dopamine duration
        self.cooldown_s = 30.0
        self._dopamine_active_until = time.time() + self.DOPAMINE_DURATION

        # Track consecutive successes
        self.consecutive_success_count += 1

        # Update overall success metrics
        self.total_successes += 1
        self.total_attempts += 1
        self._update_overall_success_rate()

        # Record motivation outcome
        self._record_motivation_outcome(motivation, True)

        _log.info(
            f"🧬 [EgoEngine] Dopamine activated! Cooldown: {self.cooldown_s}s, "
            f"Consecutive successes: {self.consecutive_success_count}, "
            f"Success rate: {self.overall_success_rate:.2f}"
        )

    def _handle_task_failure(self, motivation: str) -> None:
        """[TRK-017] Handle task failure by resetting consecutive success counter."""
        # Reset consecutive successes
        self.consecutive_success_count = 0

        # Update overall success metrics
        self.total_attempts += 1
        self._update_overall_success_rate()

        # Record motivation outcome
        self._record_motivation_outcome(motivation, False)

        _log.info(
            f"💔 [EgoEngine] Task failed. Consecutive successes reset to 0, "
            f"Success rate: {self.overall_success_rate:.2f}"
        )

    async def process_pending_task_result(self) -> None:
        """
        [TRK-017] Process pending task result and apply dopamine effects.

        This should be called periodically to check if the pending task completed
        and apply the appropriate dopamine response.
        """
        result = await self._check_task_completion()
        if result:
            task_id, state, motivation = result
            if state == "completed":
                self._handle_task_success(motivation)
            elif state == "failed":
                self._handle_task_failure(motivation)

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

        # [TRK-017] Check dopamine expiry first
        self._check_dopamine_expiry()

        if not force and (now - self.last_spark_time) < self.cooldown_s:
            return {"status": "skipped", "reason": "In cooldown period"}

        self.last_spark_time = now

        # [TRK-017] Check for mandatory rest after consecutive successes
        if not force and self.consecutive_success_count >= self.MAX_CONSECUTIVE_SUCCESS:
            self._enforce_mandatory_rest()
            return {"status": "skipped", "reason": "Mandatory rest after consecutive successes"}

        # 1. 感知
        state = injected_state if injected_state else await self._sense_state()

        # 2. 动机评估
        motivation = self._evaluate_motivation(state)

        # [TRK-016] Override motivation if bored
        if state.get("is_bored", False):
            motivation = "EXPLORE"
            _log.info(f"😴 [EgoEngine] Boredom detected! Overriding motivation to EXPLORE after {state.get('idle_duration', 0):.0f}s idle")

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

            # [TRK-016] Track exploration direction (deque auto-manages size)
            if motivation == "EXPLORE":
                self.exploration_history.append(intent)  # Store actual intent, not just "EXPLORE"
                _log.info(f"🧭 [EgoEngine] Exploration tracked, history size: {len(self.exploration_history)}")

            # [TRK-016] Update last_active_time after successful spawn
            self.last_active_time = time.time()

            # [TRK-016] Record decision for metacognition (deque auto-manages size)
            decision_record = {
                "motivation": motivation,
                "intent": intent,
                "result": self.DECISION_SUCCESS,
                "timestamp": time.time()
            }
            self.decision_history.append(decision_record)

            # [TRK-017] Store task_id and motivation for dopamine tracking
            task_id = spawn_res.get("task_id") if isinstance(spawn_res, dict) else None
            if task_id:
                self._pending_task_id = task_id
                self._pending_task_motivation = motivation
                _log.debug(f"🎯 [EgoEngine] Tracking task {task_id} with motivation {motivation}")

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

            # [TRK-016] Record failed decision for metacognition
            decision_record = {
                "motivation": motivation,
                "intent": intent,
                "result": self.DECISION_ERROR,
                "timestamp": time.time()
            }
            self.decision_history.append(decision_record)

            return {"status": "error", "reason": str(e)}

    def evaluate_past_decisions(self, limit: int = 10) -> list[tuple[dict[str, Any], float]]:
        """
        [TRK-016] Evaluate past decisions and score them based on results.

        Args:
            limit: Maximum number of recent decisions to evaluate

        Returns:
            List of (decision, score) tuples where score is 0.0-1.0
        """
        # Convert deque to list for slicing (deque doesn't support negative slicing)
        all_decisions = list(self.decision_history)
        recent_decisions = all_decisions[-limit:] if all_decisions else []
        scored_decisions = []

        for decision in recent_decisions:
            # Score based on result status using constants
            result = decision.get("result", self.DECISION_UNKNOWN)
            if result == self.DECISION_SUCCESS:
                score = 1.0
            elif result == self.DECISION_ERROR:
                score = 0.0
            elif result == self.DECISION_IDLE:
                score = 0.5  # Neutral score for idle
            else:
                score = 0.3  # Low score for unknown results

            scored_decisions.append((decision, score))

        _log.info(f"📊 [EgoEngine] Evaluated {len(scored_decisions)} past decisions")
        return scored_decisions

    def generate_self_reflection_report(self) -> dict[str, Any]:
        """
        [TRK-016] Analyze decision patterns and generate a self-reflection report.

        Returns:
            Structured report with patterns, biases, and insights
        """
        if not self.decision_history:
            return {
                "status": "no_data",
                "message": "No decisions to analyze",
                "patterns": {},
                "biases": [],
                "insights": []
            }

        # Analyze motivation patterns
        motivation_counts: dict[str, int] = {}
        motivation_success: dict[str, list[float]] = {}

        for decision in self.decision_history:
            motivation = decision.get("motivation", "UNKNOWN")
            result = decision.get("result", "unknown")

            motivation_counts[motivation] = motivation_counts.get(motivation, 0) + 1

            # Track success rates per motivation
            if motivation not in motivation_success:
                motivation_success[motivation] = []
            score = 1.0 if result == "success" else 0.0
            motivation_success[motivation].append(score)

        # Calculate success rates
        success_rates: dict[str, float] = {}
        for motivation, scores in motivation_success.items():
            if scores:
                success_rates[motivation] = sum(scores) / len(scores)

        # Identify biases (e.g., preferring certain motivations)
        total_decisions = len(self.decision_history)
        biases = []
        for motivation, count in motivation_counts.items():
            percentage = (count / total_decisions) * 100
            if percentage > 50:
                biases.append(f"Heavy preference for {motivation} ({percentage:.1f}% of decisions)")

        # Generate insights
        insights = []
        if success_rates:
            best_motivation = max(success_rates.items(), key=lambda x: x[1])
            insights.append(f"Highest success rate: {best_motivation[0]} ({best_motivation[1]*100:.1f}%)")

        if len(self.exploration_history) > 15:
            insights.append(f"High exploration activity: {len(self.exploration_history)} explorations tracked")

        report = {
            "status": "success",
            "total_decisions": total_decisions,
            "patterns": {
                "motivation_distribution": motivation_counts,
                "success_rates": success_rates
            },
            "biases": biases,
            "insights": insights,
            "exploration_count": len(self.exploration_history)
        }

        _log.info(f"🪞 [EgoEngine] Generated self-reflection report with {len(insights)} insights")
        return report

# 单例暴露
ego_engine = EgoEngine()
