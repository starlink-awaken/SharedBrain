# 📜 RFC: Agent Discussion Governance Framework
**Status**: RATIFIED (Enacted → Archived)
**Date**: 2026-02-11
**Topic**: Establishing Clear Boundaries Between Active, Draft, and Archived Discussions
**Author**: @Keeper (Proposed)

> ⚠️ **ARCHIVE NOTE (2026-02-12)**: 本 RFC 已批准并实施。后续迭代已对部分目录结构进行调整：
> - `Agents/Committee/RFC_Feedback/` → 已重构为 `Agents/Committee/Active/` + `Archive/`（按 RFC 分组），详见 `RFC_Committee_Structure_Standardization_20260212`
> - `Agents/Broadcast/` + `Agents/Notification/` → 已迁移至 `Hive/`（C-Hive 协议），详见 `Protocols/C-Hive.md`
> - 以下正文保留原始提案内容，供历史追溯。

---

## 1. 问题陈述 (Problem Statement)

### 1.1 当前混乱状态

| 类型 | 状态 | 文件位置 | 问题 |
|:---|:---|:---|:---|
| **已生效 (ACTIVE)** | Constitution | `Constitution/` | ✅ 清晰 |
| **待审议 (DRAFT)** | Amendments 草案 | `Constitution/Drafts/` | ✅ 清晰 |
| **讨论中 (RFC)** | Board/Committee RFC | `Context/` | ❌ 混乱 |
| **Board 决议** | 未正式纳入 | `Report/` | ❌ 与 RFC 混在一起 |
| **临时讨论** | 委员会意见 | 散落 | ❌ 无归属 |

### 1.2 核心问题

1. **层级模糊**: Board 决议和 RFC 反馈混在一起
2. **状态不明**: 哪些是"最终决定"？哪些是"讨论中"？
3. **归属混乱**: 委员会意见散落在多个文件中
4. **引用困难**: 无法快速追溯决策历史

---

## 2. 建议方案: Agent Discussion Governance Framework

### 2.1 分类体系

```
SharedBrain 文档分类
│
├── 📁 Constitution/              ← 已生效 (ACTIVE)
│   ├── Charter.md              ← 宪法主干
│   ├── Amendments.md           ← 修订历史
│   └── Drafts/                ← 待审议
│       ├── PROCESS.md         ← 流程定义
│       ├── Amendment_XX_*.md  ← 待审议修正案
│       └── Archive/            ← 已废弃/已合并
│
├── 📁 Context/                 ← 战略上下文 (DRAFT)
│   ├── VISION.md              ← 愿景 (当前: Draft)
│   ├── MAP.md                 ← 认知架构 (当前: Draft)
│   └── RFC_*/                 ← RFC 讨论区
│       ├── RFC_VISION_Enhancement/
│       ├── RFC_Board_Vision_Feedback/
│       └── Active/             ← 正在进行中的 RFC
│
├── 📁 Report/                   ← Board 决议 (半正式)
│   ├── Board_Meeting_*.md     ← Board 会议记录
│   └── RFC_Synthesis.md        ← RFC 综合分析
│
└── 📁 Agents/                   ← Agent 协作区 (NEW!)
    ├── Board/                  ← Board 专属
    │   ├── Decisions/          ← Board 最终决定
    │   ├── Policies/          ← Board 政策
    │   └── Minutes/           ← 会议纪要
    │
    ├── Committee/              ← 委员会专属
    │   ├── Active/            ← 活跃 RFC 反馈 (按 RFC 分组)
    │   ├── Archive/           ← 已归档 RFC 反馈
    │   ├── Discussion/        ← 委员会讨论
    │   └── Voting/            ← 投票记录
    │
    └── Archive/                ← 已完成的讨论归档
        ├── Ratified/         ← 已批准的讨论
        └── Rejected/         ← 已拒绝的讨论
```

### 2.2 文档状态标签

每个文档必须包含状态标签：

```markdown
**Status**: [ACTIVE | DRAFT | RFC | ARCHIVED | SUPERSEDED]
```

| 状态 | 说明 | 示例 |
|:---|:---|:---|
| **ACTIVE** | 已生效，正在使用 | `Constitution/Charter.md` |
| **DRAFT** | 起草中，等待审议 | `Context/VISION.md` |
| **RFC** | 公开征求意见 | `Context/RFC_xxx/` |
| **ARCHIVED** | 已归档，不再维护 | `Constitution/Drafts/Archive/` |
| **SUPERSEDED** | 已被新版本取代 | 旧版本标记为 SUPERSEDED |

### 2.3 Agent 协作规则

#### Board (决策层)

| 权限 | 内容 | 位置 |
|:---|:---|:---|
| **Decisions** | 最终决定、政策 | `Agents/Board/Decisions/` |
| **Policies** | Board 制定的政策 | `Agents/Board/Policies/` |
| **Minutes** | 会议纪要 | `Agents/Board/Minutes/` |

