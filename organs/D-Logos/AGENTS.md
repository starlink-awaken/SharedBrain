---
Type: ModuleNavigator
Layer: L2
Domain: organs
Module: D-Logos
Status: ACTIVE
Updated: 2026-03-07
Authority: 3
Compiled-From: []
Keywords: [governance, pipeline, documentation, validation, RFC, meta-validate, section-index, context-compiler, AgentContextStep]
---

# 📜 D-Logos — 文档治理与内容智能域

## ⚡ 快查

- 文档治理流水线 → `organs/pipeline.py` + `pipeline_steps.py`
- AGENTS.md 合规验证 → `organs/context_compiler.py --check-all`
- 文档 schema 校验 → `organs/meta_validate.py`
- 新增 pipeline step → 继承 `PipelineStep(ABC)`，加入 `create_full_pipeline()`
- 查阅治理规则 → `nucleus/Z-Core/L2-Law/rules/`

## 🗺️ 位置与职责

> `organs/D-Logos/` 是 B-OS 的文档治理引擎，负责文档类型验证（DocType 分类法）、文档新鲜度扫描、对齐检查、内容生成和管道编排。这是 B-OS 中**最重要的治理域**——所有文档的合规性、一致性和权威性规则都在此定义与执行。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `organs/meta_validate.py` | DocType 枚举（Mechanism 1）、DocTypeValidator、ValidationIssue | 修改文档类型分类法、验证规则 |
| `organs/pipeline.py` | Pipeline 主类、`create_full_pipeline()`、`LAYER_AUTHORITY`（Mechanism 5） | 修改管道编排、层权威表 |
| `organs/pipeline_steps.py` | 所有管道步骤（ScanStep、AlignStep、ValidateStep、EvolveStep、批量变体） | 新增/修改管道步骤 |
| `organs/pipeline_models.py` | 管道数据模型（PipelineState、StepResult、ProgressInfo、BatchItem） | 修改管道数据结构 |
| `organs/alignment_engine.py` | AlignmentEngine（Mechanism 2）、IndexAuditor 和 DocFreshnessScanner 逻辑 | 修改对齐分析、新鲜度检查 |
| `organs/context_compiler.py` | **即将创建**: AGENTS.md 上下文编译器（Context DocType 编译流程） | 实现/修改 AGENTS.md 编译 |
| `organs/cli.py` | 命令行接口入口 | 修改 CLI 命令 |
| `organs/diff_analyzer.py` | 文档差异分析器 | 修改差异检测逻辑 |
| `organs/doc_extractor.py` | 文档内容提取器 | 修改文档解析 |
| `organs/doc_generator.py` | 文档生成器 | 修改文档自动生成 |
| `organs/meta_evolve.py` | 元数据演化引擎（Mechanism 4） | 修改元数据自动演化 |
| `organs/plugin_system.py` | 管道插件系统 | 修改插件扩展机制 |
| `organs/req_manager.py` | 需求管理器 | 修改需求追踪逻辑 |
| `organs/impl_scanner.py` | 实现扫描器 | 修改代码↔文档对齐扫描 |
| `organs/version_control.py` | 文档版本控制 | 修改文档版本管理 |
| `organs/core/` | 核心抽象 | 修改基础协议 |
| `organs/adapters/` | 外部适配器 | 修改适配器实现 |
| `organs/services/` | 服务层 | 修改服务封装 |
| `organs/models/` | 数据模型 | 修改模型定义 |
| `organs/utils/` | 工具函数（含 `bump_updated()`） | 修改工具函数 |
| `data/` | 域数据（规则库、基准集） | 读取/修改域级数据 |
| `rules/` | 域规则文件 | 修改域级规则 |
| `prototypes/` | 原型设计文件 | 查看/修改设计原型 |
| `design/` | 设计文档 | 查看架构设计 |

## 📐 治理机制全景（5 大机制）

D-Logos 通过五个协同机制实现完整的文档治理闭环：

### Mechanism 1 — DocType 分类法 (`meta_validate.py`)

`DocType` 枚举定义 B-OS 文档的类型系统：

```python
class DocType(enum.Enum):
    STATE     = "State"      # 规范性状态文档（架构、API 契约、策略）
    REFERENCE = "Reference"  # 参考文档（用户指南、操作手册）
    PROCESS   = "Process"    # 过程文档（实现细节、操作步骤）
    INTERNAL  = "Internal"   # 内部文档（不对外暴露）
    INDEX     = "Index"      # 索引文档（目录、导航）
    LAW       = "Law"        # 法律/约束文档（不可变规则）
    # Context = "Context"   # ← 即将添加：AGENTS.md 专用类型
```

`DocTypeValidator.SECTION_TYPE_MAP` 将目录段名映射到对应 DocType：

| 目录段 | DocType |
|--------|---------|
| `10-strategy`, `20-architecture`, `60-api` | `STATE` |
| `00-overview`, `30-user-guides`, `40-operations`, `50-reference` | `REFERENCE` |
| `25-implementation` | `PROCESS` |
| `90-internal` | `INTERNAL` |

**扩展 DocType**: 在 `meta_validate.py` 的 `DocType` 枚举中添加新成员，然后在 `SECTION_TYPE_MAP` 中添加对应映射，最后更新 `DocTypeValidator` 的验证逻辑。

### Mechanism 2 — 对齐引擎 (`alignment_engine.py`)

