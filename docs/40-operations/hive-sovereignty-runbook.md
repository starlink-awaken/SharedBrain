---
Type: Runbook
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-27'
Authority: docs/90-internal/governance/rfc/RFC-2026-005-Hive-Sovereignty-Operating-Model.md
Summary: Monitoring, audit, and operations runbook for Hive Sovereignty protocol changes.
Tags:
- operations
- runbook
- sovereignty
- cockpit
- governance
---

# Hive Sovereignty Operations Runbook

## 1. 目的

本 runbook 面向值班工程师、治理负责人和架构负责人，用于处理 Hive Sovereignty 相关能力的运行问题。

覆盖范围：

- 驾驶舱模式上下文异常
- 群体运行载荷异常
- 外部 onboarding 载荷异常
- 节点装配/谱系记录异常
- 发布后观测与回滚

## 2. 关键观测面

重点检查以下运行面是否同步：

- `BOS_ROLE_CONTEXT`
- `BOS_CONTROL_PLANE`
- `BOS_CONTROLLER_SESSION_ID`
- `BOS_CONTROLLER_NODE_ID`
- `.bos_worker_context.json`
- `onboarding_payload`
- `orchestration_payload`
- `orchestration_metadata`
- `LineageRecord`

## 3. 发布后首检

1. 验证协议相关测试最近一次是否通过：

```bash
python3 -m pytest tests/unit/nucleus/test_node_assembly_contract.py \
  tests/unit/nucleus/test_collective_orchestration_contract.py \
  tests/unit/nucleus/test_external_onboarding_contract.py \
  tests/unit/nucleus/test_cockpit_mode_contract.py \
  tests/unit/nucleus/test_lineage_governance_contract.py \
  -q --override-ini="addopts="
```

2. 验证接口与文档校验：

```bash
ruff check nucleus/interfaces/ organs/D-Execution/organs/engine/hatcher.py
python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/AGENTS.md
```

3. 使用一个 `agent_cli` worker 做冒烟检查，确认 context 文件包含：

- `onboarding_payload`
- `orchestration_payload`
- `control_plane`

## 4. 驾驶舱模式异常处置

### 症状

- worker 已启动，但不带 `cockpit` 控制字段
- worker 未继承 controller session / node
- 附身会话已进入，但群体 worker 没有被驾驶舱接管

### 检查步骤

1. 检查附身会话上下文：

```bash
python3 - <<'PY'
import json, os
raw = os.environ.get("BOS_ROLE_CONTEXT", "{}")
print(json.dumps(json.loads(raw or "{}"), indent=2, ensure_ascii=False))
PY
```

2. 确认其中包含：

- `cockpit_mode=true`
- `session_id`
- `node_id`

3. 检查 worker context 文件：

```bash
python3 - <<'PY'
import json, glob
for path in glob.glob("/tmp/.bos_worker_*.json"):
    data = json.load(open(path))
    if data.get("control_plane") == "cockpit":
        print(path)
        print(json.dumps(data, indent=2, ensure_ascii=False))
PY
```

### 处置动作

- 若附身上下文缺字段：优先修正 `PossessionSession.role_context()`
- 若 env 有字段但 worker context 无字段：排查 `Hatcher._hatch_agent_cli()`
- 若 worker context 有字段但执行体未使用：排查外部 runtime bootstrap 逻辑

### cockpit 视图选型

日常排查时，按场景优先选择：

- 默认视图：`bos governance cockpit --task-id <task-id>`
  适合先看完整 task 风险、主动作与关键信号，再决定是否切到更轻量的模式。
- 快速决策：`bos governance cockpit --task-id <task-id> --compact`
  适合只盯主动作和风险，不看摘要表。
- 卡片视图：`bos governance cockpit --task-id <task-id> --card`
  适合值班终端或截图汇报，一屏看 `Risk / Runtime State / Hero / Next Step`。
- 卡片 + 快捷命令：`bos governance cockpit --task-id <task-id> --card --copy-command`
  适合人工处置时直接复制下一步治理命令。
- dashboard 快照：`bos governance cockpit --task-id <task-id> --snapshot`
  适合做上层消费样板、终端演示或快速验证 dashboard 会看到什么。
