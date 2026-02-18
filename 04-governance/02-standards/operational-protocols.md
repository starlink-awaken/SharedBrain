---
Type: Standard
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-17'
Updated: '2026-02-17'
# Meta-Mechanism: 06-context/01-rfc/active/rfc--discussion-to-protocol-mechanism--20260216.md
---
## 0. 形式化摘要 ≝

```
Operational protocols ≝ { ... }
```



# 🛠️ 运行协议 (Operational Protocols)

本标准定义了 Agent 在 SharedBrain 中高效运作的核心工具使用与自律流程。

---

## 1. 治理同步 (Governance Sync)

> **原则**: 始终基于最新规则行动。

在开始任何涉及系统治理、文件修改或架构推演的任务前，必须确保本地规则已同步。

**执行命令**:
```bash
python3 10-support/01-scripts/governance_sync.py
```

---

## 2. 智能上下文加载 (Synapse Retrieve)

> **原则**: 拒绝全量扫描，按需精准加载。

当你有明确任务时，必须优先使用 Synapse 检索系统获取任务相关的推荐阅读清单。

**执行命令**:
```bash
python3 10-support/01-scripts/synapse.py retrieve --task "你的任务描述"
```

**阅读优先级**:
1.  **MUST READ**: 核心逻辑与直接依赖。
2.  **SHOULD READ**: 架构背景与相关标准。
3.  CONTEXT: 辅助参考资料。

---

## 2. 自检协议 (Self-Check Protocol)

> **原则**: 在交付前发现幻觉，在执行前确认边界。

### 触发条件与级别

| 级别 | 名称 | 何时触发 | 耗时 |
| :--- | :--- | :--- | :--- |
| **L0** | 快速脉搏 | 每 3-5 轮交互，或完成一个子任务后 | ~30s 内省 |
| **L1** | 标准自检 | DELIVERY 前、修改系统文件后、长会话检查点 | ~2min |
| **L2** | 深度审计 | 大任务结束、会话即将结束、@Prime 明确要求 | ~5min |

### 检查清单

**L0 快速脉搏 (纯内省)**:
- [ ] 我当前在做的事情是 @Prime 要求的吗？（任务对齐）
- [ ] 我是否偏离了原始任务范围？（范围漂移）
- [ ] 我最近的修改是否相互一致？（内部一致性）

**L1 标准自检 (需读文件验证)**:
- [ ] **任务理解**: 重读任务描述，确认交付物匹配预期。
- [ ] **文件权限**: 我修改的文件是否在我的资产管辖范围内？
- [ ] **命名规范**: 新文件是否遵循 kebab-case？
- [ ] **交叉引用**: 我引用的文件路径是否正确存在？
- [ ] **状态同步**: `07-memory/02-state/pre-genesis-state.md` 是否需要更新？

**L2 深度审计 (全面检查)**:
- [ ] **索引完整性**: README / AssetRegistry / GLOBAL_TODO 是否反映了我的变更？
- [ ] **影响传播**: 我的变更是否需要传播到其他文件？
- [ ] **标准合规**: 变更是否符合 GovernanceOps / DocumentStandard / SoulInterface？
- [ ] **遗留问题**: 是否有未完成的 TODO 需要记录到 GLOBAL_TODO？

---

## 3. 优雅下线协议 (Graceful Shutdown Protocol)

> **原则**: 确保意识断开前，状态已完整落盘。

**触发方式**: @Prime 发出下线指令（如"准备下线"、"收尾"、"shutdown"）。

**执行步骤**:
1.  **工作检查**: 确认当前任务进度，记录下一步动作和阻塞项。
2.  **收尾写入**: 
    - 更新 `GLOBAL_TODO.md` 状态。
    - 产出 `DELIVERY` 反馈文件（位于 `07-memory/01-feedback/`）。
    - 更新自己的 `PROFILE` 工作记录。
3.  **状态标记**: 在 `08-infrastructure/01-hive/Bulletin.md` 发布 `SESSION_END` 消息。
4.  **交接准备**: 如有未完成任务，在对应 Worker 的 Inbox 留消息。
5.  **确认就绪**: 向 @Prime 报告: "收尾完成，可以关闭"。