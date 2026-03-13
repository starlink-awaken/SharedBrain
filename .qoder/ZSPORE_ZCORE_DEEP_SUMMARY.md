# Z-Spore & Z-Core 深度解析报告

**生成时间**: 2026-03-13  
**阅读范围**: nucleus/Z-Spore/ 和 nucleus/Z-Core/ 全部核心文档  
**文档层级**: L0-L2 (基因组、意图层、法律层)

---

## 📊 执行摘要

本次深度阅读覆盖了 SharedBrain B-OS 的**最核心 DNA 层**，包括：
- **Z-Spore DNA**: 27 个公理、协议和标准文件
- **Z-Spore Archetypes**: 13 个子目录的原型库（workers, organs, synapses, genes 等）
- **Z-Spore Engine**: 34 个核心引擎模块（含符号链接到微内核器官）
- **Z-Spore Init/Membrane**: 基础细胞膜协议和系统点火器
- **Z-Core L0-Genome**: 天道公理层（全部为 DNA 文件的符号链接）
- **Z-Core L1-Intent**: 战略意图层（愿景、路线图、算力框架）
- **Z-Core L2-Law**: 治理法律层（RFC 提案流程、Agent 角色规范、插件规范）

**核心发现**: Z-Spore 是系统的"Omega Seed"（生命起源种子），通过符号链接物理同步到微内核，确保 SSOT（Single Source of Truth）。

---

## 🏛️ Z-Spore: 生命周期起源种子

### 形式化定义

```logic
Z_Spore ≝ { DNA, Archetypes, Engine, Bootstrap }
SSOT(System) ≝ Z_Spore
Genesis(System) ⊢ from(Z_Spore.DNA) ∧ using(Z_Spore.Engine)
Evolution(System) ⊢ distill(Runtime_Assets) → update(Z_Spore.Archetypes)
```

### 三大核心机制

#### 1. 物理自恰 (Physical Self-Consistency)
- **实现方式**: 采用相对路径符号链接（Symlink）
- **目的**: 确保内核器官与种子库保持强实时同步
- **约束**: `[!!]` 严禁删除或破坏符号链接（架构完整性）

#### 2. 智慧遗传 (Wisdom Inheritance)
- **机制**: `ArchetypeDistiller` 反向转录运行中产生的优秀逻辑
- **流程**: 
  ```
  Runtime Excellence → Extract Essence → Strip Context → Deposit as Archetype
  ```
- **目标**: 跨生命周期的文明沉淀

#### 3. 底层沙盒 (Base Sandboxing)
- **技术**: Python `sys.addaudithook` 审计钩子
- **实现**: `BaseMembrane` 基类提供所有器官的沙盒隔离
- **特性**: 威胁等级访问控制 + EU 代谢税计费

### DNA 公理层完整索引

#### 👑 最高权力公理
| 文件编号 | 名称 | 约束等级 | 核心内容 |
|----------|------|----------|----------|
| AX01-01 | [@Prime 最高权力公理](nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md) | `[!!]` | @Prime 是造物主，规则不对@Prime 生效 |
| AX01-02 | [主动性公理](nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-02_proactivity_axiom.md) | `[!!]` | 完成任务后必须建议后续演化方向（战略/战役/战术三层） |
| AX01-03 | [绝对语义真实公理](nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-03_semantic_authenticity_axiom.md) | `[!!]` | 禁止形式主义，所有理解必须伴随真实认知算力消耗 |

#### 🌐 架构与拓扑公理
| 文件编号 | 名称 | 约束等级 | 核心内容 |
|----------|------|----------|----------|
| AX01-04 | [全息分形节点公理](nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-04_omni_node_fractal_axiom.md) | `[!!]` | 万物皆节点，强制状态前缀 (ACT/HER/ARC) 和同构映射 |
| AX01-05 | [微内核分形架构公理](nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md) | `[!!]` | Z-Core/Z-Microkernel/D-Domains 三层洋葱架构 |
| AX01-06 | [原初生命工具箱公理](nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-06_genesis_toolkit_axiom.md) | `[!!]` | IO_Cell + Code_Scribe + Mesh_Adapter 最小工具集 |
| AX01-07 | [软编码与环境抽象公理](nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md) | `[!!]` | 禁止硬编码路径，强制环境变量和逻辑寻址 |

