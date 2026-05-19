---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# P2 全面设计文档 — SharedBrain B-OS 六大场景修复 (续)

## Context

基于六大场景深度Review，已完成 P2-5(收割失败反馈)、P2-6(拍卖审计日志)、P2-13(隔离释放健康检查)。本文档为剩余 11 项 P2 items 提供完整设计方案。

---

## P2-1: RCA 知识库检索

### 问题
Emergency Audit Server 完成根因分析后，结果仅存内存，无法被其他节点复用。

### 设计

**核心思想：** EAR Server 分析完成后，将 RCA 结论写入 `KnowledgeStore`，打上 `source=ear` 标签。

**新增方法 — `EmergencyAuditServer.record_rca_result()`:**

```python
# organs/D_Immunity/organs/emergency_audit_server.py

async def record_rca_result(
    self,
    ear_id: str,
    root_cause: str,
    severity: str,
    affected_organs: list[str],
    fix_suggestion: str,
) -> bool:
    """将RCA结论写入KnowledgeStore，供后续检索。

    Args:
        ear_id: EAR请求ID
        root_cause: 根因描述
        severity: 严重程度
        affected_organs: 受影响器官列表
        fix_suggestion: 修复建议

    Returns:
        是否成功写入
    """
    from organs.D_Harvest.storage.knowledge_store import KnowledgeStore

    store = KnowledgeStore()

    # 构建RCA知识条目
    rca_content = (
        f"## Root Cause Analysis — {ear_id}\n\n"
        f"**Severity:** {severity}\n\n"
        f"**Affected Organs:** {', '.join(affected_organs)}\n\n"
        f"## Root Cause\n\n{root_cause}\n\n"
        f"## Fix Suggestion\n\n{fix_suggestion}"
    )

    item_id = await store.store_knowledge(
        uri=f"ear://rca/{ear_id}",
        title=f"RCA: {ear_id} — {severity}",
        body=rca_content,
        metadata={
            "source": "ear",
            "ear_id": ear_id,
            "severity": severity,
            "affected_organs": affected_organs,
            "event_type": "rca_completed",
        },
        quality_score=0.9,  # RCA结论高质量
        visibility="federated",  # 联邦可见
    )

    return item_id is not None
```

**检索接口 — `EmergencyAuditServer.query_rca_knowledge()`:**

```python
async def query_rca_knowledge(
    self,
    symptom_keywords: list[str],
    organ_id: str | None = None,
    limit: int = 5,
) -> list[dict]:
    """检索相似症状的历史RCA知识。

    Args:
        symptom_keywords: 症状关键词列表
        organ_id: 可选，限定特定器官
        limit: 返回数量

    Returns:
        匹配的历史RCA条目列表
    """
    from organs.D_Harvest.storage.knowledge_store import KnowledgeStore

    store = KnowledgeStore()

    # 多关键词模糊检索
    results = []
    for keyword in symptom_keywords:
        items = await store.search_knowledge(
            query=keyword,
            limit=limit,
            min_quality=0.5,
            use_bm25=True,
        )
        # 过滤ear来源
        items = [i for i in items if i.get("metadata", {}).get("source") == "ear"]
        if organ_id:
            items = [
                i for i in items
                if organ_id in i.get("metadata", {}).get("affected_organs", [])
            ]
        results.extend(items)

    # 去重+排序
    seen = set()
    deduped = []
    for r in results:
        if r["id"] not in seen:
            seen.add(r["id"])
            deduped.append(r)

    return sorted(deduped, key=lambda x: x["quality_score"], reverse=True)[:limit]
```

**触发时机：** `run_audit()` 分析完成后，调用 `record_rca_result()`。

**依赖：** `KnowledgeStore` 已存在（无需新依赖）。

---

## P2-2: Recovery SLO 定义

### 问题
Swarm Self-Correction 缺少明确的恢复时间目标，无法量化"恢复成功"。

### 设计

**SLO 规范 — `organs/D_Immunity/organs/recovery_slo.py` (NEW):**

