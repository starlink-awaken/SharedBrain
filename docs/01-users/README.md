---
Type: DomainNavigator
Status: ACTIVE
Decision: architecture-semantic-layer-contract-v1
Version: 1.1.0
Owner: '@Prime'
Updated: '2026-05-15'
Authority: docs/README.md
Layer: L1
Domain: docs/users
Summary: User documentation index for onboarding, usage, tutorials, and FAQ.
Tags:
  - users
  - index
  - onboarding
---

# User Documentation

Canonical onboarding starts at [仓库根目录 QUICKSTART.md](../../QUICKSTART.md).

The current first meaningful task is the SharedBrain-hosted research/result-home path.  
This user-docs router assumes the reader has entered through the family host, and now needs the next canonical step without losing the runtime-home/result-home continuation loop.

## 🗺️ 位置与职责

本页是 SharedBrain 的用户文档入口，负责把用户路由到 onboarding、核心概念、指南、教程和 FAQ。

## Route class

- **Truth / Canonical**: this page and the linked user docs below are the active user route.
- **Process / In Flight**: `docs/25-implementation/`, `docs/99-internal/`.
- **History / Compatibility**: `docs/30-user-guides/`, `docs/archive/`, `docs/beta/`.

## Canonical Source Map

| Topic | Canonical route | Supporting route | Historical / process route |
|---|---|---|---|
| Product | this page + [02-core-concepts/comprehensive-product-solution.md](02-core-concepts/comprehensive-product-solution.md) | [../../QUICKSTART.md](../../QUICKSTART.md) | `docs/99-internal/`, `docs/archive/` |
| Architecture | [../20-architecture/README.md](../20-architecture/README.md) | [../../ARCHITECTURE.md](../../ARCHITECTURE.md) | `docs/archive/`, `docs/99-internal/` |
| Operations | [../03-operations/README.md](../03-operations/README.md) | [../03-operations/runbook.md](../03-operations/runbook.md) | `docs/40-operations/` |
| FAQ | [04-faq/faq.md](04-faq/faq.md) | [04-faq/glossary.md](04-faq/glossary.md) | `docs/beta/`, `docs/archive/` |
| Governance / truth | [../04-releases/README.md](../04-releases/README.md) | [03-guides/role-ecosystem-packaging.md](03-guides/role-ecosystem-packaging.md) | `docs/25-implementation/`, `docs/99-internal/` |

## Role entry

- **New user**: [../../QUICKSTART.md](../../QUICKSTART.md) -> [01-getting-started/02-quick-start.md](01-getting-started/02-quick-start.md) -> [01-getting-started/03-first-task.md](01-getting-started/03-first-task.md)  
  Evidence: `analysis/wave5_evidence/S01_cli_init.log`
  Proof status: available
- **Governance owner**: [../04-releases/README.md](../04-releases/README.md) -> `docs/04-releases/_truth/`  
  Evidence: `analysis/wave5_evidence/S04_governance_flow.log`
  Proof status: available

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| [01-getting-started/](01-getting-started/01-installation.md) | 安装与 first success | 首次进入 SharedBrain-hosted first meaningful task |
| [02-core-concepts/README.md](02-core-concepts/README.md) | 产品定义、术语与能力地图 | 需要理解系统是什么 |
| [03-guides/](03-guides/cli-guide.md) | 日常使用与角色包装 | 已完成 first success 后 |
| [03-tutorials/README.md](03-tutorials/README.md) | 目标导向学习路径 | 需要按场景选路线 |
| [04-faq/faq.md](04-faq/faq.md) | 常见问题与术语 | 遇到问题时 |

## Recommended reading order

1. [01-getting-started/02-quick-start.md](01-getting-started/02-quick-start.md)
2. [01-getting-started/03-first-task.md](01-getting-started/03-first-task.md)
3. [02-core-concepts/comprehensive-product-solution.md](02-core-concepts/comprehensive-product-solution.md)
4. [Product Capability Map](02-core-concepts/product-capability-map.md)
5. [User Journeys and Stories](03-tutorials/user-journeys-and-stories.md)
6. [03-guides/comprehensive-user-guide.md](03-guides/comprehensive-user-guide.md)
7. [03-guides/cli-guide.md](03-guides/cli-guide.md)
8. [03-guides/role-ecosystem-packaging.md](03-guides/role-ecosystem-packaging.md)
9. [03-guides/canonical-routing-table.md](03-guides/canonical-routing-table.md)
10. [02-user-manual/user-manual.md](02-user-manual/user-manual.md)

