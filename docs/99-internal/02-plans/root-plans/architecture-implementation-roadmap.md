---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# SharedBrain B-OS 架构实施路线图

## 概述

本文档为六大场景修复后的遗留架构项制定详细的实施规划。

### 遗留项全景

| 编号 | 领域 | 遗留项 | 复杂度 | 依赖关系 |
|------|------|--------|--------|---------|
| L1 | D-Memory | L2↔L3 共享提升 | 中 | 需要 P2P 节点发现 |
| L2 | D-Memory | L3↔L4 共识协议 (Raft) | 高 | 需要 L2 先完成 |
| L3 | D-Memory | L4↔L5 联邦协议 | 高 | 需要 L2 先完成 |
| L4 | D-Economy | RewardEngine 集成 reward_constants | 低 | 无依赖 |
| L5 | D-Economy | NectarEngine 集成 reward_constants | 低 | 无依赖 |
| L6 | D-Economy | NectarVoucher 调度兑现 | 中 | 需要 ExecutionCoordinator |
| L7 | D-Execution | no_bids → LocalPlanner fallback | 低 | 无依赖 |
| L8 | D-Execution | BidValidator → TaskAuctioneer 集成 | 低 | 无依赖 |

---

## L1: L2↔L3 共享提升 — `promote_to_shared()`

### 现状分析

- `CellCoordinator` 已存在（`organs/D_Memory/organs/cell_coordinator.py`）
- `memory_manager.py:585` 注释："The lower-layer memory store already enforces the canonical layer order"
- `L2_private` → `L3_shared` 需要权限校验 + 可见性判断

### 设计方案

**接口 — `CellCoordinator.promote_to_shared()`:**

```python
async def promote_to_shared(
    self,
    key: str,
    data: Any,
    role_id: str,
    confidence: float = 0.5,
) -> bool:
    """将 L2 私有数据提升到 L3 共享层。

    触发条件：
    - 调用方 AccessLevel.READ 且 role_id 匹配
    - 数据 visibility='shared' 且 confidence > 0.7

    冲突解决：Last-Write-Wins + vector clock
    """
    # 1. 权限校验
    if not self._can_share(key, role_id):
        _log.warning("[CellCoor] promote_to_shared denied: role=%s, key=%s", role_id, key)
        return False

    # 2. 置信度门槛
    if confidence < 0.7:
        _log.debug("[CellCoor] promote_to_shared: confidence %.2f < 0.7, skipping", confidence)
        return False

    # 3. 获取向量时钟用于冲突解决
    vector_clock = self._get_vector_clock(key)

    # 4. 写入 L3_shared
    try:
        with self._shared_pool.get() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO shared_memory
                (key, value, role_id, confidence, vector_clock, promoted_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (key, str(data), role_id, confidence, str(vector_clock), time.time()))
        _log.info("[CellCoor] Promoted L2→L3: key=%s, role=%s", key, role_id)
        return True
    except SQLiteError as e:
        _log.error("[CellCoor] promote_to_shared failed: %s", e)
        return False

def _can_share(self, key: str, role_id: str) -> bool:
    """检查是否有权限共享 — 查询 L2_private 元数据"""
    with self._private_pool.get() as conn:
        row = conn.execute(
            "SELECT visibility FROM private_memory WHERE key=?", (key,)
        ).fetchone()
        if not row:
            return False
        return row["visibility"] == "shared" or role_id in self._trusted_roles
```

**降级路径：** 如果 L3 写入失败，回退到 L2 保留。

### 实施检查点

1. [ ] `CellCoordinator` 添加 `promote_to_shared()` 方法
2. [ ] `can_share()` 权限校验
3. [ ] 置信度门槛判断（0.7）
4. [ ] Vector clock 冲突解决
5. [ ] 集成测试：L2 → L3 数据流转

---

## L2: L3↔L4 共识协议 (Raft)

### 现状分析

- `HoloMemoryState` 已有 `propose_snapshot()` / `vote_for_snapshot()` / `check_consensus()` 接口
- `ConsensusVote` 数据结构已定义
- 但实现是单节点版本，无真正的分布式共识

### 设计方案

**三阶段 Raft 实现：**

```
阶段1 — Leader Election
  - 节点启动时发起 election timeout (150-300ms random)
  - 获得多数票成为 Leader
  - 否则等待下一个 election timeout

阶段2 — Log Replication
  - Leader 接收写请求，附加到本地 log
  - 并行广播 AppendEntries 到所有 follower
  - 收到多数 follower 确认后 commit

阶段3 — Membership Changes
  - 新节点加入：先同步 log，追上后再参与投票
  - 节点离开：多数票计算时排除
```

