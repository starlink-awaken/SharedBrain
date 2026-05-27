---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Updated: 2026-05-27
Authority: docs/AGENTS.md
Layer: L1
Domain: docs/operations
Summary: Compatibility-only index for historical docs/40-operations routes that now hand off to the canonical operations router in docs/03-operations.
Tags:
  - compatibility
  - operations
  - router
---

# 40-operations Compatibility Index

This page is a **compatibility-only** navigator for historical `docs/40-operations/` links. It is **not the active operator router**. Use [../03-operations/README.md](../03-operations/README.md) as the canonical operations entrypoint.

## 🗺️ 位置与职责

- 本页仅保留旧公开路径的兼容入口，避免历史链接失效。
- 当前有效的运维主页与路由入口在 [../03-operations/README.md](../03-operations/README.md)。
- 本页不复制 active operations 内容，只负责把读者转到 canonical router 或兼容叶子页。

## 📁 路由表

| Compatibility route | Canonical route | 用途 |
|---|---|---|
| [42-deployment-guide.md](42-deployment-guide.md) | [../03-operations/deployment.md](../03-operations/deployment.md) | 部署入口兼容跳转 |
| [43-slo-baseline.md](43-slo-baseline.md) | [../03-operations/monitoring.md](../03-operations/monitoring.md) | SLO / 监控基线兼容跳转 |
| [46-health-check-guide.md](46-health-check-guide.md) | [../03-operations/health-check.md](../03-operations/health-check.md) | 健康检查兼容跳转 |
| [46-runbook.md](46-runbook.md) | [../03-operations/runbook.md](../03-operations/runbook.md) | runbook 兼容跳转 |
| [47-ops-governance-workflow.md](47-ops-governance-workflow.md) | [../03-operations/ops-governance-workflow.md](../03-operations/ops-governance-workflow.md) | 治理闭环兼容跳转 |
| [60-troubleshooting-guide.md](60-troubleshooting-guide.md) | [../03-operations/troubleshooting.md](../03-operations/troubleshooting.md) | 故障排查兼容跳转 |

## ✍️ 操作规范

- 新的运维入口、导航更新与 operator 路由调整，只修改 `docs/03-operations/`。
- `docs/40-operations/` 保持 compatibility-only，避免变成第二个 operations 首页。
- 兼容页只做相对链接与最短说明，不复制命令、runbook 步骤或治理正文。

## 🔗 依赖关系

- Canonical router: [../03-operations/README.md](../03-operations/README.md)
- Canonical runbook: [../03-operations/runbook.md](../03-operations/runbook.md)
- Canonical workflow: [../03-operations/ops-governance-workflow.md](../03-operations/ops-governance-workflow.md)
- Canonical troubleshooting: [../03-operations/troubleshooting.md](../03-operations/troubleshooting.md)

## ✅ 验证与测试

- `/Users/xiamingxing/Workspace/SharedBrain/.venv/bin/python -m pytest tests/unit/test_operations_router_compatibility_boundaries.py::test_40_operations_readme_stays_compatibility_only_and_points_to_canonical_router tests/unit/test_public_docs_quality.py tests/unit/test_docs_role_entry_routing.py -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
- `/Users/xiamingxing/Workspace/SharedBrain/.venv/bin/python organs/D-Logos/organs/context_compiler.py --validate docs/40-operations/README.md`
- `/Users/xiamingxing/Workspace/SharedBrain/.venv/bin/python -m pytest tests/unit/test_public_docs_quality.py::test_compatibility_docs_redirect_to_canonical_pages_without_command_duplication -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`

## 📚 文档位置

- Canonical operations router: `docs/03-operations/README.md`
- Compatibility index: `docs/40-operations/README.md`
- Compatibility leaf docs: `docs/40-operations/42-deployment-guide.md`, `docs/40-operations/43-slo-baseline.md`, `docs/40-operations/46-health-check-guide.md`, `docs/40-operations/46-runbook.md`, `docs/40-operations/47-ops-governance-workflow.md`, `docs/40-operations/60-troubleshooting-guide.md`

## 🔄 如何更新本文件

- 先确认 canonical 变更已在 `docs/03-operations/` 落地。
- 再检查本页路由表是否仍准确指向对应 canonical 页面。
- 修改后仅运行兼容索引相关校验；除非验证明确指出叶子页失配，否则不要扩展到 leaf redirect 重写。
