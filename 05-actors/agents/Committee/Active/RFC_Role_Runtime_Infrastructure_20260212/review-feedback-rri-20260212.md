# Review Feedback — RFC: Role Runtime Infrastructure (RRI)

**Submitted**: 2026-02-12
**Reviewer**: Committee Review (自动审议) — @Worker-VSCode (draft) / @Worker-OpenCode (validation recommended)
**Scope**: Review of `Context/RFC_Active/RFC_Role_Runtime_Infrastructure_20260212.md` against `SOUL.md`, `Standards/SoulInterface.md`, `Protocols/C-Hive.md`, `Standards/SystemLayering.md` and `Agents/Implementation/Active/GLOBAL_TODO.md`.

---

## 1) 高阶结论

- 建议：Approve with changes（方向性通过，实施前需完成若干 P1 对齐）
- 理由：RFC 内容完备（任务模型、关系图谱、角色注册表等），但与现行入口文件与标准存在若干同步缺口（见 2.2）会影响冷启动与任务分配的一致性。

---

## 2) 必要修正（合并/实施前必须完成）

1. SOUL.md 必须完成 P1 同步：
   - 在 Part I 补充 `SYSTEM_VERSION: 0.7.4`、Task 0-A-8 进度、Board（B.D.S.K.）已孵化状态。
   - 在 Part I 新增“权限分层模型（保护环 Ring -1~4）”小节并链接 `Standards/SystemLayering.md`。
   - 在 Part II 的 Worker 身份表加入“平台类型 / 能力特性”列（与 `Roles/Workers/DISPATCH.md` 完整对齐）。
   - 在 Part III 新增对 `Protocols/C-Hive.md`、`Standards/SystemLayering.md`、`Standards/SessionContinuity.md` 的显式链接并加入 Board 成员微表。
   - 在 Part IV 更新冷启动为明确 Phase 0–4 表格并新增“异步协作模式”小节。
   - 在 Part V 文件索引将 `Roles/Workers/DISPATCH.md` 与 `Protocols/C-Hive.md` 标为 P1，并确保 `Standards/SystemLayering.md` 出现在合适位置。

2. 扩展 `Standards/SoulInterface.md`：
   - 增加 Task Object 映射字段（`task_id`、`artifacts`、`history`、`deliverables`）与 `delivers_to`、`notification_targets` 引用 Role Relationship Graph。
   - 明确 Task 状态机（与 RFC §2 的 TaskStatus 对齐），把 PICKUP/PROGRESS/DELIVERY 映射到 RFC 的状态集合。

3. Role Relationship Graph：
   - 由 @Keeper 建立初稿 `Systems/RoleRelationshipGraph.md` 并在 Soul Interface 中引用（提交期限见 4.2）。

4. 任务迁移计划（GLOBAL_TODO → Task Object）：
   - 短期：在 `GLOBAL_TODO.md` 中为每条任务添加 `task_id` 字段并记录迁移负责人。
   - 中期：制定迁移脚本与回退计划，优先迁移 P0/P1 任务。

5. 替代/降级计划：
   - 解决 `@Worker-Codex` OFFLINE 风险：指定替代 Worker（建议 @Worker-OpenCode 或 @Worker-Generic）并在 `GLOBAL_TODO.md` 标注临时委托规则。

---

## 3) 风险与缓解

- 风险：跨文件引用不一致（SOUL.md、DISPATCH、C‑Hive、SystemLayering）→ 缓解：合并前完成 P1 同步并由 @Worker‑Claude 或 @Worker‑OpenCode 做一致性复核。
- 风险：任务迁移导致运行中断 → 缓解：分阶段迁移、先在 `GLOBAL_TODO.md` 增加 `task_id` 映射并运行试点。
- 风险：关键异步 Worker 离线 → 缓解：紧急替代列表与 ACK 链路（RFC §18 的紧急角色替换须先实现）。

---

## 4) 建议的执行路线与时间线

4.1 优先级与交付

- Phase A (24–48h)：SOUL.md P1 修改（Mod‑1.1→Mod‑1.6），在合并前完成；Owner: @Worker‑Kiro + @Worker‑VSCode。
- Phase B (48–96h)：Soul Interface 扩展 + Role Relationship Graph 初稿；Owner: @Keeper。
- Phase C (1–2 周)：Task Schema 迁移脚本与试点（迁移 P0/P1）；Owner: @Worker‑Kiro + @Worker‑OpenCode。

  4.2 验收标准（每项完成前需 L1 自检与 L2 深度审计）

- SOUL.md 与 `pre_genesis_state.md` 的 `SYSTEM_VERSION` 一致
- Worker 表平台类型与 `Roles/Workers/DISPATCH.md` 完全一致
- 新增 RoleRelationshipGraph 文件存在且被 SoulInterface 引用
- `GLOBAL_TODO.md` 包含 `task_id` 映射且试点迁移成功

---

## 5) 提交请求

请 Board / @Prime 确认：

- 同意将 RFC_RRI 标记为 "APPROVE with changes" 并授权 Phase A（P1 同步）立刻执行。
- 指定 @Worker‑Kiro 或 @Worker‑VSCode 作为 SOUL.md P1 修改的实际执行者。

---

## 6) 附录：本次审议的主要变更项（简表）

- SOUL.md: P1 同步（SYSTEM_VERSION / Board / Worker 平台类型 / 权限分层 / 活跃 RFC）
- SoulInterface.md: Task Schema 映射 + RoleRelationship 引用
- GLOBAL_TODO.md: 添加 `task_id` 字段并指定迁移负责人
- RoleRelationshipGraph: 新文件 `Systems/RoleRelationshipGraph.md`（由 @Keeper 提交初稿）

---

_自动生成审议草稿 — 请在 Committee 路径下审阅并指派执行者。_
