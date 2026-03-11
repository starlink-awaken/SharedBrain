---
Type: Index
Status: ACTIVE
Layer: L4
Summary: Technical debt register — tracked items of known technical debt with priority and resolution path.
Authority: docs/AGENTS.md
---

# Technical Debt Register

Tracks known technical debt in SharedBrain. Each entry describes the debt, its impact, and the planned resolution.

## Schema

| Field | Description |
|-------|-------------|
| ID | `DEBT-NNNN` |
| Area | Component or subsystem affected |
| Description | What the debt is and why it exists |
| Impact | LOW / MEDIUM / HIGH / CRITICAL |
| Resolution | Planned approach to resolve |
| Owner | Agent or team responsible |
| Due | Target sprint or milestone |

## Active Debt

| ID | Area | Description | Impact | Resolution | Owner | Due |
|----|------|-------------|--------|------------|-------|-----|
| DEBT-20260311-001 | CLI Contract | `status`、`task list`、`memory query` 等命令的离线/daemon 边界与文档存在漂移 | CRITICAL | 建立命令能力矩阵并以契约测试锁定 | Stream A | M2 |
| DEBT-20260311-002 | Status Trust | `bos status` 曾用估算值展示 `tests passing`，损伤指标可信度 | HIGH | 只展示真实探针或未验证状态 | Stream A | M1 |
| DEBT-20260311-003 | Test Isolation | `TraceProvider`、SQLite、本地脏库与 collect-only 副作用穿透测试环境 | CRITICAL | 惰性初始化 + sandbox 路径收敛 + fixture 重置 | Stream B | M2 |
| DEBT-20260311-004 | Import Topology | `sys.path.insert` 存量过高且 `D-*` 包名阻断 whole-repo mypy | HIGH | 收敛包入口并减少路径注入 | Stream C | M3 |
| DEBT-20260311-005 | Verification Trust | 核心 CLI 路径缺少稳定、真实的契约级回归套件 | HIGH | 建立核心命令矩阵测试并纳入 gate | Stream D | M2 |

## Resolved Debt

*(Move resolved items here with resolution date and PR/commit reference.)*
