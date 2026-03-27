---
Type: ModuleNavigator
Layer: L2
Domain: organs
Module: D-Genesis
Status: ACTIVE
Updated: 2026-03-26
Authority: 3
Compiled-From: [README.md]
Keywords: [genesis, bootstrap, evolution, organ-lifecycle, archetype, differentiation, spawn]
---

# 🌱 D-Genesis — 创世引导域 (Organ Lifecycle & Evolution)

## ⚡ 快查

- 孵化新器官 → `organs/differentiator.py` 或 `organs/genesis_engine.py`
- 原型萃取/演化 → `organs/archetype_extractor.py`
- 系统自举流程 → `organs/bootstrap/`
- 查看器官生命周期 → `ARCHITECTURE.md`

## 🗺️ 位置与职责

> D-Genesis 是 B-OS 的创世引导域，负责管理器官的完整生命周期（注册→孵化→健康检查→销毁），并提供系统自主进化的演化脚手架，确保新能力安全生长。

**位置**: `organs/D-Genesis/`
**Layer**: L3 — Domain Organ
**Constraint**: `[!!] REALIZED_SUBSTANCE` — 所有创世操作必须产生可验证的实质结果，禁止空洞初始化。

---

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `organ_incubator.py` | 器官生命周期核心管理器（注册/孵化/健康检查/销毁） | 注册新器官类、实例化器官、查询健康状态、销毁器官时 |
| `ego_engine.py` | **自我意识引擎**：提供生存动机、资源感知与自愈决策 | 评估系统内稳态、生成自主愿景、触发基于失败模式的自修复时 |
| `life_compiler.py` | 生命编译器，将器官描述编译为可执行实例 | 从声明式描述动态构建器官时 |
| `queen_system.py` | 蜂后模板控制面与孵化 façade | 需要从模板库批量孵化节点与蜂巢时 |
| `evolution_forge.py` | 进化熔炉，驱动器官版本演化 | 触发器官能力升级或结构重构时 |
| `gene_stitcher.py` | 基因拼接器，组合多个器官特征 | 创建混合型器官（多特征融合）时 |
| `assembler.py` | 装配器，将组件组装成完整器官 | 执行多步骤器官组装流程时 |
| `autonomous_evolver.py` | 自主进化器，无监督自动优化器官 | 系统后台自动演化任务时 |
| `learning_orchestrator.py` | 学习编排器，协调强化学习流程 | 启动多轮器官学习周期时 |
| `reinforcement_learning_engine.py` | 强化学习引擎，实现 RL 核心算法 | 执行 RL 训练循环时 |
| `meta_learning_engine.py` | 元学习引擎，学习如何学习 | 跨器官迁移学习、少样本适应时 |
| `exploration_engine.py` | 探索引擎，引导系统探索未知能力空间 | RL 策略需要探索新行为时 |
| `performance_scorer.py` | 性能评分器，量化器官运行质量 | 评估器官健康分数和进化适应度时 |
| `archetype_extractor.py` | 原型提取器，从现有器官提炼设计模式 | 识别器官通用架构模式时 |
| `archetype_writer.py` | 原型写入器，将提炼的模式持久化 | 保存器官原型模板时 |
| `crystallization_gate.py` | 结晶化门控，判断知识是否可以固化 | 决定是否将学习结果写入基因组时 |
| `phagocyte.py` | 吞噬细胞，消化并吸收外部能力 | 集成外部模块或第三方能力时 |
| `primordial_toolkit.py` | 原始工具集，最基础的创世工具 | 需要最底层创世原语时 |
| `code_quality_checker.py` | 代码质量检查器，基于 AST 提取类型标注/长函数/文档字符串/裸 `except` 候选项 | 进化循环需要规则化扫描目标模块并生成演化候选时 |
| `doc_evolution_helper.py` | 文档进化助手，自动更新模块文档 | 器官演化后同步更新文档时 |
| `refactoring_engine.py` | 重构引擎，执行代码结构重组 | 触发自动代码重构时 |
| `memrl/` | 记忆强化学习子模块 | 需要带长期记忆的 RL 时 |
| `models/` | D-Genesis 域数据模型 | 序列化创世/进化状态时 |
| `services/` | 服务层（高阶业务编排） | 对外提供创世服务 API 时 |
| `utils/` | 工具函数集 | 通用创世辅助操作时 |
| `organs/adapters/` | 外部系统适配器（预留扩展） | 集成外部创世服务时 |
| `organs/core/` | 核心逻辑（预留扩展） | 下沉核心创世算法时 |
| `data/` | 静态创世配置（器官模板、原型数据） | 加载预定义器官模板时 |
| `rules/` | 域特定规则（进化约束、结晶化规则） | 应用进化边界规则时 |
| `data/db/organs/genesis/learning_orchestrator.db` | 学习编排器状态数据库 | 持久化学习任务、策略与会话时 |