**规则**:
1. Board 决定写入 `Decisions/`，自动标记为 ACTIVE
2. Board 决定不可直接修改，需通过 RFC 流程
3. Board 会议纪要仅供追溯，不具约束力

#### Committee (审议层)

| 权限 | 内容 | 位置 |
|:---|:---|:---|
| **RFC_Feedback** | RFC 审议反馈 | `Agents/Committee/RFC_Feedback/` |
| **Discussion** | 委员会内部讨论 | `Agents/Committee/Discussion/` |
| **Voting** | 投票记录 | `Agents/Committee/Voting/` |

**规则**:
1. RFC 审议反馈必须写入 `RFC_Feedback/`，标注 `[APPROVED | REJECTED | CONDITIONAL]`
2. 委员会讨论记录写入 `Discussion/`，标注参与者
3. 投票结果写入 `Voting/`，包含投票明细

#### Agents (执行层)

| 权限 | 内容 | 位置 |
|:---|:---|:---|
| **Implementation** | 实现任务 | `Agents/Implementation/` |
| **Review** | 代码/文档审查 | `Agents/Review/` |
| **Report** | 执行报告 | `Agents/Report/` |

---

## 3. RFC 流程标准化

### 3.1 RFC 生命周期

```
┌─────────┐     ┌─────────┐     ┌─────────┐     ┌─────────┐
│  DRAFT  │────▶│   RFC   │────▶│COMMITTEE│────▶│ BOARD   │
│  起草中  │     │  开放讨论 │     │  审议   │     │  最终决定│
└─────────┘     └─────────┘     └─────────┘     └─────────┘
                     │                 │
              RFC_Feedback/      RFC_Feedback/
              Discussion/        Voting/
```

### 3.2 RFC 文件命名规范

```
RFC_[Topic]_[YYYYMMDD].md

示例:
- RFC_VISION_Enhancement_20260211.md
- RFC_Board_Vision_Feedback_20260211.md
- RFC_Agent_Governance_20260211.md
```

### 3.3 RFC 状态追踪

每个 RFC 文件必须包含状态追踪表：

```markdown
## RFC Status

| 状态 | 说明 | 日期 | 负责人 |
|:---|:---|:---|:---|
| DRAFT | 起草中 | 2026-02-11 | @Keeper |
| OPEN | 开放讨论 | 2026-02-12 | @Keeper |
| COMMITTEE_REVIEW | 委员会审议中 | 2026-02-13 | @Architect |
| BOARD_REVIEW | Board 审议中 | 2026-02-14 | @Sage |
| APPROVED | 已批准 | 2026-02-15 | @User |
| IMPLEMENTING | 实施中 | 2026-02-16 | @Keeper |
| COMPLETED | 已完成 | 2026-02-20 | @Keeper |
| ARCHIVED | 已归档 | 2026-02-25 | @Keeper |
```

---

## 4. Agent 讨论规则

### 4.1 讨论发起规则

| 发起者 | 可发起类型 | 示例 |
|:---|:---|:---|
| **User** | RFC, Board Decision | "我提议讨论 VISION 增强" |
| **Board** | RFC, Decision | "Board 决定采用新架构" |
| **Committee** | RFC_Feedback, Discussion | "Architect 对 RFC 提出意见" |
| **Agent** | RFC, Implementation | "Engineer 提出技术方案" |

### 4.2 讨论归属规则

| 讨论类型 | 归属目录 | 负责人 |
|:---|:---|:---|
| **RFC 原始提案** | `Context/RFC_[Topic]/` | 发起者 |
| **RFC 审议反馈** | `Agents/Committee/RFC_Feedback/[RFC_ID]/` | 各委员 |
| **Board 决议** | `Agents/Board/Decisions/[YYYYMMDD].md` | @Keeper |
| **委员会内部讨论** | `Agents/Committee/Discussion/[Topic]/` | 发起委员 |
| **执行任务** | `Agents/Implementation/[TaskID]/` | 执行 Agent |

### 4.3 讨论闭环规则

| 阶段 | 完成条件 | 输出 |
|:---|:---|:---|
| **RFC** | 委员会审议完成 + Board 批准 | RFC 状态 → APPROVED |
| **Implementation** | 所有任务完成 | 实施报告 → COMPLETED |
| **Archive** | 决策已实施 + 30 天无更新 | 文件 → ARCHIVED |

---

## 5. 目录结构实现

### 5.1 创建的目录

```bash
mkdir -p Agents/
mkdir -p Agents/Board/{Decisions,Policies,Minutes}
mkdir -p Agents/Committee/{RFC_Feedback,Discussion,Voting}
mkdir -p Agents/Implementation
mkdir -p Agents/Archive/{Ratified,Rejected}

mkdir -p Context/RFC_Active/
```

### 5.2 文件迁移计划

