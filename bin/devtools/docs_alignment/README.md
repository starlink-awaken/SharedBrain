---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for README.md'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---

# 文档对齐工具 - O6 战役

文档 - 实现对齐自动化工具，用于扫描文档和代码库，识别差异并生成修复建议。

## 安装依赖

```bash
pip install pyyaml
```

## 快速开始

### 1. 扫描文档和代码

```bash
# 扫描 docs 目录和当前目录的代码
python -m docs.tools.cli scan --docs docs --code . --output output

# 只扫描文档
python -m docs.tools.cli scan --skip-code

# 只扫描代码
python -m docs.tools.cli scan --skip-docs
```

输出:
- `output/doc-ast.json` - 文档 AST
- `output/impl-manifest.json` - 实现清单

### 2. 生成差异报告

```bash
python -m docs.tools.cli diff \
  --doc-ast output/doc-ast.json \
  --impl-manifest output/impl-manifest.json \
  --output diff-report.json
```

### 3. 生成人类可读报告

```bash
# Markdown 格式
python -m docs.tools.cli report \
  --input diff-report.json \
  --output diff-report.md \
  --format markdown

# HTML 格式
python -m docs.tools.cli report \
  --input diff-report.json \
  --output diff-report.html \
  --format html
```

### 4. 自动修复差异

```bash
# 修复 Type A 差异（文档过时）
python -m docs.tools.cli fix \
  --input diff-report.json \
  --type A \
  --dry-run  # 试运行，不实际修改

# 自动确认所有修复
python -m docs.tools.cli fix \
  --input diff-report.json \
  --type A \
  --yes
```

### 5. CI 验证模式

```bash
# 验证对齐率是否达到 90%
python -m docs.tools.cli verify \
  --threshold 90 \
  --fail-on type_b \
  --output verify-result.json
```

## 差异类型

| 类型 | 描述 | 处理策略 |
|------|------|----------|
| Type A | 文档过时，实现已变更 | 自动更新文档 |
| Type B | 实现缺失，文档有定义 | 需要人工评估是否补充实现 |
| Type C | 文档错误，需重新描述 | 需要人工修正文档 |
| Type D | 实现偏差，需重构代码 | 需要人工对齐代码和文档 |

## API 使用

```python
from pathlib import Path
from docs.tools import DocStatementExtractor, ImplementationScanner, DiffAnalyzer

# 扫描文档
extractor = DocStatementExtractor()
documents = extractor.extract_from_directory(Path("docs"))
extractor.export_ast(Path("output/doc-ast.json"))

# 扫描代码
scanner = ImplementationScanner(Path("."))
manifest = scanner.scan()
scanner.export_manifest(Path("output/impl-manifest.json"))

# 分析差异
analyzer = DiffAnalyzer()
report = analyzer.analyze(
    Path("output/doc-ast.json"),
    Path("output/impl-manifest.json")
)
analyzer.export_report(Path("diff-report.json"))

# 查看结果
print(f"对齐率：{report.matched_count / report.total_declarations * 100:.1f}%")
print(f"差异分布：A={report.diff_type_a}, B={report.diff_type_b}, "
      f"C={report.diff_type_c}, D={report.diff_type_d}")
```

## 输出格式

### doc-ast.json

```json
{
  "documents": [
    {
      "source_file": "docs/architecture.md",
      "frontmatter": {"Type": "Architecture"},
      "declarations": [
        {
          "id": "SymphonyStageManager",
          "type": "component",
          "name": "SymphonyStageManager",
          "description": "交响协议阶段管理器",
          "line_number": 45
        }
      ]
    }
  ]
}
```

### impl-manifest.json

```json
{
  "source_root": ".",
  "summary": {
    "modules": 50,
    "classes": 120,
    "functions": 200,
    "methods": 450
  },
  "classes": [...],
  "functions_and_methods": [...]
}
```

### diff-report.json

```json
{
  "summary": {
    "total_declarations": 300,
    "total_entities": 770,
    "matched": 270,
    "unmatched_doc": 30,
    "diff_type_a": 10,
    "diff_type_b": 15,
    "diff_type_c": 3,
    "diff_type_d": 2,
    "alignment_rate": "90.0%"
  },
  "recommendations": [...],
  "detailed_matches": [...]
}
```

## 项目结构

```
docs/tools/
├── __init__.py          # 模块导出
├── cli.py               # CLI 入口
├── doc_extractor.py     # 文档声明提取器
├── impl_scanner.py      # 代码实现扫描器
├── diff_analyzer.py     # 差异分析器
└── README.md            # 使用说明
```

## 验收标准

- [x] 文档对齐率 69% → 90%+
- [ ] Type A 差异清零
- [ ] CI 检查通过率 100%

## 相关文档

- [O6 文档对齐战役计划](../../25-implementation/active/20260303-architecture-evolution-execution-plan/technical-packages/O6-doc-alignment-plan.md)
