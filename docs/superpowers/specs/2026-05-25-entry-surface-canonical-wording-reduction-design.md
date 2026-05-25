---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-25
Updated: '2026-05-25'
Layer: L2
Domain: product-strategy
Summary: Design for reducing repeated runtime-home and result-home narrative across the root and user-facing entry surfaces while leaving operations-specific surfaces for a later wave.
---

# SharedBrain Entry Surface Canonical Wording Reduction Design

## 🗺️ 位置与职责

本设计定义 architecture packet reduction 之后的下一轮减法：先收敛 **entry surfaces**，也就是用户最容易看到的四个入口面：

- `README.md`
- `QUICKSTART.md`
- `docs/README.md`
- `docs/01-users/README.md`

目标不是改写 SharedBrain 主线，而是让这四个入口面不再重复承担同一段 runtime-home / result-home narrative。

## 📁 路由表

- root product entry：`../../../README.md`
- root quickstart：`../../../QUICKSTART.md`
- human docs hub：`../../../docs/README.md`
- user docs router：`../../../docs/01-users/README.md`
- architecture packet：`../../../docs/20-architecture/README.md`
- active program：`../../../docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## ✍️ 操作规范

- 本轮只处理 **entry surfaces**，不同时重写 `docs/03-operations/*`。
- 每个入口面只回答一个主问题；如有重复，只保留在离入口最近、职责最稳的那一层。
- 继续保持 `runtime-home -> result-home -> continue loop` 主线，但不同入口面使用不同粒度。
- 不改变现有 canonical route，只做 wording / boundary reduction。

## 🔗 依赖关系

- 依赖 `docs/20-architecture/50/51/52/54` 已经压清的职责边界。
- 依赖 `test_runtime_home_surface_convergence.py` 对主线措辞的守卫。
- 依赖 `test_product_docs_navigation.py` 与 `test_docs_role_entry_routing.py` 对 hub/router 结构的守卫。

## 1. Problem

当前 entry surfaces 都已经朝同一条主线收敛，但还有两类重复：

1. **定位重复**
   - `README.md`、`docs/README.md`、`docs/01-users/README.md` 都在解释 SharedBrain 是 family host / runtime-home / result-home continuation surface。
2. **引导重复**
   - `README.md`、`QUICKSTART.md`、`docs/01-users/README.md` 都在承担 “first meaningful task 从哪里开始、完成后去哪儿” 的引导。

这会带来两个问题：

- 入口越多，读者越难判断哪一页是 **定位页**、哪一页是 **命令入口**、哪一页是 **路由页**
- 后续再做 operations/user guide 的跨层减法时，容易继续把同一句产品主线复制到更多 surface

## 2. Scope assumption

用户此轮未在线回复，我按默认推荐继续，采用：

> **entry surfaces first**

也就是：本轮只做 root + docs hub + user router 的入口减法，operations surfaces 留到下一轮。

## 3. Approaches considered

### Approach A — Keep all four entry surfaces, sharply reduce wording overlap (**recommended**)

- `README.md` 保留 family/product positioning
- `QUICKSTART.md` 保留 shortest first-success path
- `docs/README.md` 保留 human docs route map
- `docs/01-users/README.md` 保留 user-docs route and reading order

**优点：**

- 最小破坏，不改变现有入口数量
- 可复用现有测试和导航结构
- 最适合为下一轮 operations/docs 减法提供稳定入口边界

**缺点：**

- 文件数不变，必须靠更严格 wording discipline 才能避免回潮

### Approach B — Fold `docs/01-users/README.md` into `docs/README.md`

- docs hub 同时承担 human docs 总入口和 user route
- 用户页降为二级目录索引

**优点：**

- 入口更少

**缺点：**

- 会把 docs hub 与 user hub 两种粒度重新揉在一起
- 破坏当前 role-based routing 结构

### Approach C — Make `README.md` the only narrative entry and demote other pages to pure navigation

- 所有 narrative 主线都集中到 repo root
- 其他页只留 link tables

**优点：**

- 最强单点叙事

**缺点：**

- repo root 负担过重
- docs hub 与 user router 会失去必要的 audience-specific context

## 4. Design decision

采用 **Approach A**。

下一轮不减少文件数，先减少 **重复叙事责任**。原则是：每个入口面只保留它那一跳必须说的话，其余通过更短的桥接句和 canonical links 解决。

## 5. Target responsibility split

### 5.1 `README.md`

主问题：

> SharedBrain 在 family 中是什么，为什么用户默认会进入这里？

保留内容：

- family/product positioning
- SharedBrain 是 family-aware runtime console / operator home / default path host 的高层一句话说明
- one canonical next step：进入 `QUICKSTART.md`

应弱化/移出：

- 过细的 first-success command chain
- docs router 粒度的 role-entry tables
- user reading-order 叙述

### 5.2 `QUICKSTART.md`

主问题：

> 用户刚 clone 仓库时，最短 first-success 命令链是什么？

保留内容：

- prerequisites / installation / verification
- canonical command chain
- result-home completion point
- safe next actions after first success

应弱化/移出：

- family/product positioning 的长段解释
- docs hub / user router 的导航式重复介绍

### 5.3 `docs/README.md`

主问题：

> 人类读者进入 docs 后，按角色和主题应该走哪条 canonical route？

保留内容：

- role-based route map
- canonical source map
- truth/process/history boundary labels
- route-to-route handoff

应弱化/移出：

- 与 root README 重复的产品定位段落
- 与 QUICKSTART 重复的命令链
- 与 user router 重复的 reading-order narrative

### 5.4 `docs/01-users/README.md`

主问题：

> 已经进入用户文档后，接下来按 onboarding / concepts / guides / tutorials 应该怎么走？

保留内容：

- user route map
- recommended reading order
- “I want to...” mapping
- user-only canonical source map

应弱化/移出：

- repo-root positioning 复述
- docs-hub 级别的角色总路由
- 对 operations / governance 的过度解释

## 6. Editing strategy

本轮只做三类动作：

1. **缩短定位句**
   - root README 保留最上层定位；其余入口面只保留一到两句桥接。
2. **收紧下一跳**
   - 每页只指向一个最主要的下一跳，不把多个同层入口都写成同等首选。
3. **补 focused guardrails**
   - 让测试开始区分：
     - product positioning
     - first-success command path
     - docs route map
     - user reading order

## 7. Non-goals

- 不重写 `docs/03-operations/*`
- 不修改 architecture packet
- 不改 CLI 命令或 runtime behavior
- 不处理 machine docs / AGENTS routing

## 8. Success criteria

本轮完成后，读者应能快速回答：

1. 为什么 `README.md` 是定位入口，而不是 first-success manual
2. 为什么 `QUICKSTART.md` 是命令入口，而不是 docs hub
3. 为什么 `docs/README.md` 是人类 docs 总路由，而不是产品定位页
4. 为什么 `docs/01-users/README.md` 是 user-docs router，而不是 repo root 的镜像

同时应满足：

- 四个入口面继续共享同一条主线
- 但不再大段重复同一段 narrative
- focused tests 能抓住入口职责漂移

## 9. Validation

应重点使用的现有守卫：

- `tests/unit/test_runtime_home_surface_convergence.py`
- `tests/unit/test_product_docs_navigation.py`
- `tests/unit/test_docs_role_entry_routing.py`

本轮可能需要新增更细的职责边界断言，但应优先复用这些现有入口守卫。

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/superpowers/specs/2026-05-25-entry-surface-canonical-wording-reduction-design.md
```

## 📚 文档位置

- spec：本文件
- target surface：`README.md`
- target surface：`QUICKSTART.md`
- target surface：`docs/README.md`
- target surface：`docs/01-users/README.md`

## 🔄 如何更新本文件

- 如果下一轮决定把 operations surfaces 合并进来，先更新 scope assumption 与 non-goals
- 如果入口面 canonical route 变化，先更新 target responsibility split
- 修改后重新执行 `context_compiler --validate`