**核心接口 — `HoloMemoryState` 增强:**

```python
class HoloMemoryState:
    def __init__(self, node_id: str, peers: list[str] = None):
        # 新增 Raft 状态
        self._raft_state = "follower"  # "leader" | "candidate" | "follower"
        self._current_term = 0
        self._voted_for: str | None = None
        self._peers = peers or []
        self._leader_id: str | None = None

    async def propose_write(self, key: str, value: Any) -> bool:
        """提议一个写操作 — 通过 Raft 协议"""
        if self._raft_state != "leader":
            # 重定向到 leader
            if self._leader_id:
                return await self._forward_to_leader(self._leader_id, key, value)
            return False

        # 1. 附加到本地 log
        entry = RaftLogEntry(term=self._current_term, key=key, value=value)
        self._log.append(entry)

        # 2. 并行广播 AppendEntries
        await self._broadcast_append_entries(entry)

        # 3. 等待多数确认
        acks = 1  # self
        for peer in self._peers:
            if await self._append_entries(peer, entry):
                acks += 1

        # 4. 多数确认后 apply
        if acks > (len(self._peers) + 1) // 2:
            self._apply_to_state_machine(entry)
            return True
        return False

    async def _append_entries(self, peer: str, entry: RaftLogEntry) -> bool:
        """发送 AppendEntries RPC 到 peer"""
        # timeout: 3 秒
        response = await self._p2p.send_and_wait(
            "raft_append_entries",
            {"term": self._current_term, "entry": entry},
            timeout=3.0,
        )
        return response.get("success", False)
```

**关键设计决策：**

| 决策 | 选项 | 选择 | 理由 |
|------|------|------|------|
| Log 存储 | 内存/磁盘 | 磁盘 | 持久化必要 |
| Snapshot | 全量/增量 | 全量 | 实现简单 |
| Membership | joint/单节点变更 | 单节点 | V1 先支持单节点变更 |
| Heartbeat | 固定interval | 150ms | 平衡响应和负载 |

### 实施检查点

1. [ ] 定义 `RaftLogEntry` 数据结构
2. [ ] 实现 Leader election (election timeout, vote request/grant)
3. [ ] 实现 Log replication (AppendEntries, commit)
4. [ ] 实现 Membership changes (单节点 join/leave)
5. [ ] 与 `HoloMemoryState` 现有 `propose_snapshot/vote/check_consensus` 集成
6. [ ] Raft 单元测试（3节点场景）

---

## L3: L4↔L5 联邦协议

### 现状分析

- `FamilyHiveNetwork` 已有成员注册、信任级别管理
- 但跨 Family 的知识共享无协议

### 设计方案

**联邦协议 — `FamilyHiveNetwork.propose_to_federation()`:**

```python
# FamilyHiveNetwork 新增方法

async def propose_to_federation(
    self,
    key: str,
    value: Any,
    family_id: str,
    nectar_cost: float = 0.0,
) -> bool:
    """将 L4 共识数据提议到 L5 跨家族联邦。

    触发条件：
    - 调用方 TrustLevel >= FAMILY
    - Nectar 授权足够支付联邦费用

    协议流程：
    1. 检查 Nectar 余额是否足够
    2. 生成联邦提案 (proposal_id)
    3. 广播到目标 family 所有成员
    4. 收集成员投票 (quorum)
    5. 达成共识后写入 L5_collective DHT
    """
    # 1. Nectar 授权检查
    if nectar_cost > 0:
        ledger = _get_ledger()
        if ledger and ledger.get_balance(self.node_id) < nectar_cost:
            _log.warning("[FamilyHive] Federation %s blocked: insufficient Nectar %.2f < %.2f",
                        key, ledger.get_balance(self.node_id), nectar_cost)
            return False

    # 2. 生成提案
    proposal_id = f"fed-{uuid.uuid4().hex[:8]}"
    proposal = FederationProposal(
        proposal_id=proposal_id,
        source_family=self.family_id,
        target_family=family_id,
        key=key,
        value=value,
        nectar_cost=nectar_cost,
        votes_needed=3,
        votes_collected=[],
        expires_at=time.time() + 300,  # 5分钟超时
    )

    # 3. 广播提案到目标 family
    await self._broadcast_proposal(proposal)

    # 4. 等待投票收集
    deadline = time.time() + 300  # 5分钟
    while time.time() < deadline:
        votes = proposal.votes_collected
        if len(votes) >= proposal.votes_needed:
            break
        await asyncio.sleep(1)

    # 5. 达成 quorum 后写入 L5 DHT
    if len(proposal.votes_collected) >= proposal.votes_needed:
        await self._write_to_collective_dht(proposal)
        _log.info("[FamilyHive] Federation达成: key=%s → family=%s", key, family_id)
        return True

    _log.warning("[FamilyHive] Federation超时: key=%s, votes=%d/%d",
                key, len(proposal.votes_collected), proposal.votes_needed)
    return False


@dataclass
class FederationProposal:
    proposal_id: str
    source_family: str
    target_family: str
    key: str
    value: Any
    nectar_cost: float
    votes_needed: int
    votes_collected: list[str]  # 投票的成员 node_id 列表
    expires_at: float
```

