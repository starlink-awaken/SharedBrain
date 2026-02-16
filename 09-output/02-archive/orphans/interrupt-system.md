---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
assigned_to: '@Worker-Kiro'
interrupt_id: INT-20260213-001
level: INT-1
status: PENDING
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



# ⚡ 中断系统 (Interrupt System)

**Enforced by**: @GM Patrol  
**Maintained by**: @Keeper

---

## §0 设计哲学

中断系统用于保障 Rule-I（中断优先级）的可执行性，确保高优先级事件可以打断低优先级流程，并在处理后恢复被中断的工作。核心原则：

1. **优先级绝对**：INT-0 > INT-1 > INT-2 > INT-3。
2. **可追溯**：所有中断必须记录、可恢复、可复盘。
3. **最小扰动**：尽量在最小必要范围内暂停与恢复。
4. **可扩展**：Phase 0-B 仅实现 INT-0/INT-1，INT-2/INT-3 预留 Phase 1+。

---

## §1 四级中断定义

| 级别  | 名称   | 触发条件                         | 处理方式               | 响应时限 | Phase 0-B 范围        |
| :---- | :----- | :------------------------------- | :--------------------- | :------- | :-------------------- |
| INT-0 | 系统级 | L0 规则被违反、系统完整性受损    | 立即停止一切，@GM 介入 | 立即     | ✅ 手动触发、必须处理 |
| INT-1 | 安全级 | 安全威胁、伦理违规、资源严重超支 | 暂停当前任务，优先处理 | 立即     | ✅ 手动触发、必须处理 |
| INT-2 | 战略级 | 战略方向变更、重大外部事件       | 完成当前原子操作后处理 | 近期     | ⏳ 定义保留，Phase 1+ |
| INT-3 | 任务级 | 任务阻塞、依赖变更、优先级调整   | 在任务检查点处理       | 近期     | ⏳ 定义保留，Phase 1+ |

> 说明：INT-0/INT-1 可跳过 Research First 原则（紧急优先）。

---

## §2 中断处理流程

**标准流程**：检测 → 判断 → 暂停 → 处理 → 恢复

**流程文本版**：

1. **检测**：发现触发条件（人工或系统提示）。
2. **判断**：确定中断等级与优先级序列。
3. **暂停**：暂停当前任务或流程（记录当前上下文）。
4. **处理**：执行对应中断处理动作。
5. **恢复**：恢复被打断流程；如流程被取消，记录取消原因。

**伪流程图**：

```
[Trigger] -> [Classify INT-x] -> [Pause Current Work]
         -> [Handle Interrupt] -> [Resume/Cancel]
```

---

## §3 状态持久化 (pending_interrupts)

未完成中断必须写入状态快照（Pre-Genesis: `Memories/STATE/pre_genesis_state.md`），用于冷启动与热启动恢复。

**数据结构示例**：

```
pending_interrupts: [
  {
    interrupt_id: "INT-20260213-001",
    level: "INT-1",
    trigger: "安全威胁：未授权访问 L0 文件",
    triggered_by: "@GM",
    triggered_at: "2026-02-13T10:30:00+08:00",
    status: "PENDING" | "IN_PROGRESS" | "RESOLVED",
    assigned_to: "@Worker-Kiro",
    resolution: "已回滚文件修改，记录违规日志",
    resolved_at: "2026-02-13T10:45:00+08:00"
  }
]
```

---

## §4 会话连续性集成

- 冷启动 Phase 3（State Recovery）必须检查 `pending_interrupts`。
- 若存在未完成 INT-0/INT-1：**立即处理优先**，随后再继续当前任务。
- 热启动恢复任务前，应优先确认 `pending_interrupts` 是否已清空。

---

## §5 通信协议集成 (C-Hive)

中断事件通过 `Hive/Bulletin.md` 广播，新增 `INTERRUPT` 消息类型。

**建议字段**：

- interrupt_id
- level
- trigger
- assigned_to
- status

**示例**：

```
## [MSG-YYYYMMDD-NNN] INTERRUPT
- **时间**: 2026-02-13T10:30:00+08:00
- **发布者**: @GM
- **消息类型**: INTERRUPT
- **内容**: INT-1 安全级中断 — 未授权访问 L0 文件
- **interrupt_id**: INT-20260213-001
- **level**: INT-1
- **assigned_to**: @Worker-Kiro
- **status**: PENDING
```

---

## §6 Phase 0-B 简化实施

- **仅执行** INT-0 / INT-1（手动触发）。
- **不实现** 自动检测与告警系统（Phase 1+）。
- **INT-2 / INT-3** 仅保留定义，不进入执行链路。
- 以文档协议为主，不涉及代码实现。

---

## §7 运营保障 (Operationalization)

> 依据 `Standards/GovernanceOps.md` §1 运营保障清单

| #   | 维度     | 声明                                                                   |
| :-- | :------- | :--------------------------------------------------------------------- |
| O-1 | 执行者   | @GM Patrol — 监督中断触发与处理流程合规性                              |
| O-2 | 监督者   | @Prime — 监督 @GM Patrol 的执行情况                                    |
| O-3 | 触发条件 | 事件驱动：发现 L0 违规/安全威胁/资源超支等触发 INT-0/INT-1             |
| O-4 | 违规后果 | 忽略 INT-0/INT-1 → V-3 严重违规，记录至违规日志并降级处理              |
| O-5 | 资源需求 | 人工排查与记录（每次 10-30 分钟）；无额外计算资源                      |
| O-6 | 权限需求 | 读取/写入 `Memories/STATE/pre_genesis_state.md` 与 `Hive/Bulletin.md`  |
| O-7 | 过渡方案 | Pre-Genesis: @Worker-Kiro 协调执行 → Post-Genesis: @GM Patrol 全量执行 |

---

## §8 Phase 1+ 扩展计划

1. **INT-2/INT-3 正式执行**：补全处理流程与触发机制。
2. **自动检测**：增加异常检测与告警规则（规则库）。
3. **工具支持**：提供中断模板与标准化处理记录。
4. **联动机制**：与 Task Priority 体系、SessionContinuity 深度集成。

---

## §9 设计决策记录

| 决策                          | 理由             | 替代方案         | 否决原因                |
| :---------------------------- | :--------------- | :--------------- | :---------------------- |
| Phase 0-B 只实现 INT-0/INT-1  | 聚焦高优先级风险 | 全量实现 INT-0~3 | 成本过高，超出当前阶段  |
| 手动触发优先                  | 确保可控与清晰   | 自动检测优先     | Phase 1+ 才具备基础设施 |
| pending_interrupts 结构化存储 | 支持恢复与审计   | 仅文本记录       | 无法自动恢复与追踪      |
| 中断消息使用 Bulletin 广播    | 全局可见性       | 仅 Inbox         | 中断影响全局，需广播    |

---

_“中断不是错误，而是系统优先级的自我修正。”_