```python
"""
RecoverySLO — Swarm Self-Correction Phase 4: Observability

定义并追踪恢复时间 SLO。
"""

from dataclasses import dataclass, field
from typing import Literal
import time

# SLO 常量
SLO_INCIDENT_MTTR_SECONDS: float = 300.0   # 5分钟内恢复
SLO_DETECTION_SECONDS: float = 30.0        # 30秒内检测
SLO_QUARANTINE_SECONDS: float = 60.0       # 1分钟内隔离


@dataclass
class SLORecord:
    """单次事件的SLO记录"""
    incident_id: str
    phase: Literal["detection", "response", "recovery", "observed"]
    started_at: float
    completed_at: float | None = None
    breached: bool = False


class RecoverySLO:
    """追踪各阶段SLO达成情况"""

    def __init__(self):
        self._records: dict[str, SLORecord] = {}
        self._current_phase: dict[str, str] = {}  # incident_id -> phase

    def start_phase(self, incident_id: str, phase: str) -> None:
        """开始一个阶段计时"""
        self._records[incident_id] = SLORecord(
            incident_id=incident_id,
            phase=phase,
            started_at=time.time(),
        )
        self._current_phase[incident_id] = phase

    def complete_phase(self, incident_id: str) -> bool:
        """完成当前阶段，返回是否SLO达成"""
        record = self._records.get(incident_id)
        if not record:
            return False

        elapsed = time.time() - record.started_at
        thresholds = {
            "detection": SLO_DETECTION_SECONDS,
            "response": SLO_QUARANTINE_SECONDS,
            "recovery": SLO_INCIDENT_MTTR_SECONDS,
        }

        threshold = thresholds.get(record.phase, float("inf"))
        record.completed_at = time.time()
        record.breached = elapsed > threshold

        _log.info(
            "📊 [SLO] Incident %s %s: %.1fs (threshold: %.1fs, breached: %s)",
            incident_id, record.phase, elapsed, threshold, record.breached
        )
        return not record.breached

    def get_incident_summary(self, incident_id: str) -> dict:
        """获取事件SLO汇总"""
        record = self._records.get(incident_id)
        if not record:
            return {}

        elapsed = time.time() - record.started_at
        threshold = {
            "detection": SLO_DETECTION_SECONDS,
            "response": SLO_QUARANTINE_SECONDS,
            "recovery": SLO_INCIDENT_MTTR_SECONDS,
        }.get(record.phase, float("inf"))

        return {
            "incident_id": incident_id,
            "current_phase": record.phase,
            "elapsed_seconds": round(elapsed, 1),
            "threshold_seconds": threshold,
            "on_track": elapsed <= threshold,
            "breached": record.breached,
        }

    def get_slo_stats(self) -> dict:
        """获取SLO统计"""
        all_records = list(self._records.values())
        if not all_records:
            return {"total_incidents": 0, "slo_compliance": 1.0}

        total = len(all_records)
        breached = sum(1 for r in all_records if r.breached)
        return {
            "total_incidents": total,
            "slo_compliance": round((total - breached) / total, 3),
            "breached_count": breached,
            "thresholds": {
                "detection": SLO_DETECTION_SECONDS,
                "response": SLO_QUARANTINE_SECONDS,
                "recovery": SLO_INCIDENT_MTTR_SECONDS,
            }
        }
```

**集成点：**
- `EmergencyAuditServer.run_audit()`: 开始时调用 `slo.start_phase(ear_id, "detection")`，收到 EAR 时 `complete_phase()`
- `OrganQuarantine.quarantine()`: 调用 `slo.start_phase(organ_id, "response")`，隔离完成时 `complete_phase()`
- `VisionMetabolizer.on_recovery()`: 调用 `slo.start_phase(task_id, "recovery")`，恢复完成时 `complete_phase()`

---

## P2-3: 知识事件 fire-and-forget

### 问题
`KnowledgeStore.store_knowledge()` 中 `_publish_knowledge_created_event()` 和 `_trigger_index_update()` 虽已使用 `asyncio.create_task()` 异步触发，但调用方等待返回值。

### 设计

**无需代码修改 — 架构已是异步：**

`knowledge_store.py` 第 242-246 行和 248-256 行已经使用 `asyncio.create_task()` fire-and-forget 模式。这是正确的设计：

```python
# 第 242 行 — 已经是 fire-and-forget
asyncio.create_task(
    bus.publish_knowledge_created(...)
)  # 没有 await

# 第 248 行 — 已经是 fire-and-forget
asyncio.create_task(
    manager.on_knowledge_change(...)
)  # 没有 await
```

