---
Type: ModuleNavigator
Layer: L0
Domain: nucleus
Module: Z-Spore
Status: ACTIVE
Updated: 2026-03-07
Authority: 2
Compiled-From: []
Keywords: [Z-Spore, DNA, archetypes, bootstrap, engine, Worker, Tool, Cell, Organ]
---

# 🌌 Z-Spore — 生命起源种子 (The Omega Seed)

## ⚡ 快查

- 查看/修改系统公理 DNA → `dna/`
- 新增/修改 Worker 原型 → `archetypes/workers/`
- 新增/修改 Tool 原型 → `archetypes/synapses/`
- 修改系统引导引擎 → `engine/`
- ⚠️ DNA 文件命名严格遵循 `R0-ACT-SYS-{分类}{序号}-{版本}_{描述}.md`

## 🗺️ 位置与职责

> `Z-Spore/` 是 SharedBrain B-OS 的 **Single Source of Truth (SSOT)**，系统的物理源头与智慧母库。它包含定义系统运行规则的 DNA、沉淀最佳实践的 Archetype 原型库、驱动全系统运行的 34 个引擎模块、以及系统创世的唯一物理入口 `bootstrap.py`。所有物理结构、逻辑公理和智慧原型均源于此。

---

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `dna/` | 公理层：20+ 核心基因，定义系统存在论与运行规则（`R0-ACT-SYS-*` 命名） | 查阅/修改 DNA 规则；修改需沙盒验证（`mutation_validator.py`） |
| `archetypes/` | 原型层：100+ 文明蓝图（Genes, Cells, Organs, Subsystems, Life, Consciousness）| 添加新 Archetype；由 `ArchetypeDistiller` 自动从运行时萃取 |
| `engine/` | 动力层：34 个核心 Python 模块（6 类：core, workers, adapters, telemetry, services, utils）| 修改 Agent 行为、LLM 适配、遥测指标、任务管理、工具函数 |
| `init/` | 底座层：`BaseMembrane`（物理沙盒）、`Bootloader`、`genesis.py`（系统创世）| 修改沙盒约束、系统初始化序列 |
| `membrane/` | 膜层：`MembraneValidator`, `TriggerEngine`, `AuditLogger` | 修改膜协议实现、触发器逻辑、审计记录 |
| `bootstrap.py` | 萌发点：系统创世的**唯一物理入口** | 修改系统启动序列（高风险，需沙盒验证）|
| `gene_stitcher.py` | 基因缝合器：MEMRL Q 策略 → RFC 自治进化管道桥接器 | 修改自动演化策略 |
| `README.md` | Z-Spore 完整门户文档 | 了解 Z-Spore 架构与各子系统 |

### engine/ 模块分类速查

| 类别 | 代表模块 | 何时修改 |
|------|----------|---------|
| `core/` | `agent_daemon_base`, `cognitive_bus`, `membrane_gateway` | 修改 Agent 基类、认知总线 |
| `workers/` | `universal_worker`, `copilot_worker`, `gemini_worker` | 添加/修改 Worker 实现 |
| `adapters/` | `llm_adapter`, `synapse_hub`, `a2a_protocol` | 接入新 LLM、修改 P2P 协议 |
| `telemetry/` | `health_check`, `metrics`, `leviathan_dashboard` | 修改健康检查、监控指标 |
| `services/` | `task_manager`, `uri_router`, `archetype_distiller` | 修改任务管理、路由、原型萃取 |
| `utils/` | `rwlock`, `env_resolver`, `mutation_validator` | 修改工具函数、环境解析、突变验证 |

---

## ✍️ 操作规范

### 命名规范
- DNA 规则文件: `R{tier}-ACT-{domain}-{id}_{name}.md`
- Archetype 文件: `{category}/{Name}.md` 或 `{Name}.py`
- Engine 模块: `snake_case.py`（当前均在 `engine/` 根层，保持导入兼容性）
- 测试文件: `test_{module_name}.py`

### 添加新 Archetype 流程
1. 确定类别（Genes / Cells / Organs / Subsystems / Life / Consciousness）
2. 在 `archetypes/{category}/` 创建文件，遵循现有模板格式
3. （可选）通过 `engine/archetype_distiller.py` 自动从运行时资产萃取
4. 在 `dna/` 中注册对应 DNA 条目（如适用）

### 修改 DNA 规则流程
1. **必须先**在沙盒中验证: `python3 nucleus/Z-Spore/engine/mutation_validator.py --check {rule_file}`
2. 修改 `dna/{rule_file}`，遵循 Holographic Metadata 格式（YAML front-matter）
3. 运行影子空间验证确保系统一致性
4. 提交前在 `Z-Core/L2-Law/` 同步 RFC（如影响跨域规则）

### 修改 bootstrap.py 注意事项
- **高风险操作** — bootstrap.py 是系统创世唯一入口
- 必须在隔离环境中测试（不要直接在生产环境运行）
- 修改后必须运行: `python3 nucleus/Z-Spore/bootstrap.py --dry-run`

### 约束
- Z-Spore **不得** import 任何 `organs/D-*` 模块（单向依赖）
- Z-Spore **不得** import `bos_daemon.*` 或 `conductor.*`
- 所有对 `dna/` 的写操作必须经过 `mutation_validator.py` 沙盒检查
- `engine/` 中的模块保持在根层（不要移动到子目录，会破坏现有 import）
- `BaseMembrane`（`init/`）的沙盒钩子（`sys.addaudithook`）不得被绕过或移除

---

## 🔗 依赖关系

- **依赖于**: `nucleus.Z_Core`（读取 L0-Genome 公理）, Python 标准库, `requirements/core.txt`
- **被依赖于**: `nucleus/Z-Microkernel/`（动力层）, `organs/D-*`（继承 `BaseMembrane`）, `bos_daemon/`（创世启动）
- **对外接口**:
  - `nucleus.Z_Spore.engine.agent_daemon_base.AgentDaemonBase` — Agent 基类
  - `nucleus.Z_Spore.engine.uri_router.URIRouter` — URI 路由
  - `nucleus.Z_Spore.init.BaseMembrane` — 沙盒基类（所有 Organ 必须继承）
  - `nucleus.Z_Spore.bootstrap.bootstrap()` — 系统创世入口

---

## ✅ 验证与测试

```bash
# 运行 Z-Spore 单元测试
python3 -m pytest tests/unit/nucleus/Z-Spore/ -q --override-ini="addopts=" --timeout=60

# 验证 DNA 突变（沙盒检查）
python3 nucleus/Z-Spore/engine/mutation_validator.py --check-all

# 测试 bootstrap 干运行
python3 nucleus/Z-Spore/bootstrap.py --dry-run

# 测试 genesis 循环
python3 -m pytest tests/ -q --override-ini="addopts=" --timeout=60 -k "genesis"
```

- **测试位置**: `tests/unit/nucleus/Z-Spore/`
- **验收标准**: 全部通过，0 失败；bootstrap dry-run 无错误

---

## 📚 文档位置

| 类型 | 路径 |
|------|------|
| Z-Spore 完整门户 | `nucleus/Z-Spore/README.md` |
| 系统宪法 | `docs/archive/root_cleanup_20260428/SOUL.md` |
| 架构文档 | `docs/20-architecture/` |
| DNA 规则列表 | `nucleus/Z-Spore/dna/` |
| 原型库 | `nucleus/Z-Spore/archetypes/` |
| 决策记录 | `docs/90-internal/governance/adr/` |

---

## 🔄 如何更新本文件

新增 DNA 文件/原型类型时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/Z-Spore/AGENTS.md`