- HTML mock：`bos governance cockpit --task-id <task-id> --snapshot --html`
  适合把同一份 snapshot 真值源直接渲染成页面样板，验证前端消费是否顺手。
- HTML 落盘：`bos governance cockpit --task-id <task-id> --snapshot --html --output /tmp/cockpit.html`
  适合直接生成一份可分享的 mock 页面给前端、产品或值班同学看。
- Demo bundle：`bos governance cockpit --task-id <task-id> --snapshot --html --bundle-dir /tmp/cockpit-demo`
  适合一把生成 `index.html + <task-id>.html` 的演示目录，拿去本地预览或分享更省事。
- Multi-task demo bundle：`bos governance cockpit --task-id <task-id> --snapshot --html --bundle-dir /tmp/cockpit-demo --bundle-tasks task-a,task-b`
  适合把多个治理 task 聚成一个 demo 目录，生成统一的 `index.html` 目录页做集中演示。
  目录页会按风险语义优先显示高优先级 task，再展示较稳定 task，方便值班和演示时先看危险项。
  首页还会给出 `total / critical / attention / stable` 摘要，适合先做总览再点进单 task 页面。
  同时会附带 `Last Updated / Generated At` 时间信息，方便演示和交接时确认页面新鲜度。
  同时还会生成 `manifest.json`，方便上层 demo / dashboard consumer 直接读取 bundle 描述与 task 页面映射。
  `manifest.json` 里的 `summary` 会同步暴露 `total_tasks / critical / attention / contained / stable`，降低上层首页摘要统计成本。
  同时还会暴露 `index_page / primary_page / generated_at`，让上层更容易完成 bundle 导航和时间判断。
  如果上层更喜欢统一页面资源视角，也可以直接读 `pages.index / pages.primary / pages.tasks`，不用自己拼顶层字段和 task 列表。
  如果上层更喜欢统一站点元信息视角，也可以直接读 `site.title / site.kind / site.generated_at / site.primary_task_id`。
- 轻量结构化消费：`bos governance cockpit --task-id <task-id> --json --compact`
  适合 dashboard / UI，只消费 `hero_action`、`hero_command`、`next_command` 和轻量 `commands` 区块。

## 5. Onboarding / Orchestration 载荷异常

### 症状

- 外部 agent 只收到任务文本，没有收到结构化 bootstrap 信息
- onboarding 存在，但 orchestration 缺失
- orchestration 存在，但治理或资源字段为空

### 检查步骤

1. 打开 worker context 文件，确认是否存在：

- `onboarding_channel`
- `onboarding_target`
- `onboarding_payload`
- `orchestration_id`
- `orchestration_target`
- `orchestration_payload`

2. 确认 `orchestration_payload` 内至少包含：

- `goal`
- `target`
- `governance`
- `resources`

3. 若任务已经完成，检查聚合结果是否带有 `orchestration_metadata`，至少确认：

- `orchestration_id`
- `orchestration_target`
- `control_plane`

### 处置动作

- onboarding 缺失：排查 `external_onboarding.py` 和 `Hatcher`
- orchestration 缺失：排查 `collective_orchestration.py` 和 `Hatcher`
- 资源字段缺失：排查 `WorkerContext` 注入链
- 聚合结果无编排元信息：优先排查 `WorkerDispatcher.get_swarm_results()` 和 `aggregate_results()`

## 6. 谱系 / 治理异常

### 症状

- 节点被装配出来，但没有谱系记录
- 节点已回收后仍能继续接受治理动作
- 冻结 / 降级事件没有留痕
- 已冻结 / 已回收节点仍被 `dispatch_to_swarm()` 派发
- `DEGRADED` 节点没有进入受限预算的 safe-mode 运行

### 检查步骤

1. 检查对应节点是否能实例化 `LineageRecord`
2. 检查治理历史是否保留 `GovernanceEvent`
3. 检查是否错误地对 `RECLAIMED` 节点继续操作
4. 检查 dispatch 入口是否带入 `governance_status`，并确认：

