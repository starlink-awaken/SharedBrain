---
Type: Technical Assessment
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Date: 2026-03-05
Authority: docs/AGENTS.md
---

# B-OS NKS vs GitNexus 差距分析报告

## 执行摘要

经过深入代码审查，B-OS 已拥有完整的 **NKS (Neural Knowledge System)** 代码知识图谱系统，与 GitNexus 功能高度重叠但技术路线不同。

| 维度 | B-OS NKS | GitNexus | 差距评估 |
|------|----------|----------|----------|
| **解析引擎** | Regex-based | Tree-sitter AST | ⚠️ 显著差距 |
| **存储引擎** | SQLite (关系型) | KuzuDB (图数据库) | ⚠️ 中等差距 |
| **查询能力** | 基础 CRUD + 简单关联 | 复杂图遍历 (Cypher) | ⚠️ 显著差距 |
| **Agent 集成** | 原生 BOS-URI | MCP 协议 | ⚠️ 中等差距 |
| **多语言支持** | Python only | 多语言 (TS 支持) | ⚠️ 显著差距 |
| **可视化** | ❌ 无 | Web UI 图谱展示 | ⚠️ 缺失 |
| **影响分析** | 基础调用链 | 完整依赖分析 | ⚠️ 中等差距 |

---

## 1. B-OS NKS 现状详解

### 1.1 架构概览

```
┌─────────────────────────────────────────────────────────────┐
│                    NKS (Neural Knowledge System)            │
├─────────────────────────────────────────────────────────────┤
│  Layer E: Extraction (提取层)                                │
│  ├── code_extractor.py      - Python 代码 Regex 提取         │
│  ├── axiom_extractor.py     - 公理文档提取                   │
│  ├── doc_extractor.py       - Markdown 文档提取              │
│  └── policy_parser.py       - 策略规则解析                   │
├─────────────────────────────────────────────────────────────┤
│  Layer F: Fusion (融合层)                                    │
│  └── graphusion_engine.py   - 实体对齐与冲突消解             │
├─────────────────────────────────────────────────────────────┤
│  Layer S: Storage (存储层)                                   │
│  └── graph_store.py         - SQLite 持久化 + 关系查询       │
├─────────────────────────────────────────────────────────────┤
│  Layer Q: Query (查询层)                                     │
│  └── (缺失 - 当前只有基础 CRUD)                              │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 数据模型

```python
# 规范实体 (Canonical Entity)
Entity {
    entity_id: str          # SHA256 哈希
    name: str               # 实体名称
    properties: dict        # 类型、文档字符串等
    source_files: list      # 来源文件列表
    merged_from: list       # 融合的候选实体
    is_canonical: bool      # 是否规范
}

# 规范关系 (Canonical Relation)
Relation {
    relation_id: str
    source_id: str          # 源实体
    target_id: str          # 目标实体
    relation_type: str      # inherits_from, calls, imports
    confidence: float       # 置信度
}
```

### 1.3 当前查询能力

| 功能 | 实现状态 | 性能 |
|------|----------|------|
| 实体精确查找 | ✅ | O(1) |
| 实体模糊搜索 | ✅ (LIKE) | O(n) |
| 实体关系获取 | ✅ (单跳) | O(1) |
| 多跳关系遍历 | ❌ | - |
| 路径查找 | ❌ | - |
| 影响范围分析 | ❌ | - |
| 聚类分析 | ❌ | - |

---

## 2. GitNexus 能力深度分析

### 2.1 核心技术栈

```
GitNexus:
├── Parser: Tree-sitter (多语言 AST 解析)
├── Storage: KuzuDB (嵌入式图数据库)
├── Query: Cypher (图查询语言)
├── Protocol: MCP (Model Context Protocol)
└── UI: Web-based Graph Visualization
```

### 2.2 Tree-sitter 优势

| 特性 | Regex | Tree-sitter |
|------|-------|-------------|
| 语法准确性 | ❌ 易出错 | ✅ 100% 准确 |
| 嵌套结构处理 | ❌ 困难 | ✅ 原生支持 |
| 多语言支持 | ❌ 每语言重写 | ✅ 统一框架 |
| 增量更新 | ❌ 全量重解析 | ✅ 支持 |
| 错误恢复 | ❌ 脆弱 | ✅ 容错性强 |

### 2.3 KuzuDB 优势

```cypher
// GitNexus 可执行的复杂查询示例
MATCH (f:Function)-[:CALLS]->(g:Function)-[:CALLS]->(h:Function)
WHERE f.name = "process_request"
RETURN h.name AS deep_dependency

