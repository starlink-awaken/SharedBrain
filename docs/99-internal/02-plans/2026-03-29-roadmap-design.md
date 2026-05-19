---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# SharedBrain B-OS 下阶段路线图设计

**版本:** 1.0
**日期:** 2026-03-29
**状态:** Draft
**Owner:** @Prime

---

## 1. 概述

本设计规划 SharedBrain B-OS 未来1-6个月的发展路径，平衡近期稳定性和中期创新。

### 1.1 战略方向

| 阶段 | 时间 | 核心主题 | 资源分配 |
|------|------|----------|----------|
| 近期 | 1-2个月 | 稳定性 + 文档 + 可扩展性 | 60% |
| 中期 | 3-6个月 | 自进化 + 联邦生态 | 40% |

### 1.2 成功标准

**近期(P0):**
- [ ] 测试覆盖率提升至 85%+
- [ ] 核心API文档完整度 90%+
- [ ] 剩余 TD-0xx 技术债务 < 5 项

**中期(P1):**
- [ ] Self-Evolution Loop 原型可用
- [ ] FamilyHiveNetwork 跨节点通信验证
- [ ] Collective Mind 概念验证完成

---

## 2. 近期计划 (1-2个月)

### 2.1 稳定性 (Stability)

**目标:** 消除阻塞性缺陷，建立可靠的测试基础

#### 当前问题
- 48 个 skipped tests (环境限制)
- 3 个 pre-existing test failures
- D-Extension Phase 3 未完成

#### 实施方案

| 任务 | 优先级 | 预期工时 |
|------|--------|----------|
| 修复 test_config_dir_check_fail_when_missing | P1 | 2h |
| D-Extension Phase 3 核心接口实现 | P1 | 2-3天 |
| 建立 CI/CD 自动化回归测试 | P2 | 3天 |
| 性能基准测试套件 | P2 | 2天 |

#### 关键指标
- `passed / (passed + failed)` >= 99%
- Skipped tests 中环境限制类 <= 15

### 2.2 文档 (Documentation)

**目标:** 完善 API 文档，建立可维护的文档体系

#### 当前问题
- docs/archive/root_cleanup_20260428/SOUL.md, AGENTS.md 部分过时
- API 文档与实现不同步
- 缺少架构决策记录 (ADR)

#### 实施方案

| 任务 | 优先级 | 预期工时 |
|------|--------|----------|
| 更新 docs/archive/root_cleanup_20260428/SOUL.md governance axioms | P1 | 1天 |
| 更新 AGENTS.md 角色定义 | P1 | 1天 |
| 建立 docs/adr/ 目录，记录关键决策 | P2 | 持续 |
| API 文档自动生成脚本 | P2 | 2天 |

#### 文档结构
```
docs/
├── adr/                    # Architecture Decision Records
│   ├── 0001-context-broker-pattern.md
│   └── ...
├── api/                    # API references
│   └── *.md
└── guides/                 # How-to guides
    └── *.md
```

### 2.3 可扩展性 (Extensibility)

**目标:** 为 v11 自进化和联邦生态预留架构空间

#### 当前问题
- Z-Microkernel 扩展点不清晰
- 跨 organ 通信耦合紧密
- 状态管理接口分散

#### 实施方案

| 任务 | 优先级 | 预期工时 |
|------|--------|----------|
| 重构 Z-Microkernel 插件接口 | P1 | 2天 |
| 抽象 StateMgmt 为可插拔后端 | P1 | 1天 |
| 定义 EvolutionHook 接口 | P2 | 2天 |
| 定义 FederationProtocol 接口 | P2 | 2天 |

#### 目标架构

