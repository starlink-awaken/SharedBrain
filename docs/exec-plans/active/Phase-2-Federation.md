---
Type: ExecutionPlan
Status: IN_PROGRESS
Phase: 2
Milestones: M4, M5
Owner: '@Forge'
Reviewers: '@Prime, @Nyx, @Guardian'
Created: 2026-03-07
Version: 1.0.0
Summary: Phase 2 分布式联邦 + 插件生态 — 多节点P2P协作与可扩展插件平台 (2026 Q3)
---

# Phase 2: 分布式联邦与插件生态 (Federation & Plugin Ecosystem)

> **时间窗口**: 2026-07-01 → 2026-09-30 (Q3)  
> **北极星指标**: *「两台机器上的 B-OS 节点可以协作完成一个任务，并支持第三方插件扩展」*  
> **Epoch 目标**: 单机 → 联邦协作 + 开放平台

---

## 阶段概述

Phase 2 包含两个并行推进的里程碑：

```
Week 1-8:  M4 P2P联邦          ████████████████░░░
Week 3-8:  M5 插件生态          ░░░░████████████░░░
                                 ↑
                        M5 依赖 M4 节点身份基础
```

**关键原则**：
- M4 Synapse Link 协议是 M5 插件沙箱的基础（节点身份/认证体系共用）
- WS-I/WS-J (M4) 先行 2 周，WS-K/WS-L (M5) 随后并行
- 联邦优先最终一致性（AP），不追求强一致性

---

## 委员会分工

| 角色 | M4 职责 | M5 职责 |
|------|---------|---------|
| @Prime (CTO) | Synapse Link 协议设计审查、CRDT 策略决策 | 插件沙箱安全模型、进程隔离方案 |
| @Nyx (CPO) | `bos federation` CLI UX 设计 | `bos plugin` CLI UX + 插件市场 IA |
| @Omega (CGO) | 联邦 EU 结算合规性 | 插件许可证合规 (MIT/Apache) |
| @Guardian (QA) | 分区容错测试 + 节点故障演练 | 插件安全审计标准 + 沙箱逃逸测试 |
| @Forge (Lead) | Workstream I/J 协调 | Workstream K/L 协调 |

---

## 任务分解 — M4: 多节点 P2P 联邦

> **启动条件**: Phase 1 Gate Review 通过 (✅ 已通过)

### Workstream I: Synapse Link 协议 (立即启动)

| # | 任务 | 路径 | 优先级 | 验收标准 |
|---|------|------|--------|---------|
| I1 | 节点身份与密钥对生成 | `organs/D-Gateway/organs/node_identity.py` | P0 | 每节点唯一 node_id (UUID) + Ed25519 密钥对，持久化到 `config/node_identity.json` |
| I2 | Synapse Link 握手协议 | `organs/D-Gateway/organs/synapse_link.py` | P0 | 双向握手完成 < 500ms，验证 SOVEREIGN_KEY 匹配 |
| I3 | 节点心跳机制 | `organs/D-Gateway/organs/synapse_link.py` | P0 | 30s 心跳，3 次失败标记节点离线 |
| I4 | `config/federation.yaml` 静态节点注册 | `config/federation.yaml` | P1 | 支持多节点配置，含 host/port/public_key |
| I5 | `bos federation status` CLI | `bin/bos_cli/federation.py` | P0 | 显示所有已知节点及在线状态 |
| I6 | Synapse Link 单元测试 | `tests/unit/test_synapse_link.py` | P0 | ≥ 15 tests 覆盖握手/心跳/离线检测 |

**Agent**: @Forge-I (Engineer)  
**并行度**: 可与 WS-J 部分并行 (I1-I4 先行，J1-J4 依赖 I1)

### Workstream J: 跨节点路由与联邦记忆 (WS-I I1完成后启动)

| # | 任务 | 路径 | 优先级 | 验收标准 |
|---|------|------|--------|---------|
| J1 | BOS-URI 扩展 (含 node-id) | `nucleus/interfaces/bos_uri.py` | P0 | `bos://node-id/domain/resource` 正确解析 |
| J2 | FederationRouter 路由决策 | `organs/D-Gateway/organs/federation_router.py` | P0 | 本地节点优先，远端节点 fallback，延迟 < 500ms |
| J3 | HoloMemory 跨节点增量同步 | `organs/D-Gateway/organs/memory_sync.py` | P1 | 增量 diff 同步，冲突时 last-write-wins |
| J4 | 联邦 EU 结算 | `organs/D-Economy/organs/federation_ledger.py` | P1 | 跨节点任务自动记账，发起节点→执行节点转账 |
| J5 | `bos federation connect/disconnect` | `bin/bos_cli/federation.py` | P1 | 动态添加/移除联邦节点 |
| J6 | 跨节点路由单元测试 | `tests/unit/test_federation_router.py` | P0 | ≥ 15 tests 覆盖本地路由/远端路由/离线降级 |

**Agent**: @Forge-J (Engineer)

---

## 任务分解 — M5: 插件生态

> **启动条件**: Phase 1 Gate Review 通过 (✅) + WS-I I1 完成（节点身份）

### Workstream K: 插件标准与CLI (WS-I部分完成后启动)

