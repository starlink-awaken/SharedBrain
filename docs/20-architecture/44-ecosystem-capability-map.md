---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Updated: '2026-05-24'
Authority: docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
Layer: L3
Domain: docs
Summary: Architecture companion for the ecosystem capability map SSOT used by Runtime Console productization.
Tags:
- architecture
- ecosystem
- capability-map
- control-plane
- registry
---

## 0. 形式化摘要 ≝

```logic
Document(SharedBrainEcosystemCapabilityMapV1) :
    Define(Goal)  : 把 ecosystem capability 的结构化真相与架构解释收敛成一个可复用的 control-plane companion
    Define(Scope) : capability entry, classification, integration shape, operator visibility, status
□ (Capability_Map_Useful ↔ future_surfaces_can_reuse_one_SSOT_without_reinventing_ecosystem_boundaries)
Constraint: "[!!] Keep project role maps and capability entries distinct"
```

## 🗺️ 位置与职责

本文件是 capability-map SSOT 的架构 companion：它解释 machine-readable registry 中每类 capability entry 的含义、边界和后续使用方式，但不替代 user-facing 的 product capability map。

## 📁 路由表

- ecosystem control-plane model：`43-ecosystem-control-plane-model.md`
- active program：`../99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- capability registry：`../99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- user-facing product capability map：`../01-users/02-core-concepts/product-capability-map.md`

## ✍️ 操作规范

- capability map 的最小单位是 **capability entry**，不是 project 名称本身。
- sibling project 的 project role map 继续留在 `43-ecosystem-control-plane-model.md`。
- user-facing capability family taxonomy 继续留在 `product-capability-map.md`。
- 新 surface 必须消费 registry，而不是私自复制第二份 capability 定义。

## 🔗 依赖关系

- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- 依赖 `docs/20-architecture/43-ecosystem-control-plane-model.md`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- 依赖 `docs/01-users/02-core-concepts/product-capability-map.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/44-ecosystem-capability-map.md
.venv/bin/python -m pytest tests/unit/test_ecosystem_capability_map.py -q --override-ini="addopts=" --timeout=60
```

## 📚 文档位置

- machine-readable SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- ecosystem control-plane model：`docs/20-architecture/43-ecosystem-control-plane-model.md`
- user-facing product capability map：`docs/01-users/02-core-concepts/product-capability-map.md`

## 🔄 如何更新本文件

- 当 classification、integration shape 或 operator visibility 语义变化时更新。
- 当 registry 扩到新的 sibling project 或新的 capability entry family 时同步更新。
- 修改后运行 `context_compiler --validate` 与 focused pytest。

# SharedBrain Ecosystem Capability Map

## 1. Why this exists

SharedBrain 现在已经有了 product positioning、active program 和 ecosystem role map，但后续 Runtime Console productization 还缺一层可以被测试、文档和未来 surface 共同复用的能力真相源。

这份 companion 文档配合 `20260524-ecosystem-capability-map.yaml` 解决这个问题：

- registry 负责结构化 truth
- 本文负责解释 capability entry 的语义和边界
- `product-capability-map.md` 继续负责 user-facing capability family taxonomy

## 2. Capability entry model

每个 capability entry 必须回答：

1. 它属于哪个 project？
2. 它在 SharedBrain 视角下属于哪种 classification？
3. 它通过什么 integration shape 被接入？
4. 操作员当前能否看到或操作它？
5. 它是 active、partial、planned 还是 historical？

这保证 capability entry 能同时服务于：

- future runtime console discovery
- control-plane verb design
- integration planning
- governance and maturity review

## 3. Classification semantics

- `runtime_kernel` — SharedBrain 自身持有的 canonical runtime capability
- `substrate` — 外部底座型能力
- `service` — 外部服务型接入
- `registry` — 外部目录/资产/注册表
- `operator_tool` — 面向操作员工作流的外部工具
- `method_engine` — 外部认知/执行方法引擎

## 4. Boundary rules

1. **Project role map != capability entry**
2. **User-facing capability families != machine-readable SSOT**
3. **Surface exposure != SharedBrain ownership**
4. **Planned capabilities must not be presented as live runtime truth**

## 5. Immediate use

这份 capability-map SSOT 是 `Runtime Console Productization for Ecosystem Control Plane` 的第一实施 slice 输入。后续 verbs taxonomy、operator journey 和 capability discovery surface 都应该从这里读取边界，而不是重新定义一套新的 ecosystem language。