## Sections

| Section | Entry | Purpose |
|---|---|---|
| Getting started | [01-getting-started/](01-getting-started/01-installation.md) | Install and run first successful workflow |
| Core concepts | [02-core-concepts/README.md](02-core-concepts/README.md) | Understand terminology and system model; use the [Product Capability Map](02-core-concepts/product-capability-map.md) for a capability taxonomy that is not a replacement overview |
| Guides | [03-guides/cli-guide.md](03-guides/cli-guide.md) | Practical day-to-day usage |
| Canonical docs routing | [03-guides/canonical-routing-table.md](03-guides/canonical-routing-table.md) | Canonical vs compatibility entrypoint mapping |
| Role + ecosystem packaging | [03-guides/role-ecosystem-packaging.md](03-guides/role-ecosystem-packaging.md) | Choose role-based command surfaces and read maturity-governed ecosystem guidance |
| Comprehensive docs | [02-core-concepts/comprehensive-product-solution.md](02-core-concepts/comprehensive-product-solution.md) · [03-guides/comprehensive-user-guide.md](03-guides/comprehensive-user-guide.md) | End-to-end product context and practical user playbook |
| Tutorials | [03-tutorials/README.md](03-tutorials/README.md) | Hands-on learning paths, including the [User Journeys and Stories](03-tutorials/user-journeys-and-stories.md) tutorial router |
| FAQ & glossary | [04-faq/faq.md](04-faq/faq.md) | Common problems and terms |

## I want to...

| Goal | Go to |
|---|---|
| Install the system | [01-getting-started/01-installation.md](01-getting-started/01-installation.md) |
| Complete first task | [01-getting-started/03-first-task.md](01-getting-started/03-first-task.md) |
| Use CLI effectively | [03-guides/cli-guide.md](03-guides/cli-guide.md) |
| Understand current product capabilities | [Product Capability Map](02-core-concepts/product-capability-map.md) |
| Choose the right path for my goal | [User Journeys and Stories](03-tutorials/user-journeys-and-stories.md) |
| Find canonical doc entrypoints | [03-guides/canonical-routing-table.md](03-guides/canonical-routing-table.md) |
| Pick the right role package | [03-guides/role-ecosystem-packaging.md](03-guides/role-ecosystem-packaging.md) |
| Build extensions as a user | [03-guides/extension-dev.md](03-guides/extension-dev.md) |
| Troubleshoot issues | [04-faq/faq.md](04-faq/faq.md) |

## Support

- Docs hub: [../README.md](../README.md)
- Discussions: <https://github.com/starlink-awaken/SharedBrain/discussions>
- Issues: <https://github.com/starlink-awaken/SharedBrain/issues>

## ✍️ 操作规范

- 用户入口只保留当前有效路径，不把 compatibility 页当并行真相源。
- role packaging、tutorials、FAQ 彼此互链，但不互相替代 SSOT。
- 需要治理真值时直接回指 `docs/04-releases/`。

## 🔗 依赖关系

- 上级入口：`docs/README.md`
- onboarding：`../../QUICKSTART.md`
- 治理入口：`../04-releases/README.md`
- 兼容入口：`../30-user-guides/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/01-users/README.md
python3 -m pytest tests/unit/test_product_docs_navigation.py tests/unit/test_user_journeys_and_stories_docs.py tests/unit/test_docs_role_entry_routing.py -q --tb=no
```

## 📚 文档位置

- getting started：`docs/01-users/01-getting-started/`
- core concepts：`docs/01-users/02-core-concepts/`
- guides：`docs/01-users/03-guides/`
- tutorials：`docs/01-users/03-tutorials/`
- faq：`docs/01-users/04-faq/`

## 🔄 如何更新本文件

- 新增用户主路线时更新 recommended reading 与路由表。
- canonical source map 变化时同步更新 `docs/README.md`。
- 修改后运行结构校验和用户入口聚焦测试。
