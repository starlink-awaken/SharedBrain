---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
A-1:
- "\u63CF\u8FF0\u9700\u8981\u8DDF\u8FDB\u7684\u4E8B\u9879"
B-1: "Worker-B \u9047\u5230\u6280\u672F\u96BE\u9898 (\u4EFB\u52A1 X)"
B-2:
- "\u63CF\u8FF0\u5176\u4ED6\u963B\u585E\u9879"
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# Sprint 检查清单模板 (Sprint Checklist Template)

> **Status**: Template
> **Version**: 1.0
> **Created**: 2026-02-13
> **Created By**: @Worker-VSCode
> **Authority**: Phase 0-B Sprint 协调需求
> **用途**: 为协调者 (如 @Worker-Kiro) 提供标准化的 Sprint 检查工具

---

## 使用说明

本模板用于 Sprint 协调任务，确保多 Worker 并行工作时保持同步和质量。协调者应在 **中期** 和 **完成前** 两个关键节点执行检查。

**适用场景**:

- 3+ Worker 并行执行任务包
- Sprint 周期 ≥ 2 天
- 任务间存在依赖关系

**命名规范**: `Sprint_{Sprint名称}_Checklist_{日期}.md`

---

## Sprint 基本信息

| 字段         | 值                              |
| :----------- | :------------------------------ |
| Sprint 名称  | Phase X-Y Sprint / [自定义名称] |
| 协调者       | @Worker-XXX                     |
| 开始日期     | YYYY-MM-DD                      |
| 目标完成日期 | YYYY-MM-DD                      |
| 参与 Worker  | 列出所有参与者                  |
| 任务总数     | N 个任务                        |

---

## 📋 中期检查 (Mid-Sprint Checkpoint)

> **触发条件**: Sprint 进度 ≥ 50% 或时间过半
> **执行者**: 协调者
> **目标**: 发现阻塞项、调整资源、保持节奏

### 进度检查

| Worker    | 分配任务数 | 已完成 | 进行中 | 待开始 | 进度 % | 状态        |
| :-------- | :--------: | :----: | :----: | :----: | :----: | :---------- |
| @Worker-A |     3      |   1    |   1    |   1    |  33%   | 🟢 正常     |
| @Worker-B |     2      |   0    |   1    |   1    |   0%   | 🟡 延迟     |
| @Worker-C |     1      |   1    |   0    |   0    |  100%  | 🟢 提前完成 |

**状态图例**:

- 🟢 正常: 进度符合预期
- 🟡 延迟: 进度低于预期但可恢复
- 🔴 阻塞: 存在阻塞项需立即处理

### 阻塞项识别

- [ ] **B-1**: Worker-B 遇到技术难题 (任务 X)
  - **影响**: 可能延迟 Worker-C 的后续任务
  - **应对**: 分配 Worker-A 支援 / 降低任务范围
  - **责任人**: @Worker-XXX
  - **预计解决**: YYYY-MM-DD

- [ ] **B-2**: [描述其他阻塞项]

### 依赖关系检查

| 任务 A | 依赖任务 B | 任务 B 状态 | 风险     | 应对措施               |
| :----- | :--------- | :---------- | :------- | :--------------------- |
| Task-5 | Task-2     | 🟢 已完成   | 无       | —                      |
| Task-6 | Task-3     | 🟡 进行中   | 可能延迟 | 提醒 Worker-B 优先完成 |

### 质量抽查

- [ ] 已完成任务的交付文件是否符合标准
- [ ] 代码/文档风格是否一致
- [ ] 文件命名是否符合 `DocumentStandard.md`

### 沟通检查

- [ ] Bulletin 消息是否及时发布 (PICKUP/PROGRESS)
- [ ] Inbox 消息是否有回复
- [ ] Worker 是否理解任务需求 (必要时澄清)

### 中期调整决策

- [ ] **调整 1**: [描述调整内容]
  - **原因**: [为什么需要调整]
  - **影响**: [对其他任务的影响]
  - **通知**: [需要通知哪些 Worker]

---

## ✅ 完成检查 (Sprint Completion Checklist)

> **触发条件**: 所有任务标记为"已完成"
> **执行者**: 协调者
> **目标**: 确保所有交付物符合标准、无遗漏、可验收

### 1. 交付物完整性检查

