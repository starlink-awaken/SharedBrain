---
Type: ExecutionPlan
Status: IN_PROGRESS
Phase: 4
Milestones: M9, M10, M11
Owner: '@Forge'
Reviewers: '@Prime, @Nyx, @Guardian'
Created: 2026-03-07
Version: 1.0.0
Summary: "Phase 4 — 企业级EU多租户 + RL自主进化 + 技术债务清零 + 生态规模化"
---

# Phase 4: 自主进化与生态规模化 (Autonomy & Ecosystem Scale)

> **北极星指标**: *「B-OS 能自我优化任务路由策略，支持多租户 EU 配额，生态插件市场上线第一个第三方插件」*  
> **Epoch 目标**: 可用系统 → 自主优化系统

---

## Workstream 分解

### WS-Q: 技术债务清零 + AGENTS.md 原则沉淀

| # | 任务 | 路径 | 验收标准 |
|---|------|------|---------|
| Q1 | 更新 AGENTS.md：写入 P-2-0x/P-3-0x 原则 | `AGENTS.md` | 测试命名/import规范明确记录 |
| Q2 | TD-012: 标记 integration/domains/ 失败测试为 xfail | `tests/integration/domains/` | pytest 全套无 FAILED（xfail 不计） |
| Q3 | TD-013: MCP /synapse/hello HTTP 端到端测试 | `tests/integration/test_m9_synapse_http.py` | httpx.AsyncClient 测试真实端点 |
| Q4 | 更新 tech-debt-tracker.md | `docs/exec-plans/tech-debt-tracker.md` | TD-001~015 状态全更新 |
| Q5 | ≥ 12 测试验证 AGENTS.md 中的规范 | `tests/unit/test_m9_conventions.py` | import 规范/命名规范回归测试 |

### WS-R: 企业级 EU 多租户配额 (M9)

| # | 任务 | 路径 | 验收标准 |
|---|------|------|---------|
| R1 | Tenant 模型 | `nucleus/interfaces/tenant.py` | Tenant(id, name, eu_quota, eu_used) |
| R2 | TenantManager: 配额管理 | `nucleus/interfaces/tenant.py` | create/get/deduct_eu/check_quota |
| R3 | EU 配额强制执行 | `organs/D-Economy/organs/energy_ledger.py` | 超配额时 raise QuotaExceededError |
| R4 | `bos tenant list/create/info` CLI | `bin/bos_cli/tenant.py` | 多租户管理命令 |
| R5 | ≥ 15 测试 | `tests/unit/test_m9_tenant.py` | 配额扣减/超限/重置全覆盖 |

### WS-S: MemRL 自主进化增强 (M10)

| # | 任务 | 路径 | 验收标准 |
|---|------|------|---------|
| S1 | 增强 MemRL: 任务成功率 Q-value 更新 | `nucleus/M4/mem_rl.py` (读取现有) | learn() 基于 reward 更新 Q-table |
| S2 | 路由策略 RL: 联邦节点选择优化 | `organs/D-Gateway/organs/rl_router.py` | epsilon-greedy 路由，成功→reward+1 |
| S3 | 意图分类 RL 增强 | `nucleus/interfaces/intent_classifier.py` | 记录分类结果，低置信度→探索 |
| S4 | RL 统计看板 | `organs/D-Monitoring/rl_dashboard.py` | 显示 Q-table 热图 + 探索率 |
| S5 | ≥ 15 测试 | `tests/unit/test_m10_rl.py` | Q-value收敛/epsilon衰减/reward更新 |

### WS-T: 生态规模化 + 插件市场 CLI (M11)

| # | 任务 | 路径 | 验收标准 |
|---|------|------|---------|
| T1 | `bos plugin publish` | `bin/bos_cli/plugin.py` | 打包插件为 .bosplug 格式 |
| T2 | Plugin 沙箱 EU 扣减集成 | `nucleus/interfaces/plugin_sandbox.py` | execute 后自动扣减 EU |
| T3 | 第二个示例插件: `file_reader` | `plugins/examples/file_reader/` | 读取/搜索本地文件 |
| T4 | 插件市场 Mock API | `organs/D-Gateway/organs/plugin_market_api.py` | GET /market/plugins, POST /market/install |
| T5 | ≥ 15 测试 | `tests/unit/test_m11_ecosystem.py` | publish/sandbox-eu/file_reader/market API |

---

## Gate Review 验收标准

```
Phase 4 Gate Review:
  □ AGENTS.md 包含 P-2-01/P-2-02/P-3-01/P-3-02 原则
  □ pytest 全套无新 FAILED (integration/domains/ xfail标注)
  □ TenantManager.check_quota() 超限时正确拒绝
  □ RL router: 100次请求后Q-values有差异
  □ file_reader 插件可安装并搜索文件
  □ 总单元测试数 > 4450
  □ ruff 0 errors
```

---

## 阶段复盘

*待 Phase 4 完成后填写*