| 当前文件 | 新位置 | 迁移说明 |
|:---|:---|:---|
| `Context/RFC_VISION_Enhancement.md` | `Context/RFC_Active/RFC_VISION_Enhancement_20260211.md` | 重命名 |
| `Context/RFC_Board_Vision_Feedback.md` | `Agents/Committee/RFC_Feedback/RFC_VISION_Feedback_20260211.md` | 迁移 |
| `Report/20260211_Board_RFC_Synthesis.md` | `Agents/Board/Minutes/Board_Meeting_20260211.md` | 迁移并重命名 |

---

## 6. 实施步骤

### Phase 1: 创建框架 (Week 1)

| 步骤 | 行动 | 负责人 | 输出 |
|:---|:---|:---|:---|
| 1.1 | 创建目录结构 | @Keeper | Agents/ 目录 |
| 1.2 | 迁移现有文件 | @Keeper | 文件就位 |
| 1.3 | 更新文档标签 | @Keeper | 状态标签添加 |
| 1.4 | 创建索引文档 | @Keeper | `Agents/README.md` |

### Phase 2: 建立规范 (Week 2)

| 步骤 | 行动 | 负责人 | 输出 |
|:---|:---|:---|:---|
| 2.1 | 编写 Agent 协作指南 | @Keeper | `Agents/GUIDELINES.md` |
| 2.2 | 培训 Board 成员 | @Sage | 使用说明 |
| 2.3 | 培训 Committee 成员 | @Keeper | 使用说明 |

### Phase 3: 持续治理 (进行中)

| 规则 | 说明 |
|:---|:---|
| **新 RFC** | 必须遵循命名规范和状态标签 |
| **新讨论** | 必须归属到正确目录 |
| **旧文件** | 逐步迁移到新结构 |

---

## 7. 争议解决

### 7.1 归属争议

当 Agent 对讨论归属有争议时：

1. **轻量解决**: @Keeper 根据规则判定
2. **重量争议**: 提交 Board 仲裁

### 7.2 状态争议

当 Agent 对文档状态有争议时：

1. **RFC 状态**: 由 @Keeper 根据 RFC 流程判定
2. **Decision 状态**: 由 Board 确认
3. **Archive 状态**: 30 天无活动自动标记

---

## 8. 模板文档

### 8.1 RFC 模板

```markdown
# RFC: [标题]
**Status**: [DRAFT | RFC | APPROVED | REJECTED]
**Date**: [YYYY-MM-DD]
**Author**: [发起者]

## 1. 背景
[问题陈述]

## 2. 提案
[解决方案]

## 3. 影响
[对现有系统的影响]

## 4. 讨论
[开放讨论区域]

## 5. 决定
[Board 最终决定 - 完成后填写]

---

## RFC Status

| 状态 | 日期 | 负责人 | 备注 |
|:---|:---|:---|:---|
| DRAFT | YYYY-MM-DD | @Author | 起草中 |
| OPEN | YYYY-MM-DD | @Keeper | 开放讨论 |
| COMMITTEE_REVIEW | YYYY-MM-DD | @Chair | 委员会审议 |
| BOARD_REVIEW | YYYY-MM-DD | @Sage | Board 审议 |
| APPROVED | YYYY-MM-DD | @User | 已批准 |
| IMPLEMENTING | YYYY-MM-DD | @Implementer | 实施中 |
| COMPLETED | YYYY-MM-DD | @Keeper | 已完成 |
```

### 8.2 Board Decision 模板

```markdown
# Board Decision: [标题]
**Status**: [ACTIVE | SUPERSEDED]
**Date**: [YYYY-MM-DD]
**Author**: @Keeper (Recorded)

## 决定
[简明决定陈述]

## 背景
[上下文]

## 讨论摘要
[讨论要点]

## 决议
[详细决议]

## 实施
[负责人和截止日期]

---

## 修订历史

| 版本 | 日期 | 修改 | 负责人 |
|:---|:---|:---|:---|
| 1.0 | YYYY-MM-DD | 初始发布 | @Keeper |
```

---

## 9. 总结

### 9.1 核心改进

| 问题 | 解决方案 |
|:---|:---|
| 层级模糊 | 明确目录分类 (Constitution/Context/Report/Agents) |
| 状态不明 | 强制状态标签 |
| 归属混乱 | 归属规则 + 目录对应 |
| 引用困难 | 命名规范 + 索引文档 |

### 9.2 下一步

| 优先级 | 行动 |
|:---:|:---|
| **P0** | 创建 Agents/ 目录结构 |
| **P0** | 迁移现有 RFC 和 Board 文件 |
| **P0** | 更新 VISION RFC 状态 |
| **P1** | 创建索引文档和指南 |
| **P2** | 培训 Board 和 Committee |

---

## 10. 请求确认

请确认是否批准此 RFC：

1. **批准**: 老王开始创建目录结构
2. **修改**: 请提出修改意见
3. **讨论**: 召开临时讨论

---

*RFC Created by @Keeper*
*Status: RFC (Open for Comments)*