**结论：** P2-3 无需修改。架构已正确实现。文档补充说明：

```markdown
## 知识事件异步说明

`store_knowledge()` 是异步方法，但其内部的知识创建事件发布和索引触发均采用 **fire-and-forget** 模式：

- `_publish_knowledge_created_event()`: 使用 `asyncio.create_task()` 异步发布，不阻塞存储操作
- `_trigger_index_update()`: 使用 `asyncio.create_task()` 异步触发，不阻塞存储操作

调用方 `store_knowledge()` 返回 `item_id` 时，知识事件已入队待处理，但不保证已完成。这确保了：
1. 高吞吐量场景下存储操作不被事件订阅者阻塞
2. 事件处理失败不影响主存储流程
3. 符合 "主流程优先，副作用异步" 的设计原则
```

---

## P2-4: 增量更新机制

### 问题
`KnowledgeStore` 每次全量构建 BM25 索引，大型知识库下性能差。

### 设计

**增量索引管理器 — `organs/D_Harvest/index/auto_index_manager.py` (已有存根):**

当前 `knowledge_store.py` 第 35-45 行已有 `_get_index_manager()` 延迟加载。需完善 `AutoIndexManager`:

```python
# organs/D_Harvest/index/auto_index_manager.py

class IncrementalIndexManager:
    """增量索引管理器 — 监听知识变更事件，只更新受影响文档"""

    def __init__(self):
        self._pending_updates: dict[int, str] = {}  # item_id -> action
        self._index_dirty = False
        self._batch_size = 100
        self._last_commit_time = 0.0

    async def on_knowledge_change(
        self,
        action: str,  # "create" | "update" | "delete"
        item_id: int,
        data: dict,
    ) -> None:
        """接收知识变更事件，更新待处理队列。

        这是一个 **O(1)** 操作，将变更加入队列而非立即重排。
        """
        self._pending_updates[item_id] = action
        self._index_dirty = True

        # 批量达到阈值时触发增量更新
        if len(self._pending_updates) >= self._batch_size:
            await self._flush_updates()

    async def _flush_updates(self) -> None:
        """执行增量更新 — 只重排受影响的文档"""
        if not self._pending_updates:
            return

        _log.info("🔄 [Index] Flushing %d incremental updates", len(self._pending_updates))

        # TODO: 实现增量 BM25 重排
        # 策略：
        # 1. 对于 "create/update" — 重新计算该文档的 TF-IDF 向量
        # 2. 对于 "delete" — 从索引中移除
        # 3. 全局 IDF 值保持不变（IDF 依赖整个语料库）

        self._pending_updates.clear()
        self._index_dirty = False
        self._last_commit_time = time.time()

    async def search(self, query: str, top_k: int = 20) -> list[dict]:
        """搜索时检查是否需要 flush"""
        if self._index_dirty:
            await self._flush_updates()
        # ... 调用实际 BM25 搜索

    def get_pending_count(self) -> int:
        return len(self._pending_updates)
```

**触发条件：**
- `item_id` 变更时：`on_knowledge_change()` 入队
- 搜索请求到达时：检查 `_index_dirty`，触发 flush
- 定时器：每 5 分钟强制 flush

---

## P2-7: 恶意投标检测

### 问题
`TaskAuctioneer.select_winner()` 无法识别恶意低价或虚假声誉投标。

### 设计

**投标验证器 — `organs/D_Execution/organs/bid_validator.py` (NEW):**