`AlignmentEngine` 执行文档↔代码一致性扫描，检测对齐问题（`AlignmentIssue`）并生成分级报告（`CRITICAL/HIGH/MEDIUM/LOW`）。内嵌 `DocFreshnessScanner`（文档新鲜度）和索引审计逻辑（`IndexAuditor` 角色）。

### Mechanism 3 — 管道步骤 (`pipeline_steps.py`)

可组合的管道步骤系统，所有步骤继承 `PipelineStep(ABC)`：

| 步骤类 | 职责 |
|--------|------|
| `ScanStep` / `BatchScanStep` | 扫描文档结构与元数据 |
| `AlignStep` / `BatchAlignStep` | 执行文档对齐检查 |
| `ValidateStep` / `BatchValidateStep` | 验证文档合规性（阈值默认 90%） |
| `EvolveStep` / `BatchEvolveStep` | 自动演化/修复文档元数据 |

**新增管道步骤**:
1. 在 `pipeline_steps.py` 中创建继承 `PipelineStep` 的新类
2. 实现 `execute(self, context: dict, progress: ProgressInfo) -> StepResult`
3. 在 `pipeline.py` 的 `create_full_pipeline()` 中注册新步骤
4. 在 `tests/unit/organs/D-Logos/` 中编写对应测试

### Mechanism 4 — 元数据演化 (`meta_evolve.py`)

自动检测并修复过时的文档 frontmatter，包括 `bump_updated()` 工具函数，用于更新文档的 `Updated` 字段。

### Mechanism 5 — 层权威表 (`pipeline.py`)

```python
LAYER_AUTHORITY: dict[str, int] = {
    "20-architecture": 1,   # 最高权威：规范设计真相
    "60-api": 2,            # API 契约
    "10-strategy": 3,       # 战略方向
    "25-implementation": 4, # 实现细节
    "30-user-guides": 5,    # 用户文档
    "40-operations": 6,     # 运维文档
    "50-reference": 7,      # 参考资料
    "00-overview": 8,       # 入口文档
    "90-internal": 9,       # 内部文档（最低权威）
}
```

数字越小，权威性越高（1 = 最高）。当对齐引擎检测到跨节段信息冲突时，低权重数字的节段胜出。

## ✍️ 操作规范

### 命名规范

- 管道步骤类: `<Action>Step`（单文件）或 `Batch<Action>Step`（批量）
- 治理机制注释标记: `# Doc Governance: Mechanism N — 名称`
- 测试文件: `tests/unit/organs/D-Logos/test_<module>.py`

### 约束

1. **DocType 是契约**: 修改 `DocType` 枚举或 `SECTION_TYPE_MAP` 属于破坏性变更，需同步更新所有使用方和测试
2. **Context 类型待添加**: `DocType.Context` 将用于 AGENTS.md 文件，由 `context_compiler.py`（即将创建）处理
3. **LAYER_AUTHORITY 是有意设计**: 权威表是文档决策，第二阶段才会自动化执行——勿随意修改权重
4. **管道步骤幂等性**: 所有步骤的 `execute()` 必须幂等，重复执行结果一致
5. **阈值默认值**: `ValidateStep` 默认阈值 90.0，调整需同时更新测试基准

### 即将到来：`context_compiler.py`

`organs/context_compiler.py` 将作为 AGENTS.md 编译器被创建，职责：
- 遍历目录树，聚合子目录的 AGENTS.md
- 生成父目录的 `Compiled-From` 字段
- 验证 AGENTS.md frontmatter 符合 Context DocType 规范
- 与 `create_full_pipeline()` 集成，在治理管道中触发编译

## 🔗 依赖关系

- **依赖于**: `nucleus/`（规则约定）, 文件系统（文档树扫描）
- **被依赖于**: `D-Memory`（文档索引）, `bin/`（CLI 入口）, CI 管道（自动治理）
- **对外接口**: `organs/cli.py`（命令行）, `organs/pipeline.py`（`create_full_pipeline()`）

## ✅ 验证与测试

```bash
# 运行 D-Logos 全部测试
python3 -m pytest tests/unit/organs/D-Logos/ -q --override-ini="addopts=" --timeout=60

# 核心治理机制测试
python3 -m pytest tests/unit/organs/D-Logos/test_meta_validate.py -q --override-ini="addopts=" --timeout=60
python3 -m pytest tests/unit/organs/D-Logos/test_alignment_engine.py -q --override-ini="addopts=" --timeout=60
python3 -m pytest tests/unit/organs/D-Logos/test_pipeline_health.py -q --override-ini="addopts=" --timeout=60

# 文档治理端到端测试
python3 -m pytest tests/unit/organs/D-Logos/test_doc_governance.py -q --override-ini="addopts=" --timeout=60

# 插件与演化测试
python3 -m pytest tests/unit/organs/D-Logos/test_plugin_system.py \
  tests/unit/organs/D-Logos/test_meta_evolve.py \
  -q --override-ini="addopts=" --timeout=60
```

## 📚 文档位置

- 域架构: `ARCHITECTURE.md`
- 用法示例: `USAGE_EXAMPLES.md`
- 技术储备: `TECH_RESERVES.md`
- 膜约定: `MEMBRANE.md`
- 域说明: `README.md`
- 验证报告: `meta-validate-report.json`（运行时生成）

## 🔄 如何更新本文件

新增 pipeline step 或治理机制时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate organs/D-Logos/AGENTS.md`