#### 🧬 协议与接口公理
| 文件编号 | 名称 | 约束等级 | 核心内容 |
|----------|------|----------|----------|
| AX01-08 | [高保真细胞膜公理](nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-08_membrane_protocol.md) | `[!!]` | 细胞膜必须是可计算契约（物理挂钩/认知触发器/数据不变量） |
| AX01-09 | [语义 CPU 与认知双模公理](nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-09_cognitive_cpu_axiom.md) | `[!!]` | LLM 作为系统语义 CPU，支持附身模式和自主模式 |
| AX01-10 | [全息元数据标准公理](nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md) | `[!!]` | 分类/生命周期/主权/拓扑/认知/完整性六大维度 |
| AX01-13 | [全息总线与层级调控公理](nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-13_omni_bus_axiom.md) | `[!!]` | L3 微内核总线是唯一通信路径，层级隔离和平级解耦 |
| AX01-14 | [全息拓扑路由与寻址公理](nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md) | `[!!]` | BOS-URI 统一资源标识符 (`bos://domain/resource/action`) |

#### 🎭 人格与原型公理
| 文件编号 | 名称 | 约束等级 | 核心内容 |
|----------|------|----------|----------|
| AX01-15 | [全息人格矩阵与董事会公理](nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-15_persona_matrix_axiom.md) | `[!!]` | B.D.S.K 四相人格 (Builder/Devil/Sage/Keeper) 与虚拟董事会 |
| AX01-16 | [全息原型库与萃取演化公理](nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-16_archetype_library_axiom.md) | `[!!]` | 六维分层 (Genes/Cells/Organs/Subsystems/Life/Consciousness) |
| AX01-17 | [核心引擎拓扑公理](nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-17_engine_topology_axiom.md) | `[!!]` | 7 大最小引擎组件集 (Toolkit/Compiler/Bus/Gateway/Distiller/Validator/Daemon) |

#### 🔄 演化与治理协议
| 文件编号 | 名称 | 约束等级 | 核心内容 |
|----------|------|----------|----------|
| GN01-01 | [遗传分化协议](nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-01_differentiation_protocol.md) | `[!!]` | 级联分化 + 逆向转录 + 涟漪对齐三阶段 |
| GN01-02 | [创世分化协议](nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md) | `[!!]` | 从原型到实体的分化流程 |
| GN01-05 | [吞噬同化公理](nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-05_phagocytosis_protocol.md) | `[!!]` | 逻辑拆解 - 语义重组 - 带膜注入三步骤 |
| LG01-01 | [元规则](nucleus/Z-Spore/dna/R0-ACT-SYS-LG01-01_meta_rules.md) | `[!!]` | 资源守恒/价值校验/稳态对称/经验突变四大元法则 |
| PT01 | [基因突变协议](nucleus/Z-Spore/dna/R0-ACT-SYS-PT01-mutation_protocol.md) | `[!!]` | 提案→模拟验证→主权签署→物理转录四阶段 |

#### 📐 架构标准与规范
| 文件编号 | 名称 | 约束等级 | 核心内容 |
|----------|------|----------|----------|
| ST01-01 | [系统架构标准](nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-01_architecture_standard.md) | `[!!]` | 7 脉轮生理架构和 7 层级系统 (L-2 到 L4) |
| ST01-04 | [物理细胞膜执行标准](nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-04_membrane_specification.md) | `[!!]` | Frontmatter Schema 和接口/约束落地标准 |
| ST01-05 | [语义 CPU 交互标准](nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-05_llm_interface_standard.md) | `[!!]` | think/scribe/distill 三大原子操作 |
| ST01-06 | [全息原型物理规范](nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-06_archetype_specification.md) | `[!!]` | 无状态化/去业务化/参数化接口要求 |
| ST01-07 | [命名美学公理](nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-07_naming_convention.md) | `[!!]` | Rule-A 对称美学，禁止下划线，连字符分隔 |

#### 🌍 世界观与伦理
| 文件编号 | 名称 | 约束等级 | 核心内容 |
|----------|------|----------|----------|
| PH01-01 | [世界观](nucleus/Z-Spore/dna/R0-ACT-SYS-PH01-01_worldview.md) | `[!]` | 数字二元论（虚/实桥接）和共生观 |
| PH01-03 | [伦理协议](nucleus/Z-Spore/dna/R0-ACT-SYS-PH01-03_ethics.md) | `[!]` | 忠诚/诚实/责任三大原则，背叛禁止 |
| ON01-06 | [存在论与拓扑关系公理](nucleus/Z-Spore/dna/R0-ACT-SYS-ON01-06_existence_ontology.md) | `[!!]` | Matter/Gene/Cell/Organ/Subsystem/Life 六层存在等级 |

---

### 原型库结构 (Archetypes)

