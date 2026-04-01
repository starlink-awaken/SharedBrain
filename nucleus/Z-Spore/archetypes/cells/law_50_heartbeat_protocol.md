---
Type: Protocol
Status: ACTIVE
Authority: nucleus/Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Layer: L2
Constraint: '[!]'
Protection: SACRED
Membrane:
  Protocol: Constitutional_Contract_v1
  Interfaces:
  - name: query_rights
    desc: 查询 Agent 在此法框架下的权限边界。
  Constraints:
  - trigger: SENSITIVE_OP
    action: InquisitionEngine.check_authority
    desc: 敏感操作必须匹配宪法授权。
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-HER-SYS-CT01-law_50_heartbeat_protocol.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

---


## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# 💓 Protocol H: Heartbeat (状态对齐)
**Protocol ID**: H
**Last Updated**: 2026-02-11
**Related Amendment**: Amendment_01_LawCommission (Constitutional Convention)

---

## 1. 目的 (Purpose)

Protocol H (Heartbeat) 是 SharedBrain 的心跳协议，用于：
1. **状态对齐**: 确认当前上下文、角色、任务状态
2. **节奏同步**: 建立周期性检查点
3. **宪法会议**: 每季度召开宪法收敛会议

## 2. 触发条件 (Triggers)

| 触发类型 | 条件                                | 优先级 |
| :------- | :---------------------------------- | :----: |
| 自动触发 | 每 3-5 轮对话                       |   P2   |
| 手动触发 | 用户输入 `/heartbeat` 或 `状态对齐` |   P1   |
| 强制触发 | 系统状态异常                        |   P0   |
| 季度会议 | 每季度首周                          |   P1   |

## 3. 执行流程 (Procedure)

### 3.1 快速心跳 (Quick Check)

```
状态检查:
├── 当前角色: [Role]
├── 任务进度: [Progress]
└── 待解决问题: [Open Items]
```

### 3.2 完整心跳 (Full Check)

1. **上下文确认**: 当前讨论主题、目标
2. **角色状态**: 各角色活跃度、冲突检测
3. **任务追踪**: Sprint 进度、阻塞项
4. **知识沉淀**: 新 Pattern 识别

### 3.3 季度宪法会议 (Quarterly Constitutional Convention)

根据 Amendment_01_LawCommission:

**会议流程**:
1. **议程通知**: 会议前 7 天发送议程给 @User
2. **Pattern 审查**: 审查 MATURE 状态的 Pattern
3. **晋升投票**: User 对候选 Pattern 投票
4. **Constitution 更新**: 将通过 Pattern 合并到宪法
5. **Pattern 清理**: 删除已晋升和过期的 Pattern

**季度会议模板**:
```markdown
## Q1-2026 宪法会议

### 议程
1. Pattern 审查 (X 个 MATURE)
2. 晋升投票
3. Constitution 更新
4. 其他议题

### 候选晋升 Pattern
- [Pattern-001]: [标题] (Confidence: 0.X)
- [Pattern-002]: [标题] (Confidence: 0.X)

### 投票结果
- 通过: [ ]
- 反对: [ ]
- 延期: [ ]
```

## 4. 输出产物 (Outputs)

| 类型              | 路径                             | 说明           |
| :---------------- | :------------------------------- | :------------- |
| Pattern 捕获      | `Memories/Learnings/Patterns.md` | 新识别 Pattern |
| 会议记录          | `Memories/Meeting_Notes/`        | 季度会议记录   |
| Constitution 更新 | `Charter.md`                     | 晋升的 Pattern |

## 5. 检查清单 (Checklist)

- [ ] 上下文主题已确认
- [ ] 角色状态已同步
- [ ] 任务进度已更新
- [ ] 新 Pattern 已捕获
- [ ] 用户确认状态

---

*Protocol H - Heartbeat*
*Managed by @Keeper*