```python
"""
BidValidator — 投标安全验证

检测恶意投标行为：
1. 价格异常：远低于成本或远高于市场
2. 声誉异常：新节点零声誉突然高频投标
3. 模式异常：同一节点短时间内多次投标
"""

from dataclasses import dataclass
from collections import defaultdict
import time

# 阈值常量
PRICE_DEVIATION_THRESHOLD = 0.3   # 超出市场均价 30% 标记
MIN_REPUTATION_FOR_HIGH_VALUE = 0.3  # 高价值任务最低声誉
BID_COOLDOWN_SECONDS = 5.0        # 同节点最小投标间隔


@dataclass
class BidValidationResult:
    is_valid: bool
    risk_level: str  # "low" | "medium" | "high"
    reasons: list[str]
    risk_score: float  # 0.0 - 1.0


class BidValidator:
    """投标验证器"""

    def __init__(self):
        self._bid_timestamps: dict[str, float] = defaultdict(list)  # node_id -> timestamps
        self._recent_prices: list[float] = []  # 滑动窗口

    def validate_bid(
        self,
        bid: dict,
        rfp_budget: float,
        avg_historical_price: float | None = None,
    ) -> BidValidationResult:
        """验证单个投标的安全性"""
        node_id = bid.get("node_id", "unknown")
        price = bid.get("bid_price", 0.0)
        reputation = bid.get("reputation", 0.0)
        reasons = []
        risk_score = 0.0

        # 1. 价格天花板检查
        if price > rfp_budget * 1.1:
            reasons.append(f"Price {price} exceeds budget {rfp_budget}")
            risk_score += 0.4

        # 2. 价格异常检测
        if self._recent_prices and avg_historical_price:
            market_avg = sum(self._recent_prices[-10:]) / min(len(self._recent_prices), 10)
            deviation = abs(price - market_avg) / max(market_avg, 0.01)
            if deviation > PRICE_DEVIATION_THRESHOLD:
                reasons.append(f"Price deviates {deviation:.0%} from market")
                risk_score += 0.3

        # 3. 声誉-价格不匹配
        if price < rfp_budget * 0.3 and reputation < MIN_REPUTATION_FOR_HIGH_VALUE:
            reasons.append("Low price with low reputation — potential dumping")
            risk_score += 0.3

        # 4. 投标频率异常
        now = time.time()
        self._bid_timestamps[node_id].append(now)
        # 清理 60 秒外记录
        self._bid_timestamps[node_id] = [
            t for t in self._bid_timestamps[node_id] if now - t < 60
        ]
        if len(self._bid_timestamps[node_id]) > 10:
            reasons.append(f"Node {node_id} bid {len(self._bid_timestamps[node_id])} times in 60s")
            risk_score += 0.5

        # 更新历史价格
        self._recent_prices.append(price)
        if len(self._recent_prices) > 100:
            self._recent_prices.pop(0)

        is_valid = risk_score < 0.5
        risk_level = "high" if risk_score >= 0.7 else "medium" if risk_score >= 0.5 else "low"

        return BidValidationResult(
            is_valid=is_valid,
            risk_level=risk_level,
            reasons=reasons,
            risk_score=risk_score,
        )
```

**集成点：** `TaskAuctioneer.submit_bid()` 入口处调用：

```python
def submit_bid(self, task_id: str, bid_data: dict) -> None:
    # 新增：投标安全验证
    validator = BidValidator()
    budget = self._price_ceilings.get(task_id, 1000.0)
    result = validator.validate_bid(bid_data, budget)

    if not result.is_valid:
        _log.warning("🚫 [Auctioneer] Rejected suspicious bid: %s", result.reasons)
        # 记录但不拒绝 — 保留审计日志，由 winner selection 权衡
        self._add_audit("suspicious_bid", {
            "task_id": task_id,
            "node_id": bid_data.get("node_id"),
            "risk_score": result.risk_score,
            "reasons": result.reasons,
        })
        return  # 直接丢弃高风险投标

    # ... 原有逻辑
```

---

## P2-8: 无投标 fallback 处理

### 问题
`TaskAuctioneer.run_auction()` 在无投标时返回 `None`，调用方无明确处理策略。

### 设计

**三层 Fallback 策略 — `TaskAuctioneer.run_auction()` 增强:**