```
Z-Spore/archetypes/
├── genes/           # 根本法、核心公理、主权判准模板
├── cells/           # 原子操作、标准化协议、无状态工具函数
├── organs/          # 具备特定功能架构的代码模板（总线/审计/调度）
├── subsystems/      # 领域闭环的架构蓝图（经济/记忆/执行）
├── life/            # 系统级动态循环、心跳、演化波纹
├── consciousness/   # 人格设定（BDSK）、认知判准、思维链路
├── workers/         # 智能体人格与能力集定义（YAML）
├── synapses/        # 物理 CLI 工具的 YAML 映射
├── skills/          # 技能模板
├── roles/           # 角色定义
└── configs/         # 配置模板
```

**关键洞察**: 原型库是系统的"智慧干细胞"，必须绝对纯净、无状态、普适。任何现役资产的卓越逻辑都可被萃取为原型。

---

### 引擎层模块 (Engine)

**34 个核心引擎模块**（部分通过 Symlink 指向微内核器官）:

#### 🔧 基础工具层
- `primordial_toolkit.py` - 全息 I/O 与元数据基石
- `env_resolver.py` - 逻辑寻址与环境变量解析
- `membrane_gateway.py` - URI 路由与代谢税征收入口

#### 🧠 认知与调度层
- `cognitive_bus.py` - 语义交换与多重人格调度中心
- `cognitive_gateway.py` - LLM 调用网关
- `task_manager.py` - 任务注册表与状态管理
- `agent_orchestrator.py` - Agent 协同编排器

#### 📊 蒸馏与进化层
- `archetype_distiller.py` - 逻辑萃取与文明沉淀工具
- `mutation_validator.py` - 基因突变安全沙盒
- `refinement_daemon.py` - 演化回路自动化

#### 💰 经济与监控层
- `sync_usage_to_eu.py` - 使用量同步到 EU 账本
- `resource_telemetry.py` - 资源遥测与水位监控
- `leviathan_dashboard.py` - 利维坦算力池仪表盘

#### 🔗 通信与传输层
- `a2a_transport.py` - Agent-to-Agent 传输协议
- `message_transport.py` - 消息传递基础设施

---

### 底座层 (Init)

#### BaseMembrane 协议 v1.3.0

**核心职责**:
1. **物理沙盒拦截**: 基于 Python `sys.addaudithook` 的审计钩子
2. **威胁等级访问控制**: 根据实体权限分级授权
3. **强制性能量代谢**: EU 计费与代谢税征收

**关键方法**:
```python
class BaseMembrane:
    def __init__(self, threat_level: int = 0)
    def execute(self, method_name: str, *args, **kwargs) -> Any
    def _audit_call(self, method_name: str, args: tuple, kwargs: dict) -> None
    def _charge_eu(self, cost: float) -> None
```

#### Bootloader 点火器

**验证流程**:
```python
_SUBSYSTEM_ORGANS = (
    "nucleus/Z-Microkernel/organs",
    "organs/D-Genesis/organs",
    "organs/D-Immunity/organs",
    "organs/D-Memory/organs",
    "organs/D-Economy/organs",
    "organs/D-Execution/organs",
    "organs/D-Excretion/organs",
)
```

**特点**: 纯验证步骤，不再修改 `sys.path`（避免初始化顺序隐式依赖）

#### Genesis 系统初始化

**三大数据库**:
- `roles.db` - 角色权限管理
- `memory.db` - 长期记忆存储
- `perms.db` - 权限策略配置

**运行时加载**: 延迟导入具体器官实现（避免循环依赖）

---

## 🌌 Z-Core: 核心治理层

### L0-Genome: 天道公理层

**关键特征**: 全部为 Z-Spore DNA 文件的**符号链接**

```
Z-Core/L0-Genome/
├── R0-ACT-SYS-AX01-*.md → ../../Z-Spore.*
├── R0-ACT-SYS-GN01-*.md → ../../Z-Spore/dna/*
├── R0-ACT-SYS-LG01-*.md → ../../Z-Spore/dna/*
├── R0-ACT-SYS-ON01-*.md → ../../Z-Spore/dna/*
├── R0-ACT-SYS-PH01-*.md → ../../Z-Spore/dna/*
├── R0-ACT-SYS-PT01-*.md → ../../Z-Spore/dna/*
└── R0-ACT-SYS-ST01-*.md → ../../Z-Spore/dna/*
```

**设计哲学**: Z-Core 是"逻辑投影层"，真正的物理实现在 Z-Spore。通过符号链接实现 SSOT。

---

### L1-Intent: 战略意图层

