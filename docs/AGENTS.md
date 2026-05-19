---
Type: DomainNavigator
Layer: L0
Domain: docs
Status: ACTIVE
Updated: 2026-05-14
Authority: 3
Compiled-From: []
Keywords: [docs, navigation, ssot, process-docs, result-docs]
---

# docs/ — Machine-facing Documentation Navigator

## 🗺️ 位置与职责

本文件是 `docs/` 域的**机器侧导航与治理入口**；人类读者入口是 `docs/README.md`。

## 📁 路由表

| Path group | Class | Audience | Notes |
|---|---|---|---|
| `00-overview/` | Result docs | Human-first | Overview and onboarding entry set |
| `01-users/` | Result docs | Human-first | User-facing guides and manuals |
| `02-developers/` | Result docs | Human-first | Developer-facing references |
| `03-operations/` | Result docs | Human-first | Canonical operations docs |
| `04-deploy/` | Result docs | Human-first | Deployment-specific docs |
| `04-releases/` | Result docs | Human-first | Release notes and changelog bridges |
| `05-agents/` | Result docs | Human-first | Agent usage guides for maintainers |
| `10-strategy/` | Process docs | Human + machine | Compatibility strategy route |
| `20-architecture/` | Result docs | Human + machine | Canonical architecture packet |
| `25-implementation/` | Process docs | Machine-first | Implementation plans/milestones |
| `30-user-guides/` | Compatibility docs | Human-first | Compatibility user-guides path |
| `40-operations/` | Compatibility docs | Human-first | Legacy operations compatibility path |
| `50-reference/` | Result docs | Human + machine | Reference-style canonical docs |
| `60-api/` | Result docs | Human + machine | API references |
| `70-community/` | Result docs | Human-first | Community/contribution docs |
| `90-internal/` | Result docs (internal) | Human + machine | Accepted internal outcomes |
| `99-internal/` | Process docs | Machine-first | In-flight execution context |
| `CODEMAPS/` | Process docs | Machine-first | Generated/maintained code maps |
| `adr/` | Process docs | Human + machine | Architecture decision records workspace |
| `archive/` | Historical docs | Human + machine | Historical snapshots and legacy material |
| `beta/` | Historical docs | Human + machine | Beta/experimental documentation |
| `knowledge/` | Process docs | Machine-first | Knowledge curation workspace |
| `plans/` | Process docs | Machine-first | Planning workspace |
| `reports/` | Process docs | Machine-first | Reporting workspace |
| `research/` | Process docs | Machine-first | Research workspace |
| `superpowers/` | Process docs | Machine-first | Skill/spec process artifacts |
| Repo-root `AGENTS.md` | Runtime governance | Machine-first | Canonical execution constraints for agents |

## ✍️ 操作规范

- 文档链接统一使用相对路径。
- 严禁将过程记录直接写入结果文档目录。
- 过程文档升格为稳定结论时，先迁移/汇总到结果目录，再将过程稿标注为历史上下文。
- 保持人机入口分离：
  - human: `docs/README.md`
  - machine: repo-root `AGENTS.md` + `docs/AGENTS.md`

## 🔗 依赖关系

1. Repo constraints and architecture law: `AGENTS.md`, `ARCHITECTURE.md`
2. Docs routing/governance: this file (`docs/AGENTS.md`)
3. Topic SSOT (example): `docs/25-implementation/milestones/tech-debt-tracker.md`
4. Process snapshots (`99-internal/`, `plans/`, `reports/`) are non-SSOT unless explicitly promoted

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/AGENTS.md
.venv/bin/python -m pytest tests/unit/test_public_docs_quality.py -q
```

## 📚 文档位置

- 人类入口：`docs/README.md`
- 过程文档入口：`docs/99-internal/README.md`
- 结果文档入口：`docs/90-internal/README.md`

## 🔄 如何更新本文件

- 新增/调整文档目录边界时，同步更新路由表与依赖关系。
- 发生 SSOT 归属变化时，必须显式更新“依赖关系”段落。
- 修改后运行本文件中的验证命令。