```python
async def run_auction(self, task_id: str) -> dict | None:
    """
    在拍卖窗口内收集并返回最佳投标。
    无投标时按三层 fallback 策略处理：
    1. 降低价格重试（RFP 价格降低 20%）
    2. 放宽能力匹配要求
    3. 本地执行（零 EU 预算）
    """
    await asyncio.sleep(self._auction_window)
    bids = self._active_auctions.pop(task_id, [])
    winner = self.select_winner(bids)

    if winner:
        await self.broadcast_market_result(task_id, winner)
        self._add_audit("auction_completed", {...})
        return winner

    # [P2-8] 无投标 fallback
    _log.warning("📉 [Auctioneer] No bids for task %s, attempting fallback", task_id)
    self._add_audit("auction_fallback", {"task_id": task_id, "fallback_attempted": True})

    # Tier 1: 价格重试
    retry_budget = self._price_ceilings.get(task_id, 1000.0) * 0.8
    _log.info("📢 [Auctioneer] Tier1 fallback: re-broadcast with reduced budget %.2f", retry_budget)

    # 重新广播 RFP（带上重试标记）
    from organs.D_Gateway.organs.p2p_discovery import get_p2p
    await get_p2p().broadcast_rfp({
        "task_id": task_id,
        "max_bid_price": retry_budget,
        "is_retry": True,
    })

    # 等待第二轮
    await asyncio.sleep(self._auction_window)
    bids = self._active_auctions.pop(task_id, [])
    winner = self.select_winner(bids)
    if winner:
        return winner

    # Tier 2: 返回"无可用节点"标记，由调度器处理
    return {
        "task_id": task_id,
        "status": "no_bids",
        "fallback_tier": 2,
        "message": "No qualified bids after retry. Schedule local execution.",
    }
```

**调用方处理：** `ExecutionCoordinator.on_auction_result()`:

```python
async def on_auction_result(self, result: dict) -> None:
    if result.get("status") == "no_bids":
        # 降级到本地规划器
        _log.warning("🏠 [Coordinator] Auction failed, falling back to LocalPlanner")
        local_plan = await LocalPlanner.plan(result["task_id"])
        # 本地执行，零 EU 成本
```

---

## P2-10: 层间转换规则

### 问题
六层记忆模型缺少明确的层间数据转换规则文档。

### 设计

**设计文档 — `organs/D_Memory/docs/LAYER_TRANSITION_RULES.md` (NEW):**

```markdown
# 六层记忆层间转换规则

## 形式化定义

```
Transition(T, L_a, L_b) := 满足 L_a → L_b 条件时，将实体 T 从层 A 迁移到层 B
```

## 转换规则矩阵

| 源层 | 目标层 | 触发条件 | 转换操作 | 保留属性 |
|------|--------|----------|----------|----------|
| L0 | L1 | 系统启动完成 | 反序列化 genome.json → L1_transient | id, config, version |
| L1 | L2 | agent session 结束 | pickle L1 → SQLite L2_private | memory items |
| L2 | L3 | session 间共享请求 | L2_private → L3_shared (by role) | capability, fact |
| L3 | L4 | 多节点共识请求 | L3_shared → L4_consensus (quorum) | shared_facts |
| L4 | L5 | 跨 family 联邦请求 | L4_consensus → L5_collective (federation) | wisdom |
| L5 | L4 | 联邦成员退出 | L5_collective → L4_consensus (invalidate) | — |
| L4 | L3 | 共识超时/失败 | L4_consensus → L3_shared (rollback) | shared_facts |
| L3 | L2 | 数据老化 > 30d | L3_shared → L2_private (archive) | fact, confidence |
| L2 | L1 | 显式删除请求 | L2_private → L1_transient (tombstone) | id, delete_ts |
| L1 | L0 | 进程退出 | L1_transient → genome.json (snapshot) | config only |

## 转换条件详解

### L1 → L2 (Private Archive)
- **触发**: `MemoryManager.close()` 或 session 超时
- **条件**: 数据已至少 24 小时未被访问
- **操作**: `pickle.dump()` → `L2_private` 表
- **冲突解决**: L2 版本 > L1 版本时覆盖

### L2 → L3 (Shared Promotion)
- **触发**: `AccessLevel.READ` 请求来自其他 agent，且 `role_id` 匹配
- **条件**: 数据 `visibility='shared'` 且 `confidence > 0.7`
- **操作**: INSERT INTO `L3_shared`
- **冲突解决**: Last-Write-Wins with vector clock

### L3 → L4 (Consensus Promotion)
- **触发**: `CellCoordinator.propose_to_consensus()`
- **条件**: ≥3 节点持有相同数据，触发快照
- **操作**: Raft-like 共识协议写入 `L4_consensus`
- **一致性**: 多数节点确认后 commit

### L4 → L5 (Collective Federation)
- **触发**: `FamilyHiveNetwork.propose_to_federation()`
- **条件**: 跨 family 共享知识，且 ≥N 成员投票
- **操作**: DHT 广播 + 联邦签名验证
- **可见性**: Nectar 授权后跨 family 可见

## 数据保留策略

```
L0: 不持久化 (仅运行时)
L1: 进程生命周期
L2: 90 天后降级到 L1 (tombstone)
L3: 30 天无访问降级到 L2
L4: 共识达成后永久保留 (append-only)
L5: 联邦成员持有时保留，退出时清除
```

## 实施检查点

1. ✅ L0 ↔ L1: `GenomeManager` 已实现
2. ✅ L1 ↔ L2: `MemoryManager` 已实现
3. ⚠️ L2 ↔ L3: `CellCoordinator` 已有占位，需完善 `promote_to_shared()`
4. ⚠️ L3 ↔ L4: `HoloMemoryState` 已有共识接口，需 Raft 实现
5. ⚠️ L4 ↔ L5: `FamilyHiveNetwork` 已有占位，需 Federation Protocol
```

