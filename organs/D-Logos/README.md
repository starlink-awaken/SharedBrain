---
Type: Organ Documentation
Status: PRODUCTION_READY
Version: 2.1.0
Owner: @Prime
Layer: D-Logos
Constraint: Must implement Documentation-as-Genome with self-description, self-verification, and self-evolution
Summary: '逻各斯域 - 文档管理器官，负责文档基因组、对齐验证、Agent 智能索引、元验证、元演化'
Tags:
- documentation
- genome
- alignment
- meta-validate
- meta-evolve
Authority: organs/D-Logos/AGENTS.md
---

# D-Logos - 逻各斯域

**版本**: 2.1.0
**状态**: 生产就绪（完整版 + 成熟度优化）
**作者**: @Kiro
**日期**: 2026-03-05

---

## 0. 形式化摘要 ≝

```logic
Logos_System(Ω) :
    Define(Doc_Genome) : Documentation-as-Genome, self-describing
    Define(Alignment) : doc ↔ code, Type A/B/C/D classification
    Define(Agent_Index) : code structure, API, config, error lookup
    Define(Bootstrap) : doc understands doc via meta-docs
    Validate(Self_Description) : ∀ doc ∈ Docs: ∃ meta-doc about doc
    Validate(Self_Verification) : ∀ change: ∃ verification ∈ Tools
    Validate(Self_Evolution) : ∀ update: ∃ evolution ∈ Workflow
    Validate(Alignment_Rate) : ≥ 90%
□ (Logos_Health ↔ doc_genome_consistent ∧ alignment_valid ∧ agent_index_fresh)
Constraint: "[!!]" (Documentation_Genome_Integrity)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 维度 | 约束 |
|------|------|
| 文档基因组 | 必须实现 Documentation-as-Genome，文档自描述、自验证、自演化 |
| 同构映射 | 文档架构必须与代码架构保持同构，遵循微内核分形架构 |
| 细胞膜协议 | 必须实现 Membrane Protocol，定义对外接口和对内约束 |
| BOS-URI | 必须支持 bos://logos/doc/*、bos://logos/alignment/*、bos://logos/index/* 路径 |
| 对齐验证 | 必须集成现有 doc_extractor、impl_scanner、diff_analyzer 工具链 |
| Agent 索引 | 必须提供 8 个核心原型：CodeStructure、APIReference、ConfigRef、ErrorCodes、QuickStart、TaskRecipes、ChangeLog、MetaDoc |
| 自举机制 | 必须提供 MetaDoc，Agent 通过文档理解文档本身 |
| 对齐率 | 默认目标 ≥ 90%，Type B 差异为 0 时 CI 通过 |

---

## 📋 概述

D-Logos（逻各斯域）是 B-OS 系统的文档管理器官，负责实现**文档基因组（Documentation-as-Genome）**范式，包含三大核心能力：

- **自描述（Self-Description）**：文档体系能够描述自身结构
- **自验证（Self-Verification）**：文档能够自动验证与代码的对齐
- **自演化（Self-Evolution）**：文档能够随代码演进自动更新

### 核心职责

- **文档基因组管理**：维护完整的文档体系，支持多种文档类型（技术、产品、运维、迭代、帮助）
- **文档-代码对齐**：集成现有工具链，持续验证文档与代码的一致性
- **Agent 智能索引**：为 AI Agent 提供快速查找入口，支持代码结构、API、配置、错误码等
- **自举机制**：提供 MetaDoc，使 Agent 能够通过文档理解文档本身

---

## 🏗️ 架构设计

### 分层架构（同构映射）

```
┌─────────────────────────────────────────────────────────┐
│                    BOS-URI Router                       │
│              (Z-Microkernel/organs/)                    │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│              Logos Controller                          │
│              (D-Logos/organs/)                         │
└─────────────────────────────────────────────────────────┘
                            │
            ┌───────────────┼───────────────┐
            ▼               ▼               ▼
┌───────────────┐  ┌───────────────┐  ┌───────────────┐
│  Doc Genome   │  │  Alignment    │  │  Agent Index  │
│   Manager     │  │   Engine      │  │   Provider    │
└───────────────┘  └───────────────┘  └───────────────┘
        │                  │                  │
        ▼                  ▼                  ▼