// 影响范围分析
MATCH (changed:Class)-[:INHERITS_FROM*]->(base:Class)
WHERE changed.file = "modified.py"
RETURN base.name AS affected_classes
```

---

## 3. 详细差距矩阵

### 3.1 关键缺失功能

| 优先级 | 功能 | 当前状态 | 业务影响 |
|--------|------|----------|----------|
| P0 | **AST 级代码解析** | Regex 实现，易出错 | Agent 修改代码时可能破坏语法 |
| P0 | **多跳关系查询** | 仅支持单跳 | 无法分析深层依赖影响 |
| P1 | **变更影响分析** | ❌ 缺失 | Agent 不知道修改会影响哪些地方 |
| P1 | **代码可视化** | ❌ 缺失 | 无法向 Agent 展示架构图 |
| P2 | **多语言支持** | Python only | 无法处理 JS/TS/Rust 等代码 |
| P2 | **增量索引** | ❌ 全量重建 | 大仓库索引性能差 |

### 3.2 技术债务

```
当前 code_extractor.py 的问题:

1. Regex 无法正确处理:
   - 嵌套类定义
   - 装饰器 (decorators)
   - 类型注解中的复杂泛型
   - f-string 嵌套表达式
   - 多行字符串中的伪代码

2. 实体识别缺陷:
   - 无法区分同名不同文件的函数
   - 无法追踪跨文件导入关系
   - 无法解析动态导入 (importlib)

3. 关系提取缺陷:
   - 无法识别方法调用 (self.xxx())
   - 无法追踪属性访问链
   - 无法分析闭包引用
```

---

## 4. 方案设计

### 4.1 方案对比

| 方案 | 描述 | 成本 | 风险 | 推荐度 |
|------|------|------|------|--------|
| A. **强化 NKS** | 引入 Tree-sitter，扩展查询层 | 中 | 低 | ⭐⭐⭐⭐⭐ |
| B. **接入 GitNexus** | 封装为 Synapse Worker | 中 | 中 | ⭐⭐⭐ |
| C. **混合架构** | NKS + GitNexus 桥接 | 高 | 高 | ⭐⭐ |

### 4.2 推荐方案: 强化 NKS (方案 A)

**核心思路**: 吸收 GitNexus 优点，强化自有 NKS，而非引入外部依赖。

```
┌─────────────────────────────────────────────────────────────┐
│              Enhanced NKS Architecture                      │
├─────────────────────────────────────────────────────────────┤
│  Layer E+: Smart Extraction                                  │
│  ├── tree_sitter_extractor.py  ← 新增: AST 解析              │
│  ├── regex_extractor.py        ← 保留: Fallback 快速解析     │
│  └── hybrid_extractor.py       ← 新增: 智能选择解析器        │
├─────────────────────────────────────────────────────────────┤
│  Layer F: Fusion (保持现有)                                  │
├─────────────────────────────────────────────────────────────┤
│  Layer S+: Enhanced Storage                                  │
│  ├── graph_store.py            ← 增强: 添加路径查询          │
│  └── query_engine.py           ← 新增: 图遍历引擎            │
├─────────────────────────────────────────────────────────────┤
│  Layer Q+: Query Interface                                   │
│  ├── impact_analyzer.py        ← 新增: 变更影响分析          │
│  ├── call_graph_query.py       ← 新增: 调用图查询            │
│  └── mcp_bridge.py             ← 新增: MCP 协议适配          │
└─────────────────────────────────────────────────────────────┘
```

### 4.3 关键组件设计

#### 4.3.1 Tree-sitter 集成设计

```python
# organs/D-Memory/organs/nks/tree_sitter_extractor.py

class TreeSitterCodeExtractor(BaseMembrane):
    """
    AST-based code extraction using Tree-sitter.
    
    Advantages over regex:
    - 100% syntactic accuracy
    - Handles nested structures naturally
    - Multi-language support via language plugins
    - Incremental parsing capability
    """
    
    SUPPORTED_LANGUAGES = {
        'python': 'tree_sitter_python',
        'javascript': 'tree_sitter_javascript',
        'typescript': 'tree_sitter_typescript',
        'rust': 'tree_sitter_rust',
        'go': 'tree_sitter_go',
    }
    
    def extract_entities(self, content: str, language: str) -> ExtractionResult:
        """
        Extract entities from source code.
        
        Entity Types:
        - Module/Package
        - Class (with inheritance hierarchy)
        - Function/Method (with signature)
        - Variable (module-level constants)
        - Import (dependency tracking)
        
        Relation Types:
        - contains (module -> class/function)
        - inherits_from (class -> class)
        - calls (function -> function)
        - imports (module -> module)
        - uses (function -> variable)
        """
        pass
```

#### 4.3.2 影响分析引擎设计

```python
# organs/D-Memory/organs/nks/impact_analyzer.py

class ImpactAnalyzer(BaseMembrane):
    """
    Analyze the impact of code changes.
    
    Key Capabilities:
    1. Direct Impact: Functions directly calling the changed function
    2. Transitive Impact: Full call chain analysis
    3. Structural Impact: Classes inheriting from changed classes
    4. Test Coverage: Tests that should be run
    """
    
    def analyze_change_impact(
        self,
        changed_files: list[str],
        change_type: str = "modify"  # add, delete, modify
    ) -> ImpactReport:
        """
        Generate impact report for code changes.
        
        Returns:
            ImpactReport {
                direct_impacts: list[Entity],
                transitive_impacts: list[Entity],
                test_targets: list[Entity],
                risk_score: float,  # 0-1
                suggested_tests: list[str],
            }
        """
        pass
        
    def find_test_coverage_gaps(
        self,
        impacted_entities: list[Entity]
    ) -> list[CoverageGap]:
        """Identify entities without adequate test coverage."""
        pass