---

## P2-11: WHITELIST 运行时验证

### 问题
`hatcher.py` 注释提到 WHITELIST 验证，但运行时无验证逻辑。

### 设计

**运行时白名单验证 — `organs/D_Execution/organs/engine/hatcher.py` 增强:**

```python
# hatcher.py 第 70 行注释后补充实现

# 允许注入的环境变量白名单
_ALLOWED_ENV_VARS = frozenset({
    "PATH",
    "HOME",
    "TMPDIR",
    "LANG",
    "LC_ALL",
    # B-OS 特定
    "BRAIN_DIR",
    "NODE_ID",
    "AGENT_ID",
    "LOG_LEVEL",
    "DATA_DIR",
})

def _validate_env_injection(env: dict) -> bool:
    """验证注入的环境变量是否在白名单内。

    Returns:
        True if all env vars are whitelisted, False otherwise.
    """
    blocked = [k for k in env.keys() if k not in _ALLOWED_ENV_VARS]
    if blocked:
        _log.error(
            "🚫 [Hatcher] Blocked non-whitelisted env vars: %s. "
            "Allowed: %s",
            blocked,
            _ALLOWED_ENV_VARS,
        )
        return False
    return True


def _secure_popen(env: dict, *args, **kwargs) -> subprocess.Popen:
    """安全的 subprocess.Popen — SECURELY inject only whitelisted env vars."""
    if not _validate_env_injection(env):
        raise ValueError(
            f"Environment variable injection blocked: "
            f"only {', '.join(sorted(_ALLOWED_ENV_VARS))} are permitted."
        )

    # 清理所有非白名单变量
    clean_env = {k: v for k, v in env.items() if k in _ALLOWED_ENV_VARS}

    return subprocess.Popen(*args, env=clean_env, **kwargs)
```

---

## P2-12: TL 决策标准透明度

### 问题
`FamilyHiveNetwork` 的 TL (Trust Level) 决策缺少透明公示机制。

### 设计

**TL 决策日志 — `FamilyHiveNetwork` 增强:**

```python
class FamilyHiveNetwork:
    # 新增 TL 决策审计日志
    _tl_decision_log: list[dict] = []

    def register_member(
        self,
        twin_id: str,
        member_name: str,
        role: str = "member",
        permissions: list[str] | None = None,
        initial_trust_level: TrustLevel | None = None,
    ) -> FamilyHiveNode:
        """注册成员 — 记录 TL 决策链"""

        # 决策过程透明化
        decision = {
            "twin_id": twin_id,
            "action": "register",
            "timestamp": datetime.now(UTC).isoformat(),
            "proposed_tl": (initial_trust_level or TrustLevel.ACQUAINTANCE).value,
            "decision_factors": [],
        }

        # 决策因素分析
        if initial_trust_level:
            decision["decision_factors"].append(f"explicit_request: {initial_trust_level.value}")
        else:
            decision["decision_factors"].append("default: ACQUAINTANCE (no prior relationship)")

        # TODO: 集成更多决策因素
        # - 历史交互记录 (from HoloMemory)
        # - ReputationLedger 评分
        # - 家族成员推荐

        # 记录决策
        self._tl_decision_log.append(decision)
        if len(self._tl_decision_log) > 1000:
            self._tl_decision_log = self._tl_decision_log[-500:]

        _log.info(
            "🔍 [FamilyHive] TL Decision for %s: %s — factors: %s",
            twin_id,
            decision["proposed_tl"],
            decision["decision_factors"],
        )

        # ... 原有注册逻辑

    def get_tl_decision_audit(self, twin_id: str | None = None, limit: int = 50) -> list[dict]:
        """获取TL决策审计日志，用于透明公示。

        Args:
            twin_id: 可选，筛选特定节点
            limit: 返回条数

        Returns:
            TL决策记录列表
        """
        if twin_id:
            return [d for d in self._tl_decision_log if d["twin_id"] == twin_id][-limit:]
        return self._tl_decision_log[-limit:]
```