**联邦投票者选择策略：**

```python
def _select_voters(self, family_id: str, count: int) -> list[str]:
    """选择目标家族中最高信任级别的成员进行投票"""
    members = self.get_family_members(family_id)
    sorted_members = sorted(
        members,
        key=lambda m: TRUST_LEVEL_RANK[m.trust_level],
        reverse=True,
    )
    return [m.node_id for m in sorted_members[:count]]
```

### 实施检查点

1. [ ] `FamilyHiveNetwork` 添加 `propose_to_federation()`
2. [ ] 定义 `FederationProposal` 数据结构
3. [ ] 实现 `_broadcast_proposal()` via P2P
4. [ ] 实现 `_collect_votes()` 投票收集
5. [ ] 实现 `_write_to_collective_dht()` DHT 写入
6. [ ] Nectar 授权链：扣款 → 提案广播 → 投票 → 写入

---

## L4: RewardEngine 集成 reward_constants

### 现状分析

- `RewardEngine.process_experience()` 使用硬编码 `delta = 0.1 / -0.5`
- `reward_constants.py` 已创建，但未被 `reward_engine.py` 引用

### 实施方案

```python
# reward_engine.py 修改

from organs.D_Economy.organs.reward_constants import get_reward_config

def process_experience(self, exp: Experience):
    cfg = get_reward_config()

    is_success = "SUCCESS" in exp.result.upper()
    utility = 1.0 if is_success else 0.0

    # 使用配置的 delta，而非硬编码
    delta = cfg.reputation_delta_positive if is_success else cfg.reputation_delta_negative
    self._update_node_reputation(exp.id, delta)

    _log.info("  💸 效用: %s, 信誉修正: %s (config-based)", utility, delta)
    return utility
```

**reward_constants.py 需新增字段：**

```python
@dataclass
class RewardThresholds:
    # ... 现有字段 ...
    reputation_delta_positive: float = 0.1   # 成功时声誉增加
    reputation_delta_negative: float = -0.5    # 失败时声誉减少
```

---

## L5: NectarEngine 集成 reward_constants

### 现状分析

- `NectarEngine.calculate_nectar()` 有硬编码的阈值 `quality < 0.3` 和 `budget×2`
- `reward_constants` 可提供 `min_quality=0.5`，但 Nectar 引擎使用 `0.3`

### 实施方案

```python
# nectar_engine.py

from organs.D_Economy.organs.reward_constants import get_reward_config

def calculate_nectar(self, task_result: TaskResult) -> float:
    cfg = get_reward_config()

    quality = task_result.quality_score

    # 使用配置的最低质量阈值
    if quality < cfg.min_quality:
        _log.debug("[Nectar] quality %.2f < min %.2f, zero reward",
                   quality, cfg.min_quality)
        return 0.0

    # Conservation constraint
    if task_result.eu_consumed > task_result.eu_budget * 2:
        return 0.0
```

---

## L6: NectarVoucher 调度兑现

### 现状分析

- `NectarVoucherManager` 已实现 mint/redeem
- 但 `ExecutionCoordinator` 不知道 voucher 的存在

### 实施方案

**`ExecutionCoordinator.on_auction_result()` 增强：**

```python
async def on_auction_result(self, result: dict) -> None:
    # 已有 no_bids fallback
    if result.get("status") == "no_bids":
        # 降级到本地规划器
        local_plan = await LocalPlanner.plan(result["task_id"])
        # ...

    # [L6] 检查是否有 TIME/EMERGENCY voucher 加速
    node_id = result.get("winner_node")
    if node_id:
        voucher_mgr = get_voucher_manager()
        vouchers = voucher_mgr.get_node_vouchers(node_id)

        # 优先调度有 EMERGENCY voucher 的任务
        emergency = [v for v in vouchers if v.voucher_type == VoucherType.EMERGENCY]
        if emergency:
            self._schedule_with_priority(result["task_id"], priority="emergency")
            voucher_mgr.redeem_voucher(emergency[0].voucher_id)

        # TIME voucher 可用于高峰期插队
        time_vouchers = [v for v in vouchers if v.voucher_type == VoucherType.TIME]
        if time_vouchers and self._is_peak_hours():
            self._schedule_with_priority(result["task_id"], priority="high")
            voucher_mgr.redeem_voucher(time_vouchers[0].voucher_id)
```