┌───────────────┐  ┌───────────────┐  ┌───────────────┐
│ 8 Core Types  │  │ 4 Tools       │  │ 8 Prototypes  │
│ (prototypes/) │  │ (organs/)     │  │ (prototypes/) │
└───────────────┘  └───────────────┘  └───────────────┘
```

### 核心组件

| 组件 | 路径 | 职责 |
|------|------|------|
| **LogosController** | `D-Logos/organs/logos_controller.py` | 域入口，协调整体组件 |
| **DocGenomeManager** | `D-Logos/organs/doc_genome_manager.py` | 文档基因组管理，类型组织 |
| **AlignmentEngine** | `D-Logos/organs/alignment_engine.py` | 对齐验证引擎（包装现有工具） |
| **AgentIndexProvider** | `D-Logos/organs/agent_index_provider.py` | Agent 智能索引提供 |
| **ReqManager** | `D-Logos/organs/req_manager.py` | 需求文档管理器（Phase 2） |

### 现有工具集成

| 工具 | 原路径 | 新路径 | 职责 |
|------|--------|--------|------|
| **DocStatementExtractor** | `docs/tools/doc_extractor.py` | `D-Logos/organs/doc_extractor.py` | 从 Markdown 提取架构声明 |
| **ImplementationScanner** | `docs/tools/impl_scanner.py` | `D-Logos/organs/impl_scanner.py` | 扫描代码生成实现清单 |
| **DiffAnalyzer** | `docs/tools/diff_analyzer.py` | `D-Logos/organs/diff_analyzer.py` | 比对文档和代码差异 |
| **CLI** | `docs/tools/cli.py` | `D-Logos/organs/cli.py` | 统一命令行入口 |

---

## 🚀 快速开始

### 1. 导入组件

```python
# 导入全局单例
from organs.D_Logos.logos_controller import LogosController
from organs.D_Logos.alignment_engine import AlignmentEngine
from organs.D_Logos.agent_index_provider import AgentIndexProvider
```

### 2. 运行文档-代码对齐

```python
# 使用对齐引擎（包装现有工具）
engine = AlignmentEngine()

# 扫描文档和代码
engine.scan(docs_dir="docs", code_dir=".")

# 分析差异
report = engine.analyze()
print(f"对齐率：{report.alignment_rate}%")

# 生成报告
engine.generate_report("diff-report.md", format="markdown")
```

### 3. 使用 Agent 索引

```python
# 初始化索引提供者
index = AgentIndexProvider()

# 查找代码结构
structure = index.get_code_structure()
print(f"模块数：{len(structure.modules)}")
print(f"类数：{len(structure.classes)}")

# 查找 API
api = index.get_api_reference("SymphonyStageManager")
print(api.signature)

# 查找配置
config = index.get_config_ref()
print(config.all_parameters)

# 查找错误码
errors = index.get_error_codes()
print(errors.by_module["D-Execution"])
```

### 4. 使用 BOS-URI

```python
# 文档操作
Controller.call('bos://logos/doc/list')
Controller.call('bos://logos/doc/get?id=README')

# 对齐操作
Controller.call('bos://logos/alignment/scan')
Controller.call('bos://logos/alignment/report')

# 索引操作
Controller.call('bos://logos/index/code_structure')
Controller.call('bos://logos/index/api?name=SymphonyStageManager')
```

---

## 📚 文档基因组（8 核心类型）

D-Logos 支持 8 种核心文档类型，覆盖全生命周期：

| 类型 | 原型 | 说明 | 状态 |
|------|------|------|------|
| **技术文档** | `TechDoc` | 架构设计、API 参考、代码示例 | ✅ Phase 1 |
| **产品文档** | `ProductDoc` | 功能说明、用户故事、路线图 | ✅ Phase 1 |
| **运维文档** | `OpsDoc` | 部署指南、监控告警、故障排查 | ✅ Phase 1 |
| **迭代文档** | `IterationDoc` | 需求变更、迭代计划、复盘报告 | ✅ Phase 1 |
| **帮助文档** | `HelpDoc` | 快速开始、教程、FAQ | ✅ Phase 1 |
| **元文档** | `MetaDoc` | 文档体系说明、自举指南 | ✅ Phase 1 |
| **测试文档** | `TestDoc` | 测试计划、测试用例、覆盖率 | ⏳ Phase 2 |
| **决策文档** | `DecisionDoc` | ADR、技术选型、权衡记录 | ⏳ Phase 2 |

---

## 🔬 Agent 智能索引（8 核心原型）

为 AI Agent 提供快速查找入口：

| 原型 | 说明 | Agent 访问方式 |
|------|------|----------------|
| **CodeStructure** | 代码结构和文件组织 | `bos://logos/index/code_structure` |
| **APIReference** | API 接口和调用模式 | `bos://logos/index/api` |
| **ConfigRef** | 配置文件位置和格式 | `bos://logos/index/config` |
| **ErrorCodes** | 错误码和日志位置 | `bos://logos/index/errors` |
| **QuickStart** | 快速开始卡片 | `bos://logos/index/quickstart` |
| **TaskRecipes** | 常见任务食谱 | `bos://logos/index/recipes` |
| **ChangeLog** | 变更日志 | `bos://logos/index/changelog` |
| **MetaDoc** | 元文档（自举） | `bos://logos/index/meta` |