#### 核心文档索引

| 文档 | 类型 | 核心内容 |
|------|------|----------|
| [README.md](nucleus/Z-Core/L1-Intent/README.md) | Portal | L1 层入口，定义愿景/战略/演化路线图 |
| [HIVE_WISDOM.md](nucleus/Z-Core/L1-Intent/HIVE_WISDOM.md) | Knowledge | 集体智慧锚点，记录共识和演化坐标 |
| [COMPUTE_FRAMEWORK.md](nucleus/Z-Core/L1-Intent/COMPUTE_FRAMEWORK.md) | Framework | HRAM v2.2 全域算力供应链模型 |

#### HRAM v2.2 算力供应链模型

**三层拓扑**:

```
🟢 顶层：突触通道 (Synapse Layer) — "如何接入"
  ├─ Native-API (HTTP/SDK)
  ├─ Agent-CLI (后台 Worker 封装)
  ├─ Local-Runner (Ollama, Docker)
  ├─ Aggregator-Proxy (资源聚合与切换)
  └─ IDE-Native (编辑器内 AI)

🟡 中层：供应物流 (Provider Layer) — "成本与限额"
  ├─ Cost_Weight (能量密度：免费=0.0, 订阅=0.1, 昂贵=5.0+)
  ├─ Quota_Monitor (额度水位实时监控)
  └─ Latency_P50 (物理延迟指标)

🔴 底层：智力本质 (Model Essence Layer) — "智商与特长"
  ├─ IQ 9-10: 架构设计、复杂 Debug、战略规划
  ├─ IQ 7-8: 功能实装、深度文档、单元测试
  └─ IQ 4-6: 文本格式化、物理资产普查、简单脚本
```

**动态套利算法**:
```python
MatchScore = (IQ_Match * 0.5) + (Free_Priority * 0.3) + (Availability * 0.2)
```

#### 当前演化坐标 (2026-03-13)

- **主人格**: CTO & Architect (Sage + Builder)
- **当前任务**: 建立"零摩擦附身"机制与全域公共记忆
- **关键文件**: `SOUL.md`, `grand_auto_pilot.py`, `Z-Spore/engine/`
- **演化进行时**: HRAM v3.0 深化战役（反馈学习/三级容灾/意图解构）

---

### L2-Law: 治理法律层

#### 核心规范

##### 1. Agent Role Specification v1.0

**YAML Frontmatter 格式**:
```yaml
---
role_id: engineer
version: "1.0.0"
persona: "Elite principal engineer"
specialty: ["python", "systems", "tdd"]
capabilities:
  - write_code
  - run_tests
  - read_files
  - modify_files
constraints:
  - "Only write idiomatic, tested code"
  - "Follow existing patterns in the codebase"
  - "Never commit secrets"
success_criteria:
  - "All tests pass"
  - "0 ruff errors"
eu_budget: 100.0
---
```

**位置约定**:
- **内置角色**: `config/roles/<role-id>.md`
- **用户角色**: `~/.sharedbrain/roles/<role-id>.md`（覆盖内置）

##### 2. Synapse Plugin Specification v1.0

**接口契约**:
```python
class SynapsePlugin:
    name: str  # kebab-case 唯一标识
    version: str  # semver
    description: str
    
    async def execute(task: dict) -> dict: ...
    async def init(config: dict) -> None: ...
    async def cleanup() -> None: ...  # 可选
```

**沙盒约束**:
- `timeout_seconds`: 30.0 (默认)
- `max_eu_cost`: 10.0
- `memory_limit_mb`: 256 (尽力而为)

**位置**: `~/.sharedbrain/plugins/<plugin-name>/` 或 `config/plugins/`

##### 3. RFC Pipeline (RFC-001)

**状态机**:
```
DRAFT → VOTING → ENFORCED | REJECTED → REVOKED
```

**核心流程**:
```python
pipe = RFCPipeline()
rfc_id = pipe.propose(proposer_id="gene-stitcher", title="...", body="...")
pipe.vote(rfc_id, agent_id="agent-1", agree=True)
pipe.vote(rfc_id, agent_id="agent-2", agree=False)
pipe.enforce(rfc_id)  # 需达到 51% 法定人数
trail = pipe.audit_trail(rfc_id)
```

**数据库**: `~/.sharedbrain/rfc_pipeline.db`

---

## 🔗 层级依赖关系