**凭证注册到调度器：**

```python
# ExecutionCoordinator.__init__
self._voucher_manager = NectarVoucherManager(ledger=_get_ledger())

# 每个任务完成后通知 voucher manager
async def _notify_task_complete(self, task_id: str, node_id: str, quality: float):
    # QUALITY voucher 可在高质量任务后 mint
    if quality >= get_reward_config().high_quality:
        self._voucher_manager.mint_voucher(
            node_id,
            VoucherType.QUALITY,
        )
```

---

## L7: no_bids → LocalPlanner Fallback

### 现状分析

- `TaskAuctioneer.run_auction()` 返回 `{"status": "no_bids", ...}`
- `ExecutionCoordinator` 需要处理这个信号

### 实施方案

已有 `LocalPlanner` 存在（`organs/D_Execution/organs/local_planner.py`），只需在 `ExecutionCoordinator` 中连接：

```python
# execution_coordinator.py 新增

async def handle_auction_no_bids(self, task_id: str, auction_result: dict) -> None:
    """处理拍卖失败，启动本地 fallback"""
    _log.warning("🏠 [Coordinator] Auction failed for task %s, using LocalPlanner", task_id)

    # 调用本地规划器
    local_plan = await LocalPlanner.plan(task_id)

    if local_plan and local_plan.get("fallback_used"):
        _log.info("📋 [Coordinator] LocalPlanner produced %d steps", len(local_plan.get("steps", [])))

    # 执行本地计划（零 EU 预算）
    for step in local_plan.get("steps", []):
        await self._execute_step_local(step)
```

---

## L8: BidValidator → TaskAuctioneer 集成

### 现状分析

- `BidValidator` 已实现
- `TaskAuctioneer.submit_bid()` 需要调用验证

### 实施方案

```python
# auctioneer.py — submit_bid()

def submit_bid(self, task_id: str, bid_data: dict) -> None:
    if task_id not in self._active_auctions:
        return

    # [L8] 投标安全验证
    budget = self._price_ceilings.get(task_id, 1000.0)
    validator = BidValidator()
    result = validator.validate_bid(bid_data, budget)

    if not result.is_valid:
        _log.warning("🚫 [Auctioneer] Rejected suspicious bid: %s — reasons: %s",
                    bid_data.get("node_id"), result.reasons)
        self._add_audit("suspicious_bid", {
            "task_id": task_id,
            "node_id": bid_data.get("node_id"),
            "risk_score": result.risk_score,
            "risk_level": result.risk_level,
            "reasons": result.reasons,
        })
        return  # 丢弃高风险投标

    # ... 原有价格天花板检查和入队逻辑
```

---

## 实施优先级与依赖

```
L1 (L2↔L3)  ──────────────────────────┐
L7 (no_bids fallback) ────────────────┤
L8 (BidValidator 集成) ──────────────┼── 这组可并行
L4 (RewardEngine 常量) ───────────────┤
L5 (NectarEngine 常量) ───────────────┘
        │
        ▼
L2 (Raft 共识) ─────────────────────────┐
L3 (联邦协议) ──────────────────────────┼── L2 先完成
L6 (Voucher 调度兑现) ──────────────────┘
```

**时间线建议：**

| 阶段 | 任务 | 工期 | 依赖 |
|------|------|------|------|
| **S1** | L1, L7, L8, L4, L5 | 1-2周 | 无相互依赖 |
| **S2** | L2 Raft 实现 | 3-4周 | L1 完成 |
| **S3** | L3 联邦协议 | 2-3周 | L2 完成 |
| **S4** | L6 Voucher 调度 | 1-2周 | L2/L3 完成 |

---

## 验证方案

每个遗留项完成后，执行对应的验证脚本：

```bash
# L1: L2↔L3 共享提升
pytest tests/integration/test_cell_coordinator.py -v

# L2: Raft 共识
pytest tests/integration/test_raft_consensus.py -v  # 需3节点

# L3: 联邦协议
pytest tests/integration/test_federation.py -v  # 需2 family

# L4/L5: 常量集成
pytest tests/unit/organs/D-Economy/ -v

# L6: Voucher 调度
python docs/archive/legacy_20260428/demos/scenarios/scenario_d_omega_auction.py

# L7: no_bids fallback
python docs/archive/legacy_20260428/demos/scenarios/scenario_e_local_fallback.py

# L8: BidValidator 集成
pytest tests/unit/organs/D-Execution/test_bid_validator.py -v
```