- `FROZEN / RECLAIMED` 会阻断派发
- `DEGRADED` 会将 swarm dispatch EU budget 限制到 `0.5`

### 处置动作

- 谱系缺失：排查 `lineage_compat.py` 或 `node_assembly.py`
- 状态机失真：排查 `lineage_governance.py`
- 运行门禁失效：排查 `WorkerDispatcher.dispatch_to_swarm()` 与治理上下文字段注入链
- 活跃 worker 治理失效：排查 `SwarmLifecycleManager.apply_governance_action()` 是否已将 `freeze / reclaim` 映射到实时 reap，将 `downgrade / restore` 映射到 runtime 状态调整
- daemon 在线但 CLI 治理动作未命中活跃 worker：排查 `ExecutionCoordinator._compat_swarm_governance_action()` 是否已回退到 daemon 内部 swarm singleton
- 需要人工干预时：使用 `bos governance apply-action --task-id <id> --action freeze|downgrade|reclaim|restore --actor-id <actor> --reason "<reason>"`
- 干预后必须复查：`bos governance audit-results --task-id <id>`，确认 `governance_status`、`last_action`、`last_reason` 与预期一致

## 7. 回滚与降级

优先级从低风险到高风险：

1. 切换到 `observe-only` 或 advisory 路径
2. 禁用新的外部 onboarding / orchestration 消费逻辑
3. 冻结 cockpit 控制面，只保留 native / passive worker 路径
4. 对高风险节点执行 `freeze` 或 `reclaim`

推荐命令：

```bash
python3 -m bin.bos_cli.main governance apply-action \
  --task-id <task-id> \
  --worker-id <worker-id> \
  --action freeze \
  --actor-id governance-core \
  --reason "manual freeze after audit"
python3 -m bin.bos_cli.main governance audit-results --task-id <task-id>
```

## 8. 审计记录要求

出现以下情况时必须留下审计记录：

- 驾驶舱模式异常接管
- worker 上下文治理字段缺失
- onboarding / orchestration 载荷不一致
- freeze / downgrade / reclaim 执行
- 采用风险接受方式继续发布

## 9. Federation / Legacy 后续 slice 预检

本节用于 docs-ready / pre-runtime validation，不表示 federation 或 legacy runtime slice 已经完成实现。

### 9.1 Federation & Collective Cognition Plane

- owner domain：`D-Governance`；`D-Genesis` 只负责 queen / assembly bridge
- blast radius：默认 `family`；跨 family hive federation 才升级到 `cluster`
- 与第一运行时 slice 的关系：必须复用 `Multimodal Surface Mesh × Continuity Plane` 已冻结的 continuity vocabulary，不改写 `TaskRecord` / continuity truth owner
- 验证命令：

```bash
python3 -m pytest tests/unit/organs/D-Genesis/test_queen_system.py -q --override-ini="addopts="
rg -n "class FamilyHiveNode|class DeliberationSession|bos://hive/members|bos://hive/delegate|bos://hive/revoke|bos://hive/deliberate|bos://hive/federate|bos://hive/insights" \
  organs/D-Governance/organs/family_hive.py \
  organs/D-Governance/organs/collective_mind.py \
  organs/D-Genesis/organs/queen_system.py
```

- 若上述 evidence 漂移，先更新 contract map / active program / release checklist，再启动 runtime work

### 9.2 Legacy Continuity Subplane

- owner domain：`D-Memory`
- blast radius：默认 `node`；governed transfer / restore 才扩大到 `family`；`cluster` 级 archive / restore 需单独治理审批
- 与第一运行时 slice 的关系：沿用 typed continuity artifact discipline，但不把 credential transfer 并入 continuity slice
- 验证命令：

```bash
rg -n "class MemoryExportRecord|bos://memory/export|bos://transfer|bos://archive|bos://restore" \
  organs/D-Memory/organs/legacy_keeper.py
```

- runtime slice 启动后，退出门槛要补齐 `tests/unit/organs/D-Memory/` 下针对 `legacy_keeper.py` 的 focused unit tests

## 10. 升级后复盘

发布后 24 小时内至少完成一次：

- 运行面抽样检查
- 异常日志回看
- 风险清单更新
- backlog 调整