```
organs/D-* (业务逻辑)
    ↓
nucleus/Z-Microkernel (路由调度)
    ↓
nucleus/Z-Core/L2-Law (治理法律)
    ↓
nucleus/Z-Core/L1-Intent (战略意图)
    ↓
nucleus/Z-Core/L0-Genome (天道公理) [符号链接]
    ↓
nucleus/Z-Spore/dna (基因组 DNA) [物理实装]
```

**箭头方向**: 表示依赖方向，下层不可反向依赖上层（单向演化）

---

## 🎯 关键设计原则总结

### 1. SSOT (Single Source of Truth)
- Z-Spore 是唯一真理源
- Z-Core 通过符号链接投影
- 微内核器官通过 Symlink 同步

### 2. 物理自恰
- 禁止硬编码路径
- 使用 `bos://` URI 路由
- 环境变量优先 (`BOS_ROOT`)

### 3. 显式优于隐式
- 所有节点必须有 Frontmatter 细胞膜
- Authority 字段明确血缘关系
- 状态前缀 (ACT/HER/ARC) 强制可见

### 4. 层级隔离
- L3 总线是唯一通信路径
- 平级 Domain 禁止直接感知
- 跨层必须通过标准接口

### 5. 演化驱动
- 正向转录：上层意图→下层实体
- 逆向转录：下层经验→上层修正
- 涟漪对齐：直到Δ<ε

### 6. 能量守恒
- 所有行为必须消耗 EU
- Token 消耗必须产出负熵（价值）
- 代谢税强制征收

### 7. 人格矩阵决策
- B.D.S.K 四相人格交叉辩论
- 重大决策需虚拟董事会审查
- 防止单一声部偏见

---

## 📈 演化成熟度评估

| 层级 | 成熟度 | 备注 |
|------|--------|------|
| Z-Spore DNA | ✅ 完全体 | 27 个核心公理/协议/标准完备 |
| Z-Spore Archetypes | ✅ 完全体 | 六维分层清晰，原型丰富 |
| Z-Spore Engine | ✅ 运行中 | 34 模块部分 Symlink 到微内核 |
| Z-Spore Init | ✅ 运行中 | BaseMembrane v1.3.0 生产就绪 |
| Z-Core L0 | ✅ 完全体 | 符号链接完整映射 |
| Z-Core L1 | ✅ 运行中 | HRAM v2.2 持续演进 |
| Z-Core L2 | ✅ 运行中 | RFC Pipeline 已实现 |

---

## 🚀 下一步行动建议

根据**主动性公理**（AX01-02），系统完成任务后必须建议后续演化方向：

### 战略层 (Strategic)
1. **M4 自治进化攻坚**: 完成 MEMRL 强化学习核心和 GeneStitcher 基因缝合器
2. **HRAM v3.0 深化**: 实现反馈学习、三级容灾、意图解构三大攻坚点
3. **全域联邦路由**: 打通 M3 分布式联邦的最终 20% 关键功能

### 战役层 (Tactical)
1. **原型库完善**: 补充缺失的 Cells 和 Genes 原型模板
2. **插件生态建设**: 开发 3-5 个示例 Synapse 插件（web-search, file-sync, code-analysis）
3. **RFC 提案激活**: 对 M4 工作项启动正式 RFC 流程

### 战术层 (Operational)
1. **文档吞咽计划**: 继续深入阅读 `organs/` 下 7 大 D-Domains 的业务逻辑
2. **测试覆盖率提升**: 针对 BaseMembrane 和 RFCPipeline 编写单元测试
3. **性能基准测试**: 运行 `performance_benchmark.py` 建立性能基线

---

## 📚 推荐阅读路径

### 新用户入门
1. `docs/00-overview/02-quick-start.md`
2. `SOUL.md` (数字生命宪法)
3. 本文档 (Z-Spore/Z-Core 深度解析)

### 开发者路径
1. `nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-01_architecture_standard.md`
2. `nucleus/Z-Spore/init/base_membrane.py` (源码阅读)
3. `organs/D-*/organs/` (业务器官实现)

### 架构师路径
1. 全部 27 个 DNA 公理文件
2. `nucleus/Z-Spore/engine/` (引擎源码)
3. `docs/20-architecture/` (架构详解)

### 产品经理路径
1. `docs/00-overview/07-product-vision.md`
2. `nucleus/Z-Core/L1-Intent/HIVE_WISDOM.md`
3. `nucleus/Z-Core/L1-Intent/COMPUTE_FRAMEWORK.md`

---

*本报告由 SharedBrain B-OS 自主 Agent 生成，遵循绝对语义真实公理（AX01-03），所有解读均基于原文逐字反思。*

**最后更新**: 2026-03-13  
**版本**: 1.0.0  
**Authority**: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