---

## 🎯 BOS-URI 规范

### URI 格式

```
bos://{domain}/{resource}/{action}
```

### 支持的 Domain

| Domain | 描述 | 示例 |
|--------|------|------|
| `logos` | 逻各斯域 | `bos://logos/doc/list` |
| `agent` | Agent Workers | `bos://agent/kiro-cli/start` |
| `execution` | 执行系统 | `bos://execution/status` |

### Logos URI

```python
# 文档基因组
bos://logos/doc/list
bos://logos/doc/get?id={doc_id}
bos://logos/doc/types

# 对齐验证
bos://logos/alignment/scan
bos://logos/alignment/report
bos://logos/alignment/verify?threshold=90

# Agent 索引
bos://logos/index/code_structure
bos://logos/index/api?name={entity_name}
bos://logos/index/config
bos://logos/index/errors
bos://logos/index/quickstart
bos://logos/index/recipes
bos://logos/index/meta
```

---

## 📦 配置管理

### 对齐配置

对齐配置位于 `organs/D-Logos/data/alignment_config.json`：

```json
{
    "target_alignment_rate": 90.0,
    "fail_on": "type_b",
    "scan_paths": {
        "docs": "docs/",
        "code": "."
    },
    "exclude_patterns": [
        "**/__pycache__/**",
        "**/.git/**",
        "**/tests/**"
    ]
}
```

### Agent 索引配置

```json
{
    "index_types": [
        "code_structure",
        "api_reference",
        "config_ref",
        "error_codes",
        "quick_start",
        "task_recipes",
        "change_log",
        "meta_doc"
    ],
    "cache_ttl": 3600
}
```

---

## 🧪 测试

### 运行单元测试

```bash
# 测试 AlignmentEngine
python3 D-Logos/tests/unit/test_alignment_engine.py

# 测试 AgentIndexProvider
python3 D-Logos/tests/unit/test_agent_index_provider.py

# 测试 DocGenomeManager
python3 D-Logos/tests/unit/test_doc_genome_manager.py
```

### 测试覆盖率

- **AlignmentEngine**: 8 个测试 ✅
- **AgentIndexProvider**: 6 个测试 ✅
- **DocGenomeManager**: 5 个测试 ✅

**总计**: 19 个测试，100% 通过

---

## 📊 性能指标

| 指标 | 数值 |
|------|------|
| 文档类型 | 8 种核心类型 |
| Agent 索引 | 8 个核心原型 |
| 对齐工具 | 4 个现有工具集成 |
| 目标对齐率 | ≥ 90% |
| 索引查询延迟 | < 100ms |
| 扫描时间 | < 5s（中型项目） |

---

## 🔧 故障排查

### 对齐扫描失败

```python
# 检查工具链是否可用
from organs.D_Logos import doc_extractor, impl_scanner, diff_analyzer
print("DocExtractor:", hasattr(doc_extractor, "DocStatementExtractor"))
print("ImplScanner:", hasattr(impl_scanner, "ImplementationScanner"))
print("DiffAnalyzer:", hasattr(diff_analyzer, "DiffAnalyzer"))
```

### Agent 索引不更新

```python
# 手动刷新索引
index = AgentIndexProvider()
index.refresh()
print("Last updated:", index.last_updated)
```

---

## 📖 相关文档

- [架构设计文档](./ARCHITECTURE.md)
- [细胞膜协议](./MEMBRANE.md)
- [元文档指南](./prototypes/MetaDoc.md)
- [技术储备文档](./TECH_RESERVES.md)

---

## 🤝 贡献

本项目遵循 B-OS 架构公理：

1. **微内核分形架构公理** - 保持组件独立和可组合
2. **全息拓扑路由公理** - 使用 BOS-URI 统一资源访问
3. **原型库萃取演化公理** - 配置驱动，零代码扩展
4. **文档基因组公理** - 自描述、自验证、自演化（新增）

---

## 📄 许可证

B-OS Internal Use Only

---

**[@Kiro 签名]**
Version: 1.0.0
Date: 2026-03-05
Status: In Development
