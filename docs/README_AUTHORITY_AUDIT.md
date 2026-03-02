# Authority 审计工具

## 快速开始

### 运行审计

```bash
# 基本审计（文本格式）
python3 bin/devtools/authority_audit.py

# 查看树状结构
python3 bin/devtools/authority_audit.py --format tree

# JSON 输出
python3 bin/devtools/authority_audit.py --format json

# 详细模式
python3 bin/devtools/authority_audit.py --verbose

# 过滤特定路径
python3 bin/devtools/authority_audit.py --filter organs/D-Execution

# 检测 Authority 冲突
python3 bin/devtools/authority_audit.py --conflicts

# 验证约束传播
python3 bin/devtools/authority_audit.py --constraints

# 自动修复损坏的引用
python3 bin/devtools/authority_audit.py --fix

# 生成 Graphviz 可视化
python3 bin/devtools/authority_audit.py --graphviz
python3 bin/devtools/authority_audit.py --graphviz --graphviz-output my_graph
```

## 功能特性

### ✅ 已实现

1. **文件扫描**：扫描所有 Markdown 文件，解析 YAML Frontmatter
2. **图结构构建**：将 Authority 关系构建为有向图
3. **完整性检查**：
   - 缺失 Authority 检测
   - 损坏引用检测
   - 循环依赖检测
   - 孤立节点检测
4. **链路追踪**：追踪每个文件的 Authority 链到根节点
5. **多输出格式**：文本、树状、JSON
6. **多 Authority 支持**：
   - 列表格式解析
   - 逗号分隔格式解析
   - 冲突检测
7. **约束传播验证**：验证上游约束是否被遵守
8. **自动修复**：使用模糊匹配自动修复损坏的引用
9. **Graphviz 可视化**：生成 Authority 依赖图
10. **CI/CD 集成**：GitHub Actions 工作流

### 🎉 所有高优先级功能已完成

## 审计结果

### 成功指标
- ✅ 总文件数：556
- ✅ 有 Frontmatter：441 (79.6%)
- ✅ 有 Authority：297 (53.6%)
- ✅ 有效链路：284 (95.6%)
- ✅ 循环依赖：0
- ✅ Authority 冲突：0
- ✅ 约束违反：0

### 问题指标
- ⚠️ 缺失 Authority：144
- ⚠️ 损坏的引用：12
- ⚠️ 孤立节点：13

## 使用场景

### 场景 1：单个 Authority

```yaml
---
Type: Domain
Status: Production
Authority: R0-ACT-SYS-ST01-04_membrane_specification.md
Layer: D
Constraint: [!!] ZeroTrust_Enforcement
---
```

### 场景 2：多个 Authority（逗号分隔）

```yaml
---
Type: Domain
Status: Production
Layer: D
Constraint: [!!] ZeroTrust_Enforcement
---
```

### 场景 3：多个 Authority（列表格式，推荐）

```yaml
---
Type: Domain
Status: Production
  - R0-ACT-SYS-ST01-04_membrane_specification.md
  - R0-ACT-SYS-AX01-08_membrane_protocol.md
Layer: D
Constraint: [!!] ZeroTrust_Enforcement
---
```

## Authority 层次结构

```
根节点（Authority: SELF）
├── R0-ACT-SYS-AX01-01_prime_axiom.md
│   ├── R0-ACT-SYS-GN01-02_genesis.md
│   │   ├── Z-Core/L0-Genome/rules/* (185 files)
│   │   ├── Z-Core/L1-Intent/rules/* (5 files)
│   │   └── Z-Core/L2-Law/rules/*
│   ├── R0-ACT-SYS-AX01-07_soft_coding_axiom.md
│   │   └── docs/* (7 files)
│   └── R0-ACT-SYS-AX01-13_omni_bus_axiom.md
│       └── organs/D-Execution/*
```

## 文档

- **完整文档**：[docs/AUTHORITY_AUDIT.md](AUTHORITY_AUDIT.md)
- **实现总结**：[docs/AUTHORITY_AUDIT_SUMMARY.md](AUTHORITY_AUDIT_SUMMARY.md)
- **示例代码**：[bin/examples/multi_authority_example.py](../bin/examples/multi_authority_example.py)

## 常见问题

### Q: 如何添加 Authority？

A: 编辑文件的 YAML Frontmatter，添加 Authority 字段：

```yaml
---
Type: Domain
Status: Production
Layer: D
Constraint: [!!] Constraint_Name
---
```

### Q: 如何验证 Authority？

A: 运行审计工具：

```bash
python3 bin/devtools/authority_audit.py --filter path/to/file.md
```

### Q: 什么是孤立节点？

A: 无法追溯到根节点（Authority: SELF）的文件。通常是由于引用了不存在的文件或路径错误。

### Q: 如何修复损坏的引用？

A:
1. 确认引用的文件是否存在
2. 运行自动修复：`python3 bin/devtools/authority_audit.py --fix`
3. 重新运行审计验证

## 最佳实践

1. **单一权威优先**：尽量使用单一 Authority，保持简单
2. **层级清晰**：Authority 链应该清晰反映系统的层级结构
3. **避免循环**：确保没有循环依赖
4. **文档更新**：当移动或重命名文件时，更新相关的 Authority 引用
5. **定期审计**：定期运行审计工具，确保 Authority 链的有效性

## 技术细节

### 核心类

- **FileInfo**：存储文件信息
- **AuditResult**：审计结果
- **AuthorityAuditor**：核心审计器

### 算法

- **DFS 循环检测**：检测循环依赖
- **BFS 孤立节点检测**：检测无法追溯到根的文件

### 性能

- 扫描时间：~2 秒
- 文件数量：556
- Authority 链接：285
- 内存使用：~50 MB

### CI/CD

自动化审计集成在 `.github/workflows/authority-audit.yml`：
- 每次 push 和 pull request 自动运行
- 上传审计结果为 artifacts
- 在 PR 中自动评论审计结果
- 如果发现问题，CI 将失败

## 贡献

欢迎贡献！请参考 [docs/AUTHORITY_AUDIT_SUMMARY.md](docs/AUTHORITY_AUDIT_SUMMARY.md) 了解未来改进方向。

## 许可证

与 SharedBrain 项目保持一致。