| # | 任务 | 路径 | 优先级 | 验收标准 |
|---|------|------|--------|---------|
| K1 | Synapse 插件接口契约 | `nucleus/Z-Core/L2-Law/plugin-spec.md` + `nucleus/interfaces/plugin_interface.py` | P0 | 定义 `SynapsePlugin` ABC：init/execute/cleanup/metadata |
| K2 | 插件加载器 | `nucleus/interfaces/plugin_loader.py` | P0 | 从 `~/.sharedbrain/plugins/` 动态加载，热插拔支持 |
| K3 | 进程级插件沙箱 | `nucleus/interfaces/plugin_sandbox.py` | P0 | subprocess 隔离，EU 消耗上限，超时强制终止 |
| K4 | `bos plugin install/list/remove` | `bin/bos_cli/plugin.py` | P0 | 从本地路径或 URL 安装插件，30s 内完成 |
| K5 | 插件元数据规范 | `nucleus/interfaces/plugin_interface.py` | P1 | name/version/author/capabilities/eu_cost_per_call |
| K6 | 插件 CLI 单元测试 | `tests/unit/test_plugin_system.py` | P0 | ≥ 15 tests 覆盖加载/沙箱/CLI |

**Agent**: @Forge-K (Engineer)

### Workstream L: 角色规范与内置角色 (可与K并行)

| # | 任务 | 路径 | 优先级 | 验收标准 |
|---|------|------|--------|---------|
| L1 | Agent 角色描述规范 | `nucleus/Z-Core/L2-Law/agent-role-spec.md` | P0 | 定义 Markdown 格式规范：name/specialty/deliverables/success_criteria/personality |
| L2 | 角色库发现机制 | `nucleus/interfaces/role_registry.py` | P0 | `~/.sharedbrain/roles/` + `roles/` 双目录扫描，运行时动态加载 |
| L3 | 工程师角色 | `roles/engineer.md` | P0 | 符合 L1 规范，含代码实现/测试/重构能力描述 |
| L4 | 产品经理角色 | `roles/product_manager.md` | P0 | 含需求分析/路线图/用户故事能力描述 |
| L5 | 研究员角色 | `roles/researcher.md` | P1 | 含文献检索/信息综合/报告生成能力描述 |
| L6 | `bos roles list/info` CLI | `bin/bos_cli/roles.py` | P1 | 显示所有可用角色及其能力描述 |
| L7 | 角色系统单元测试 | `tests/unit/test_role_registry.py` | P0 | ≥ 12 tests 覆盖发现/加载/验证 |

**Agent**: @Forge-L (Engineer)

---

## 并行执行矩阵

```
        Week 1    Week 2    Week 3    Week 4    Week 5    Week 6    Week 7    Week 8
WS-I   [████████████████]
WS-J   [░░████████████████████████]  (依赖 I1)
WS-K   [░░░░████████████████████]    (依赖 Phase 1)
WS-L   [████████████████████████]    (独立，可立即启动)
                              │  Phase 2 Gate Review
                              ▼
                           RETRO ────→ Phase 3 KICKOFF
```

**最大并行度**: 4 Workstreams  
**关键路径**: WS-I I1 → WS-J → Phase 2 Gate

---

## 进度追踪

| Workstream | 状态 | 已完成 | 总任务 | 阻塞项 |
|-----------|------|--------|--------|--------|
| I: Synapse Link | 🔵 IN_PROGRESS | — | 6 | 无 |
| J: 跨节点路由 | 🔵 IN_PROGRESS | — | 6 | 无 |
| K: 插件标准+CLI | 🔵 IN_PROGRESS | — | 6 | 无 |
| L: 角色规范+内置角色 | 🔵 IN_PROGRESS | — | 7 | 无 |

---

## 决策日志

| 日期 | 决策 | 决策人 | 理由 |
|------|------|--------|------|
| 2026-03-07 | 联邦优先 AP（最终一致性）| @Prime | 分区容错优先于强一致，符合 CAP 定理实际选择 |
| 2026-03-07 | 插件沙箱用进程级隔离 | @Guardian | 容器级复杂度高，进程级够用且快速可迭代 |
| 2026-03-07 | WS-I/J/K/L 四路并行 | @Forge | L 完全独立，K 依赖 Phase 1 已满足 |
| 2026-03-07 | 角色规范采用 Markdown 文件格式 | @Nyx | Agency-agents 模式验证可行，Git 可版本化 |

---

## Phase 2 质量门禁检查清单

```
Phase 2 Gate Review:
  □ bos federation status 显示节点在线/离线状态
  □ 2节点握手延迟 < 500ms (本地测试)
  □ bos plugin install/list/remove 正常工作
  □ 3 个内置角色 (工程师/PM/研究员) 通过规范验证
  □ 所有新代码测试覆盖率 > 80%
  □ 新增文件无 ruff 错误
  □ 总测试数 > 4350
```

---

## 阶段复盘 (Phase Retrospective)

*待 Phase 2 完成后填写*

### What Went Well
> —

### What Needs Improvement
> —

### Learnings → Principles
> —

### Tech Debt 新增项
> —

### Phase 3 校准建议
> —