---

## ✍️ 操作规范

### 器官生命周期状态机

```
[start] ──register()──► REGISTERED
                              │
                       incubate()│
                              ▼
                         INITIALIZING
                         /          \
          success ──────/            \──── exception
                       ▼              ▼
                    RUNNING         FAILED
                       │
                  dispose()│
                       ▼
                   DISPOSED
```

### 命名规范

- 所有 Python 模块：`snake_case`，必须包含模块 docstring，含 `Contracts` 部分
- 器官 ID：`{domain}_{name}_{version}`（如 `d_genesis_incubator_v2`）
- 进化版本：语义化版本（`v{major}.{minor}.{patch}`）
- 原型标识符：`archetype_{domain}_{pattern}`
- 数据文件：位于 `data/` 目录，JSON 格式

### 约束

| 约束 | 规则 |
|------|------|
| **REALIZED_SUBSTANCE** | 所有 `incubate()` 调用必须返回可验证的活跃实例 |
| **健康验证** | 孵化后必须调用 `health_check()`，FAILED 状态禁止服务 |
| **生命周期钩子** | 器官必须实现 `initialize()` 和 `stop()`/`dispose()` 钩子 |
| **结晶化门控** | 学习结果写入基因组前必须通过 `crystallization_gate.py` 评估 |
| **进化隔离** | 进化实验在 `.runtime/workspaces/` 隔离环境中执行，不污染生产 |
| **原子注册** | 器官注册必须原子性，注册失败不留残留状态 |

---

## 🔗 依赖关系

- **依赖于**:
  - `nucleus/Z-Spore/` — 系统初始激活，提供创世种子
  - `nucleus/Z-Core/` — 核心原语与基础类型
  - `organs/D-Immunity/` — 新器官孵化前须通过安全检查
  - `organs/D-Economy/` — 进化操作消耗 EU 能量单位
- **被依赖于**:
  - `conductor/` — 编排层通过 D-Genesis 动态创建新器官
  - `nucleus/Z-Spore/` — 使用 D-Genesis 完成自举后续阶段
  - 所有动态创建的 D-* 域器官
- **对外接口**:
  - `organ_incubator.py` — 器官生命周期管理主 API
  - `evolution_forge.py` — 触发器官演化 API
  - `ego_engine.py` — 自我意识与内稳态决策 API
  - BOS-URI: `bos://genesis/incubator/*`, `bos://genesis/evolution/*`, `bos://genesis/ego/*`

---

## 📐 标准器官模式

所有 D-* 域遵循相同的目录结构：

```
D-Genesis/
├── __init__.py              ← 导出域主类（OrganIncubator）
├── organ_incubator.py       ← 生命周期管理核心
├── organs/                  ← 内部实现子模块
│   ├── adapters/            ← 外部系统适配器（预留）
│   ├── core/                ← 核心逻辑（预留扩展）
│   └── services/            ← 服务层（预留扩展）
├── data/                    ← 静态配置（器官模板、原型库）
├── rules/                   ← 域特定规则（进化边界、结晶条件）
└── README.md                ← 人类可读文档
```

---

## ✅ 验证与测试

```bash
python3 -m pytest tests/unit/organs/D-Genesis/ -q --override-ini="addopts=" --timeout=60
```

**关键测试场景**:
- `OrganIncubator` 完整状态机流转（REGISTERED → RUNNING → DISPOSED）
- 孵化失败时状态正确置为 FAILED，不残留脏状态
- `health_check()` 对健康和不健康器官的准确判断
- 进化操作在隔离沙盒中执行，不污染生产状态
- 结晶化门控：低质量学习结果被正确拒绝

---

## 📚 文档位置

- `organs/D-Genesis/README.md` — 完整 API 参考、状态机图和快速开始
- `organs/D-Genesis/organs/memrl/` — 记忆强化学习专项文档
- `docs/` — B-OS 器官生命周期架构文档

---

## 🔄 如何更新本文件

新增演化机制时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate organs/D-Genesis/AGENTS.md`