---

## P2-14: 奖励阈值提取

### 问题
reward engine 的阈值硬编码在代码中，无法运行时调整。

### 设计

**奖励阈值配置 — `organs/D_Economy/organs/reward_constants.py` (NEW):**

```python
"""
Reward Constants — 提取所有奖励相关阈值常量

从 reward_engine.py 和 nectar_engine.py 中提取硬编码常量，
统一管理并支持运行时覆盖。
"""

from dataclasses import dataclass
from typing import Literal

# 能量阈值
MIN_EU_BALANCE_TO_REWARD: float = 10.0     # 最低 EU 余额才能发放奖励
MAX_REWARD_PER_TX: float = 1000.0          # 单笔最大奖励额度
REWARD_COOLDOWN_SECONDS: float = 60.0       # 同节点奖励冷却时间

# 质量阈值
MIN_QUALITY_FOR_NECTAR_REWARD: float = 0.5  # 质量 >= 0.5 才发 Nectar
HIGH_QUALITY_THRESHOLD: float = 0.8         # 高质量阈值（额外奖励）

# 数量阈值
MIN_TASKS_FOR_STREAK: int = 5               # 连续奖励的最低任务数
STREAK_BONUS_MULTIPLIER: float = 1.2        # 连续奖励倍率

# 等级阈值
REPUTATION_TIER_BRONZE: float = 0.0        # 青铜声誉阈值
REPUTATION_TIER_SILVER: float = 0.5        # 白银
REPUTATION_TIER_GOLD: float = 0.75         # 黄金
REPUTATION_TIER_PLATINUM: float = 0.9      # 白金


@dataclass
class RewardThresholds:
    """奖励阈值配置 — 支持运行时覆盖"""
    min_eu_balance: float = MIN_EU_BALANCE_TO_REWARD
    max_reward_per_tx: float = MAX_REWARD_PER_TX
    reward_cooldown: float = REWARD_COOLDOWN_SECONDS
    min_quality: float = MIN_QUALITY_FOR_NECTAR_REWARD
    high_quality: float = HIGH_QUALITY_THRESHOLD
    min_streak_tasks: int = MIN_TASKS_FOR_STREAK
    streak_bonus: float = STREAK_BONUS_MULTIPLIER


# 全局配置实例（可被外部覆盖）
_reward_config = RewardThresholds()


def get_reward_config() -> RewardThresholds:
    """获取奖励配置，支持运行时覆盖"""
    return _reward_config


def update_reward_config(**kwargs) -> None:
    """运行时更新奖励阈值"""
    global _reward_config
    for key, value in kwargs.items():
        if hasattr(_reward_config, key):
            setattr(_reward_config, key, value)
        else:
            raise ValueError(f"Unknown reward config key: {key}")
```

**集成点：** `reward_engine.py` 和 `nectar_engine.py` 中的硬编码值替换为 `get_reward_config()`。

---

## P2-16: Nectar 二级货币

### 问题
Nectar 仅作为奖励，缺少二级货币机制（如积分、券）。

### 设计

**Nectar 二级货币架构 — `organs/D_Economy/organs/nectar_voucher.py` (NEW):**