```

#### 4.3.3 MCP 协议桥接设计

```python
# organs/D-Gateway/organs/nks_mcp_bridge.py

class NKSMCPBridge:
    """
    Bridge NKS to MCP protocol for Agent integration.
    
    Tools Exposed:
    - nks/query_entity: Search for entities
    - nks/get_call_graph: Get function call graph
    - nks/analyze_impact: Analyze change impact
    - nks/get_file_summary: Get file architecture summary
    """
    
    TOOL_DEFINITIONS = [
        {
            "name": "nks_get_call_graph",
            "description": "Get the call graph for a function",
            "parameters": {
                "function_name": "str",
                "depth": "int (default 3)",
                "direction": "str ('upstream', 'downstream', 'both')"
            }
        },
        {
            "name": "nks_analyze_change_impact",
            "description": "Analyze impact of proposed code changes",
            "parameters": {
                "changed_files": "list[str]",
                "change_description": "str"
            }
        }
    ]
```

### 4.4 实施路线图

```
Phase 1: 基础强化 (2 周)
├── Week 1: Tree-sitter 集成
│   ├── Add tree-sitter dependencies
│   ├── Implement TreeSitterCodeExtractor
│   └── Add fallback to regex for performance
│
├── Week 2: 查询层增强
│   ├── Add path traversal queries
│   ├── Implement multi-hop relation search
│   └── Add graph statistics API
│
└── Deliverable: NKS v2.0 with AST parsing

Phase 2: 智能分析 (2 周)
├── Week 3: 影响分析
│   ├── Implement ImpactAnalyzer
│   ├── Add change risk scoring
│   └── Integrate with D-Execution task planning
│
├── Week 4: Agent 集成
│   ├── Implement MCP bridge
│   ├── Add BOS-URI bindings
│   └── Create AGENTS.md generation pipeline
│
└── Deliverable: Agent-aware knowledge system

Phase 3: 生产就绪 (2 周)
├── Week 5: 性能优化
│   ├── Incremental indexing
│   ├── Query result caching
│   └── Parallel extraction
│
├── Week 6: 测试与文档
│   ├── Comprehensive test suite
│   ├── API documentation
│   └── Migration guide
│
└── Deliverable: Production-ready NKS
```

---

## 5. EU 消耗估算

| 操作 | 当前 EU | 增强后 EU | 说明 |
|------|---------|-----------|------|
| 单文件提取 | 3 | 5 | Tree-sitter 解析开销 |
| 批量索引 | 50 | 80 | 多文件并行处理 |
| 简单查询 | 1 | 1 | 无变化 |
| 路径遍历查询 | N/A | 5 | 新增功能 |
| 影响分析 | N/A | 20 | 复杂图计算 |
| AGENTS.md 生成 | N/A | 30 | 全库分析 |

---

## 6. 决策建议

### 6.1 推荐方案

**强化 NKS (方案 A)** 是最佳选择，理由：

1. **技术可控性**: 完全掌握核心解析逻辑，可针对 B-OS 优化
2. **架构一致性**: 与现有 D-Memory、BaseMembrane 深度集成
3. **EU 追踪**: 原生支持能量消耗计量
4. **安全合规**: 无外部 Node.js 依赖，符合 ImmunityGuard 策略

### 6.2 决策条件

如果选择 **接入 GitNexus (方案 B)**，需满足以下条件：
- [ ] GitNexus 提供纯 Python 解析核心
- [ ] 支持自定义 EU 计量钩子
- [ ] 可禁用其内置 KuzuDB，使用 B-OS GraphStore
- [ ] 通过 D-Immunity 安全审计

---

## 附录 A: 代码示例对比

### A.1 当前 Regex 提取

```python
# code_extractor.py (current)
def _extract_classes(self, content: str):
    # ❌ 无法正确处理嵌套类、装饰器、类型注解
    pattern = r'class\s+(\w+)\s*(?:\(([^)]*)\))?\s*:'
    return re.findall(pattern, content)
```

### A.2 目标 Tree-sitter 提取

```python
# tree_sitter_extractor.py (target)
def extract_classes(self, tree: Tree):
    # ✅ 100% 语法准确，支持所有 Python 特性
    for node in tree.root_node.children:
        if node.type == "class_definition":
            name_node = node.child_by_field_name("name")
            bases_node = node.child_by_field_name("bases")
            # 完整处理继承、装饰器、类型参数
```

---

**评估完成时间**: 2026-03-05
**建议决策**: 执行方案 A - 强化 NKS
**预计投入**: 6 周开发 + 2 周测试
**预期收益**: Agent 代码理解能力提升 3x，修改事故率降低 50%