- [ ] **所有任务的 DELIVERY 文件已产出** (`Memories/Feedback/`)
- [ ] **Bulletin 已发布 TASK_COMPLETE 消息** (每个任务一条)
- [ ] **GLOBAL_TODO 已更新** (任务状态 → ✅ 完成)
- [ ] **pre_genesis_state.md 已更新** (如涉及系统状态变更)
- [ ] **Worker PROFILE 工作记录已更新** (每位参与者)

### 2. 文件标准合规检查

- [ ] **文件命名**: 符合 `Standards/DocumentStandard.md` 规范
- [ ] **元数据头**: Status / Version / Created / Created By 完整
- [ ] **目录索引**: README 或 INDEX 已更新 (如新增文件)
- [ ] **资产注册**: `Systems/AssetRegistry.md` 已登记 (如创建新资产)

### 3. 影响传播检查

> 参考 `Protocols/C-Hive.md` §4 影响传播机制

- [ ] **标准文件变更**: 是否需要更新 `Standards/README.md`
- [ ] **协议文件变更**: 是否需要更新 `Protocols/README.md`
- [ ] **系统文件变更**: 是否需要更新 `Systems/README.md`
- [ ] **跨文件引用**: 其他文件是否需要同步更新
- [ ] **系统版本号**: 是否需要递增 `SYSTEM_VERSION` (参考 `SystemLayering.md` §3)

### 4. 质量验收检查

- [ ] **内容质量**: 文档清晰、逻辑连贯、无明显错误
- [ ] **一致性**: 与现有标准/协议不冲突
- [ ] **可执行性**: 流程/指南是否可操作 (如适用)
- [ ] **运营保障**: 新增标准是否包含 GovernanceOps §1 必答 7 项

### 5. 验收标准 (Acceptance Criteria)

**必须满足** (MUST):

- [ ] 所有分配任务 100% 完成
- [ ] 所有 DELIVERY 文件已产出并符合格式
- [ ] GLOBAL_TODO / Bulletin / pre_genesis_state 三处状态一致
- [ ] 无遗留阻塞项 (如有遗留，需记录为新 TODO)

**应当满足** (SHOULD):

- [ ] 交付时间在计划范围内 (±20%)
- [ ] 质量抽查无重大问题 (允许小修正)
- [ ] Worker 反馈积极 (从 DELIVERY 文件判断)

**建议满足** (NICE TO HAVE):

- [ ] 提前完成或节约资源
- [ ] 产出额外价值 (如发现系统改进点)

---

## 📊 Sprint 回顾 (Retrospective Summary)

> 完成后填写，归档备查

### 成功指标

| 指标          | 目标 | 实际 | 达成率 |
| :------------ | :--: | :--: | :----: |
| 任务完成数    |  N   |  M   | M/N %  |
| 按时完成率    | 100% |  X%  |   —    |
| 质量合格率    | 100% |  Y%  |   —    |
| Worker 参与率 | 100% |  Z%  |   —    |

### 经验教训

**做得好的地方** (Keep):

1. [总结成功经验]
2. [值得延续的做法]

**可以改进的地方** (Improve):

1. [识别的问题]
2. [改进建议]

**学到的经验** (Learn):

1. [新发现的模式]
2. [值得记录到 Memories/Learnings/ 的知识]

### 后续行动项

- [ ] **A-1**: [描述需要跟进的事项]
  - **责任人**: @Worker-XXX
  - **优先级**: P0/P1/P2
  - **记录位置**: GLOBAL_TODO / DEFERRED_TODO

---

## 🔧 工具与资源

**相关文档**:

- `Standards/SoulInterface.md` §10 — 任务生命周期协议
- `Protocols/C-Hive.md` §4 — 影响传播机制
- `Standards/GovernanceOps.md` §1 — 运营保障清单
- `Standards/DocumentStandard.md` — 文档标准
- `Agents/Implementation/Active/GLOBAL_TODO.md` — 全局任务追踪

**检查清单快捷链接**:

- Bulletin 最新消息: `Hive/Bulletin.md`
- Worker 状态总览: `GLOBAL_TODO.md` §Worker 状态总览
- 系统状态快照: `Memories/STATE/pre_genesis_state.md`

---

_"好的协调不是控制，而是让每个人都清楚全局，自主同步。"_