```python
"""
NectarVoucher — Nectar 二级货币系统

Nectar 作为"能量积分"，可用于：
1. 直接兑换服务（主货币）
2. Voucher 化：锁定期权，换取优先权/折扣

Voucher 类型：
- TIME_VOUCHER: 时间优先权（高峰期优先调度）
- QUALITY_VOUCHER: 质量折扣（高质量任务折扣）
- EMERGENCY_VOUCHER: 紧急通道（绕过队列）
"""

from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from enum import StrEnum
import uuid

class VoucherType(StrEnum):
    TIME = "time"         # 时间优先权
    QUALITY = "quality"   # 质量折扣
    EMERGENCY = "emergency"  # 紧急通道


@dataclass
class NectarVoucher:
    """Nectar Voucher — 二级货币"""
    voucher_id: str
    voucher_type: VoucherType
    nectar_cost: float       # 消耗的 Nectar 数量
    issued_at: float
    expires_at: float | None  # None = 永不过期
    owner_node_id: str
    used: bool = False
    metadata: dict = field(default_factory=dict)


class NectarVoucherManager:
    """Nectar Voucher 管理器"""

    # 兑换比例
    TIME_VOUCHER_COST = 50.0     # 50 Nectar = 1 Time Voucher
    QUALITY_VOUCHER_COST = 100.0 # 100 Nectar = 1 Quality Voucher
    EMERGENCY_VOUCHER_COST = 200.0

    def __init__(self, ledger: "EnergyLedger"):
        self._ledger = ledger
        self._vouchers: dict[str, NectarVoucher] = {}

    def mint_voucher(
        self,
        node_id: str,
        voucher_type: VoucherType,
        nectar_amount: float,
    ) -> NectarVoucher | None:
        """将 Nectar 转换为 Voucher。

        Args:
            node_id: 节点ID
            voucher_type: Voucher 类型
            nectar_amount: 消耗的 Nectar 数量

        Returns:
            生成的 Voucher，Nectar 不足返回 None
        """
        # 验证 Nectar 余额
        balance = self._ledger.get_balance(node_id)
        if balance < nectar_amount:
            _log.warning("🚫 [Voucher] Node %s insufficient Nectar: %.2f < %.2f",
                        node_id, balance, nectar_amount)
            return None

        # 扣减 Nectar
        self._ledger.withdraw(node_id, nectar_amount, "VOUCHER_MINT")

        voucher = NectarVoucher(
            voucher_id=f"voucher-{uuid.uuid4().hex[:8]}",
            voucher_type=voucher_type,
            nectar_cost=nectar_amount,
            issued_at=datetime.now(UTC).timestamp(),
            expires_at=None,
            owner_node_id=node_id,
        )
        self._vouchers[voucher.voucher_id] = voucher

        _log.info("💎 [Voucher] Minted %s voucher %s for node %s (cost: %.2f)",
                  voucher_type.value, voucher.voucher_id, node_id, nectar_amount)
        return voucher

    def redeem_voucher(self, voucher_id: str) -> bool:
        """使用 Voucher（优先调度等）"""
        voucher = self._vouchers.get(voucher_id)
        if not voucher or voucher.used:
            return False

        if voucher.expires_at and datetime.now(UTC).timestamp() > voucher.expires_at:
            return False

        voucher.used = True
        _log.info("🎫 [Voucher] Redeemed %s", voucher_id)
        return True

    def get_node_vouchers(self, node_id: str) -> list[NectarVoucher]:
        """获取节点持有的未使用 Voucher"""
        return [v for v in self._vouchers.values()
                if v.owner_node_id == node_id and not v.used]
```

**与主经济系统集成：**
- Voucher 发行时从节点 Nectar 余额扣除
- Voucher 兑换时享受调度优先权（由 `ExecutionCoordinator` 检查）
- 不过期 Voucher 可累积，不影响主余额

---

## 实施优先级建议

| 优先级 | Items | 理由 |
|--------|-------|------|
| P2-8 | No-bid fallback | 直接影响任务完成率 |
| P2-11 | WHITELIST runtime | 安全关键 |
| P2-14 | Reward thresholds | 配置灵活性 |
| P2-1 | RCA knowledge base | 知识复用 |
| P2-7 | Bid validation | 拍卖安全 |
| P2-10 | Layer transition rules | 文档即实现 |
| P2-2 | Recovery SLO | 可观测性 |
| P2-12 | TL decision audit | 透明度 |
| P2-4 | Incremental index | 性能优化 |
| P2-16 | Nectar vouchers | 架构复杂，建议 V2 |