```python
# 可插拔状态管理
class IStateBackend(Protocol):
    async def get(key: str) -> State | None
    async def set(key: str, state: State) -> None
    async def watch(keys: list[str]) -> AsyncIterator[StateChange]

# 可插拔进化引擎
class IEvolutionEngine(Protocol):
    async def ingest_outcome(outcome: Outcome) -> None
    async def propose_improvement() -> Improvement | None
    async def apply(improvement: Improvement) -> bool

# 联邦协议接口
class IFederationProtocol(Protocol):
    async def broadcast(event: FederationEvent) -> None
    async def receive() -> AsyncIterator[FederationEvent]
    async def reconcile(state: State) -> State
```

---

## 3. 中期计划 (3-6个月)

### 3.1 自进化引擎 (Self-Evolution)

**目标:** 构建能从反馈中自主学习和改进的闭环系统

#### 概念验证
```
反馈 → 分析 → 改进提案 → 评估 → 应用/拒绝
```

#### 核心组件

| 组件 | 职责 | 实现位置 |
|------|------|----------|
| OutcomeCollector | 收集执行结果和用户反馈 | D-Monitoring |
| EvolutionAnalyzer | 分析模式，提出改进建议 | D-Genesis |
| ImprovementProposal | 生成具体的代码/配置改进 | D-Genesis |
| SafetyGuard | 评估风险，防止有害改进 | D-Immunity |

#### 数据流
1. Agent 执行动作 → 结果记录到 OutcomeCollector
2. OutcomeCollector 定期触发 EvolutionAnalyzer
3. EvolutionAnalyzer 生成改进提案 (ImprovementProposal)
4. SafetyGuard 评估风险等级
5. 低风险改进自动应用，高风险提交人工审批

#### Q2 Milestones
- [ ] OutcomeCollector 原型 (Week 1-2)
- [ ] 基础模式识别 (Week 3-4)
- [ ] SafetyGuard 实现 (Week 5-6)
- [ ] E2E 反馈循环验证 (Week 7-8)

### 3.2 联邦生态 (Federation Ecosystem)

**目标:** 实现跨节点的知识共享和集体推理

#### 3.2.1 FamilyHiveNetwork

**概念:** 一组信任节点共享记忆和上下文

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Node A    │◄───►│   Node B    │◄───►│   Node C    │
│  (Primary)  │     │ (Secondary) │     │ (Secondary) │
└──────┬──────┘     └──────┬──────┘     └──────┬──────┘
       │                   │                   │
       └───────────────────┼───────────────────┘
                           │
                    Shared Memory Bus
```

#### 3.2.2 Collective Mind

**概念:** 跨实例的推理聚合

- 每个节点贡献部分推理结果
- 通过 gossip 协议同步推理状态
- 共识机制确保一致性

#### Q3 Milestones
- [ ] FamilyHiveNetwork P2P 通信 (Week 1-3)
- [ ] 共享记忆同步协议 (Week 4-6)
- [ ] Collective Mind 概念验证 (Week 7-9)
- [ ] Digital Legacy 身份继承 (Week 10-12)

---

## 4. 风险与依赖

### 4.1 近期风险

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| D-Extension 依赖缺失 | 可能阻塞其他模块 | 优先实现核心接口，mock 细节 |
| 文档与代码同步 | 维护负担增加 | 引入 docstring 自动提取 |

### 4.2 中期风险

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| 自进化可能产生有害行为 | 安全风险 | SafetyGuard 作为强制网关 |
| 联邦网络延迟 | 体验降级 | 优先本地缓存，降级策略 |

---

## 5. 资源估算

| 阶段 | 人力 | 基础设施 |
|------|------|----------|
| 近期 | 2-3 人力/月 | CI/CD, Test infra |
| 中期 | 3-4 人力/月 | P2P 测试网络 |

---

## 6. 下一步行动

1. **本周:** 评审并批准本设计
2. **Week 1:** 开始 D-Extension Phase 3 核心实现
3. **Week 2:** 建立 ADR 目录，记录架构决策
4. **Week 4:** 近期里程碑检查点

---

**批准签名:** _________________ **日期:** ___________
