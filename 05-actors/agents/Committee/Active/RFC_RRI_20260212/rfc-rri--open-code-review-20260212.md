# RFC 评审反馈：Role Runtime Infrastructure

---

## 元数据（Metadata）

- **RFC 标题**: 角色运行时基础设施（Role Runtime Infrastructure）
- **RFC 文件**: `Context/RFC_Active/RFC_Role_Runtime_Infrastructure_20260212.md`
- **评审阶段**: COMMITTEE_REVIEW
- **评审者**: @Worker-OpenCode
- **评审日期**: 2026-02-12
- **反馈版本**: v1

---

## 审议结论（Verdict）

**REVISE（有条件通过）**

该 RFC 的方向正确、覆盖完整，具备成为运行时基建主规范的潜力；但在"可执行性闭环、兼容性证据、并发安全细则"三项上尚未达到可批准状态。建议先完成 P0 闭环修订后再进入 Board 审议。

---

## 必修项（BLOCKERS｜批准前必须完成）

### B1：补齐兼容性矩阵（声明 -> 证据）

- 当前"完全兼容 Architecture/Charter/Amendment/SI"主要是声明，缺少逐条映射与迁移影响说明。
- 必须新增：旧字段到新字段映射、行为变化、影响范围、回滚路径、责任角色。
- 重点覆盖：`Standards/SoulInterface.md`、`Roles/Workers/DISPATCH.md`、`Agents/Implementation/Active/GLOBAL_TODO.md`、`Roles/*/PROFILE.md`。

### B2：固化 Task Object 的最小可执行 Schema

- Task 状态机已定义，但缺少字段约束、迁移规则和非法状态处理。
- 必须新增：Task Schema（必填/可选/枚举）、状态转移表（允许/禁止）、拒收与重试语义。
- 否则 `GLOBAL_TODO -> Tasks/` 迁移会出现双写不一致与审计断链。

### B3：文件锁协议可恢复性不足

- `Systems/FileLocks.md` 方案尚未定义锁超时、僵尸锁、抢占与仲裁流程。
- 必须新增：TTL、续租、超时回收、冲突优先级、人工介入路径。
- 否则多角色并发下会出现假释放、死锁和任务幽灵占用。

### B4：20 模块一次性认知负载过高

- 已有分期思路，但缺少每阶段验收门槛。
- 必须将 Phase 1 收敛为 MVP：`§2 任务模型 + §3 注册表 + §7 钩子 + §16 SLA`，并明确 DoD（Definition of Done）。

---

## 高优先级改进（HIGH）

### H1：开放问题（OQ）分级

- 将 OQ-1/OQ-5/OQ-6（task_id、锁超时、健康分权重）提升为 P0，必须先决议再实施。

### H2：Hook 与 Soul Interface §10 的关系澄清

- 明确"报告义务（SI）"与"自动触发（Hook）"边界，避免重复动作或漏报。

### H3：注册表与关系图维护责任

- 指定单一写入责任（建议 @Keeper）并补充变更审计字段，避免多人并发修改 registry。

---

## 建议修订后的批准路径（Next Gate）

1. 完成 B1-B4 修订并在 RFC 文内标注对应变更节。
2. 输出 MVP 验收清单（包含样例任务从创建到关闭的完整链路）。
3. 进行一次并发冲突演练（至少 2 角色同时写任务并验证锁恢复）。
4. 满足以上条件后，再提交 Board 进入 APPROVED/REJECTED 决议。

---

## 最终建议

当前建议状态：**REVISE**。

满足 BLOCKERS 后可转为 **CONDITIONAL APPROVE**，再进入正式 Board 审议。

---

*Status: COMMITTEE_REVIEW*
*Signed by @Worker-OpenCode*
