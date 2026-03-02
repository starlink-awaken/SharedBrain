# Authority 多权威支持设计文档

## 概述

Authority 字段支持单个或多个权威引用，用于追溯文件的合法性来源和约束基础。

## YAML 格式

### 单个 Authority（当前格式）

```yaml
---
Type: Domain
Status: Production
Authority: R0-ACT-SYS-ST01-04_membrane_specification.md
Layer: D
Constraint: [!!] ZeroTrust_Enforcement
---
```

### 多个 Authority（新支持）

#### 方式 1：列表格式（推荐）

```yaml
---
Type: Domain
Status: Production
  - R0-ACT-SYS-ST01-04_membrane_specification.md
  - R0-ACT-SYS-AX01-07_soft_coding_axiom.md
Layer: D
Constraint: [!!] ZeroTrust_Enforcement
---
```

#### 方式 2：逗号分隔格式

```yaml
---
Type: Domain
Status: Production
Layer: D
Constraint: [!!] ZeroTrust_Enforcement
---
```

## Authority 层次结构

```
根节点（Authority: SELF）
├── R0-ACT-SYS-AX01-01_prime_axiom.md (最高公理)
│   ├── R0-ACT-SYS-GN01-02_genesis.md (创世协议)
│   │   ├── Z-Core/L0-Genome/rules/*.md (基因规则)
│   │   ├── Z-Core/L1-Intent/rules/*.md (意图规则)
│   │   └── Z-Core/L2-Law/rules/*.md (法律规则)
│   ├── R0-ACT-SYS-AX01-07_soft_coding_axiom.md (软编码公理)
│   │   └── docs/*/*.md (文档)
│   └── R0-ACT-SYS-AX01-13_omni_bus_axiom.md (总线公理)
│       └── organs/D-Execution/*.md (执行域)
└── SOUL.md (最高权威)
    └── nucleus/Z-Core/L2-Law/rules/R2-ACT-SYS-AX01-00_Truth_Seeking_Protocol.md
```

## 审计规则

### 1. 完整性检查
- ✅ 所有应有 Authority 的文件必须有 Authority 字段
- ✅ Authority 引用的文件必须存在
- ✅ 必须能追溯到根节点（Authority: SELF 或类似根权威）

### 2. 一致性检查
- ✅ 没有循环依赖
- ✅ 没有孤立节点（无法追溯到根的文件）
- ✅ Authority 链必须有效

### 3. 约束传播检查
- ✅ 上游文件的约束必须被下游文件遵守
- ✅ 如果父文件有 `[!!]` 约束，子文件必须验证是否遵守
- ✅ 如果父文件定义了格式标准，子文件必须符合

### 4. 多 Authority 特定检查
- ✅ 多个 Authority 之间不能冲突
- ✅ 多个 Authority 应该指向同一层级的规范（例如：都是 L0 层或都是 L1 层）
- ✅ 多个 Authority 应该有明确的优先级（第一个为主要权威）

## 使用场景

### 场景 1：继承多个规范

当一个文件需要符合多个规范时：

```yaml
# organs/D-Execution/README.md
  - Z-Spore/dna/R0-ACT-SYS-AX01-13_omni_bus_axiom.md  # 总线规范
  - Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md  # 微内核规范
```

### 场景 2：跨层引用

当一个文件同时引用不同层的规范时：

```yaml
# docs/20-architecture/README.md
  - R0-ACT-SYS-AX01-07_soft_coding_axiom.md  # L0 层公理
  - R0-ACT-SYS-ST01-03_document_standard.md  # L0 层标准
```

### 场景 3：辅助权威

当有一个主要权威和一个辅助权威时：

```yaml
# organs/D-Immunity/README.md
  - R0-ACT-SYS-ST01-04_membrane_specification.md  # 主要规范
  - R0-ACT-SYS-AX01-08_membrane_protocol.md  # 辅助协议
```

## 审计工具使用

### 基本审计

```bash
python3 bin/devtools/authority_audit.py
```

### 查看树状结构

```bash
python3 bin/devtools/authority_audit.py --format tree
```

### JSON 输出

```bash
python3 bin/devtools/authority_audit.py --format json
```

### 详细信息

```bash
python3 bin/devtools/authority_audit.py --verbose
```

### 过滤特定路径

```bash
python3 bin/devtools/authority_audit.py --filter organs/D-Execution
```

### 检测 Authority 冲突

```bash
python3 bin/devtools/authority_audit.py --conflicts
```

### 验证约束传播

```bash
python3 bin/devtools/authority_audit.py --constraints
```

### 自动修复损坏的引用

```bash
python3 bin/devtools/authority_audit.py --fix
```

### 生成 Graphviz 可视化

```bash
python3 bin/devtools/authority_audit.py --graphviz
python3 bin/devtools/authority_audit.py --graphviz --graphviz-output my_graph
```

## 实现状态

### 已完成
- ✅ Authority 字段解析（支持单个）
- ✅ Authority 字段解析（支持多个，包括列表格式和逗号分隔）
- ✅ 图结构构建
- ✅ 循环依赖检测
- ✅ 孤立节点检测
- ✅ 链路追踪
- ✅ 基础审计报告
- ✅ 多 Authority YAML 列表解析
- ✅ 约束传播验证
- ✅ 优先级处理（第一个 Authority 为主要权威）
- ✅ 冲突检测（检测跨层引用和重复类型）
- ✅ 上游约束自动验证
- ✅ 可视化图谱生成（Graphviz）
- ✅ 自动修复损坏引用（模糊匹配）
- ✅ CI/CD 集成（GitHub Actions）

### 所有高优先级功能已完成

## 未来改进

1. **Web UI**：提供 Web 界面查看和编辑 Authority 链
2. **约束测试**：自动运行测试验证约束遵守情况
3. **智能推荐**：根据文件内容自动推荐合适的 Authority
4. **版本追踪**：追踪 Authority 链的变更历史
5. **影响分析**：分析修改一个 Authority 对所有下游文件的影响

## 示例

### 有效的 Authority 链

```
README.md
└── nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md (Authority: SELF)
    ✅ 有效：追溯到根节点
```

### 有效的多 Authority

```
organs/D-Execution/README.md
├── Z-Spore/dna/R0-ACT-SYS-AX01-13_omni_bus_axiom.md
│   └── Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md (Authority: SELF)
└── Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
    └── Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md (Authority: SELF)
    ✅ 有效：都追溯到同一根节点
```

### 无效的 Authority 引用

```
organs/D-Genesis/organs/R3-ACT-GEN-new_agents.md
└── 00-soul/02-morphogenesis/03-agent-ontology.md
    ❌ 无效：文件不存在
```

### 孤立节点

```
nucleus/Z-Core/L2-Law/README.md
└── nucleus/Z-Core/L0-Genome/  (目录，不是文件)
    ❌ 无效：无法追溯到根节点
```

## 最佳实践

1. **单一权威优先**：尽量使用单一权威，保持简单
2. **层级清晰**：Authority 链应该清晰反映系统的层级结构
3. **避免循环**：确保没有循环依赖
4. **文档更新**：当移动或重命名文件时，更新相关的 Authority 引用
5. **定期审计**：定期运行审计工具，确保 Authority 链的有效性
