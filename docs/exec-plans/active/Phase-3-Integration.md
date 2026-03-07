---
Type: ExecutionPlan
Status: IN_PROGRESS
Phase: 3
Milestones: M6, M7, M8
Owner: '@Forge'
Reviewers: '@Prime, @Nyx, @Guardian'
Created: 2026-03-07
Version: 1.0.0
Summary: "Phase 3 — 联邦端到端集成 + 插件生态打通 + 性能可观测性"
---

# Phase 3: 端到端集成与生态打通 (Integration & Ecosystem)

> **北极星指标**: *「Phase 2 的所有组件形成可运行的完整系统：两节点握手可工作，插件可安装可运行，系统全面可观测」*  
> **Epoch 目标**: 组件就绪 → 系统可用

---

## 阶段概述

Phase 2 交付了所有组件的实现，但存在关键集成缺口：
- Synapse Link 握手端点未注册到 MCP server（TD-009）
- 握手无 SOVEREIGN_KEY 鉴权（TD-008）
- 无跨模块集成测试框架
- 插件系统缺乏端到端流程验证

Phase 3 修复这些缺口，使系统从「组件就绪」进化到「系统可用」。

---

## Workstream 分解

### WS-M: Synapse Link MCP 集成 + 鉴权 (M6)

| # | 任务 | 路径 | 验收标准 |
|---|------|------|---------|
| M1 | `/synapse/hello` + `/synapse/ping` 注册到 mcp_server dispatcher | `organs/D-Gateway/organs/mcp_server.py` | MCP server 响应 /synapse/* 请求 |
| M2 | SOVEREIGN_KEY HMAC 签名验证 | `organs/D-Gateway/organs/synapse_link.py` | 非法签名握手拒绝 401 |
| M3 | P2PDiscovery → SynapseLink bridge | `organs/D-Gateway/organs/p2p_discovery.py` | UDP 发现的节点自动加入 SynapseLink |
| M4 | TD-011 修复: federation.db 目录预创建 | `organs/D-Economy/organs/federation_ledger.py` | 首次启动无 FileNotFoundError |
| M5 | ≥ 15 集成测试 | `tests/unit/test_m6_synapse_mcp.py` | 端到端握手 + MCP工具验证 |

### WS-N: Integration Test 框架 (M6)

| # | 任务 | 路径 | 验收标准 |
|---|------|------|---------|
| N1 | `tests/integration/` 目录 + conftest | `tests/integration/conftest.py` | 集成测试可独立运行 |
| N2 | 联邦节点模拟器 (mock 两节点) | `tests/integration/fixtures/federation.py` | 两节点互相握手 |
| N3 | 端到端 bos federation 场景测试 | `tests/integration/test_federation_e2e.py` | connect→handshake→status→disconnect |
| N4 | 插件端到端测试 | `tests/integration/test_plugin_e2e.py` | install→load→execute→remove |
| N5 | CI/CD 集成测试钩子 | `pyproject.toml` | `pytest tests/integration/` 可运行 |

### WS-O: Plugin Market 原型 (M7)

| # | 任务 | 路径 | 验收标准 |
|---|------|------|---------|
| O1 | Plugin Registry YAML | `config/plugin_registry.yaml` | 列出官方插件 + 安装 URL |
| O2 | `bos plugin search` | `bin/bos_cli/plugin.py` | 按名称/能力搜索插件 |
| O3 | 示例插件: `web_search` | `plugins/examples/web_search/` | 可安装、可执行的示范插件 |
| O4 | Plugin 版本管理 | `nucleus/interfaces/plugin_loader.py` | 检测版本冲突，支持升级 |
| O5 | ≥ 12 测试 | `tests/unit/test_m7_plugin_market.py` | 搜索/版本/示例插件全覆盖 |

### WS-P: 性能与可观测性 (M8)

| # | 任务 | 路径 | 验收标准 |
|---|------|------|---------|
| P1 | 端到端延迟 benchmark | `tests/benchmarks/test_latency.py` | LLM ask < 200ms (mock), 联邦路由 < 50ms |
| P2 | 分布式 trace ID 注入 | `nucleus/interfaces/trace_context.py` | 跨模块 X-Trace-ID 传播 |
| P3 | SLO 仪表盘面板 | `organs/D-Monitoring/slo_dashboard.py` | 99th percentile latency 实时显示 |
| P4 | `bos health --verbose` | `bin/bos_cli/main.py` | 显示所有组件健康状态 + 延迟 |
| P5 | ≥ 12 测试 | `tests/unit/test_m8_observability.py` | trace ID / SLO 计算验证 |

---

## Gate Review 验收标准

```
Phase 3 Gate Review:
  □ /synapse/hello + /synapse/ping 通过 MCP server 可访问
  □ SOVEREIGN_KEY 验证: 非法请求被拒绝
  □ tests/integration/ 目录存在且可运行
  □ 示例插件 web_search 可安装并执行
  □ bos health --verbose 展示所有组件状态
  □ 总测试数 > 4400
  □ 所有新文件 ruff 0 错误
```

---

## 阶段复盘 (Phase Retrospective)

*待 Phase 3 完成后填写*

### What Went Well
> —

### What Needs Improvement
> —

### Tech Debt 新增项
> —

### Phase 4 校准建议
> —
