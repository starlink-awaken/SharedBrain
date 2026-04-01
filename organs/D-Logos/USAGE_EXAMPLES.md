---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for USAGE_EXAMPLES.md'
Tags:
- auto-metadata
Authority: organs/D-Logos/AGENTS.md
---

# D-Logos 使用示例

**版本**: 2.1.0
**状态**: 生产就绪
**作者**: @Kiro
**日期**: 2026-03-05

---

## 目录

- [需求管理](#需求管理)
- [对齐验证](#对齐验证)
- [元验证](#元验证)
- [元演化](#元演化)
- [CLI 使用](#cli-使用)

---

## 需求管理

### 创建需求

```python
from pathlib import Path
from organs.D_Logos.organs import (
    RequirementManager,
    RequirementType,
    RequirementStatus,
)

# 初始化管理器
manager = RequirementManager(Path("."))

# 创建需求
req = manager.create_requirement(
    title="实现用户登录功能",
    req_type=RequirementType.FUNCTIONAL,
    description="用户可以通过邮箱和密码登录系统",
    priority="P0",
    author="@Kiro",
)

print(f"创建需求: {req.id} - {req.title}")

# 添加验收标准
req.acceptance_criteria = [
    "用户可以输入邮箱和密码",
    "系统验证凭据",
    "登录成功后跳转到首页",
    "登录失败显示错误信息",
]

# 保存需求
manager.save_requirements()
```

### 加载和更新需求

```python
from pathlib import Path
from organs.D_Logos.organs import (
    RequirementManager,
    RequirementStatus,
)

manager = RequirementManager(Path("."))
manager.load_requirements()

# 更新需求
req = manager.update_requirement(
    "REQ-001",
    description="更新后的描述",
    priority="P1",
)

# 变更状态
manager.change_status("REQ-001", RequirementStatus.REVIEW)

# 关联到代码
manager.link_to_code("REQ-001", "auth.login_user")
manager.link_to_code("REQ-001", "auth.validate_credentials")

# 关联到测试
manager.link_to_test("REQ-001", "test_login_success")
manager.link_to_test("REQ-001", "test_login_failure")
```

### 需求追踪矩阵

```python
from pathlib import Path
from organs.D_Logos.organs import RequirementManager

manager = RequirementManager(Path("."))
manager.load_requirements()

matrix = manager.get_traceability_matrix()

print(f"需求总数: {len(matrix.requirements)}")
print(f"覆盖率: {matrix.coverage:.1f}%")
print(f"代码关联: {len(matrix.code_links)}")
print(f"测试关联: {len(matrix.test_links)}")

# 导出
manager.export_json(Path("requirements-export.json"))
```

---

## 对齐验证

### 扫描文档和代码

```python
from pathlib import Path
from organs.D_Logos.organs import AlignmentEngine

engine = AlignmentEngine(Path("."))

# 扫描
scan_result = engine.scan(
    docs_dir=Path("docs"),
    code_dir=Path("organs"),
)

print(f"文档数: {scan_result.doc_count}")
print(f"代码实体数: {scan_result.code_entity_count}")
```

### 分析差异

```python
from pathlib import Path
from organs.D_Logos.organs import AlignmentEngine

engine = AlignmentEngine(Path("."))

report = engine.analyze(
    doc_ast_path=Path("output/doc-ast.json"),
    impl_manifest_path=Path("output/impl-manifest.json"),
)

print(f"对齐率: {report.alignment_rate:.1f}%")
print(f"问题数: {len(report.issues)}")
print(f"严重问题: {report.by_severity.get('critical', 0)}")
print(f"高优先级: {report.by_severity.get('high', 0)}")

# 生成报告
engine.generate_report(
    output_path=Path("alignment-report.md"),
    format="markdown",
    enhanced_report=report,
)
```

---

## 元验证

### 运行基准测试

```python
from pathlib import Path
from organs.D_Logos.organs import MetaValidateEngine

engine = MetaValidateEngine(Path("."))

# 运行基准测试
benchmark = engine.run_benchmark("tiny")

print(f"测试套件: {benchmark.suite_name}")
print(f"总测试: {benchmark.total_tests}")
print(f"通过: {benchmark.passed_tests}")
print(f"失败: {benchmark.failed_tests}")
print(f"通过率: {benchmark.pass_rate:.1%}")
print(f"耗时: {benchmark.duration:.2f}s")
```

### 验证对齐结果

```python
from pathlib import Path
from organs.D_Logos.organs import MetaValidateEngine, GroundTruth

engine = MetaValidateEngine(Path("."))

# 创建基准真值
ground_truth = GroundTruth.create_from_audit(
    project="SharedBrain",
    version="1.0.0",
    files={},
    expected_alignment={
        "issues": [
            {"declaration_name": "missing_func", "description": "缺少实现"},
        ],
    },
)

# 验证对齐结果
class MockAlignmentReport:
    id = "report-001"
    total_declarations = 100
    total_entities = 120
    matched_count = 90
    issues = []

verification = engine.verify_alignment_result(
    MockAlignmentReport(),
    ground_truth=ground_truth,
)

print(f"状态: {verification.status.value}")
print(f"置信度: {verification.confidence.score:.3f}")
print(f"精确率: {verification.confidence.precision:.3f}")
print(f"召回率: {verification.confidence.recall:.3f}")
print(f"误报: {len(verification.false_positives)}")
print(f"漏报: {len(verification.false_negatives)}")
```

### 检测误报和漏报

```python
from pathlib import Path
from organs.D_Logos.organs import MetaValidateEngine

engine = MetaValidateEngine(Path("."))

# 检测误报
class MockIssue:
    declaration_name = "test_func"
    description = "deprecated API"
    id = "issue-001"

class MockReport:
    issues = [MockIssue()]

false_positives = engine.detect_false_positives(MockReport())
print(f"发现误报: {len(false_positives)}")

# 检测漏报
code_entities = [
    {"id": "func1", "name": "public_api"},
    {"id": "func2", "name": "internal_func"},
]
declarations = [
    {"id": "func2", "name": "internal_func"},
]

false_negatives = engine.detect_false_negatives(code_entities, declarations)
print(f"发现漏报: {len(false_negatives)}")
```

---

## 元演化

### 分析代码变更

```python
from pathlib import Path
from organs.D_Logos.organs import MetaEvolveEngine

engine = MetaEvolveEngine(Path("."))

# 变更前代码
before_code = ""

# 变更后代码
after_code = """
def new_feature(x: int, y: str) -> bool:
    \"\"\"新增功能\"\"\"
    return True
"""

# 分析变更
semantics = engine.analyze_code_changes(
    before_code=before_code,
    after_code=after_code,
    file_path="module.py",
)

print(f"变更类型: {semantics.change_type.value}")
print(f"影响级别: {semantics.impact_level.value}")
print(f"置信度: {semantics.confidence:.2f}")
print(f"破坏性: {'是' if semantics.breaking else '否'}")
print(f"受影响实体: {semantics.affected_entities}")
```

### 生成文档更新建议

```python
from pathlib import Path
from organs.D_Logos.organs import MetaEvolveEngine

engine = MetaEvolveEngine(Path("."))

# 分析变更（见上例）
semantics = engine.analyze_code_changes(before_code, after_code, "module.py")

# 当前文档
current_doc = """
# API 参考

## 现有功能
...
"""

# 生成建议
suggestions = engine.generate_update_suggestions(semantics, current_doc)

print(f"建议数: {len(suggestions)}")
for i, suggestion in enumerate(suggestions, 1):
    print(f"{i}. [{suggestion.confidence:.2f}] {suggestion.type.value}")
    print(f"   {suggestion.description}")
    print(f"   建议: {suggestion.suggestion}")
```

### 预测影响

```python
from pathlib import Path
from organs.D_Logos.organs import MetaEvolveEngine

engine = MetaEvolveEngine(Path("."))

semantics = engine.analyze_code_changes(before_code, after_code, "module.py")

# 预测影响
impact = engine.predict_impact(semantics)

print(f"受影响文档: {impact.affected_docs}")
print(f"受影响章节: {impact.affected_sections}")
print(f"预计工作量: {impact.estimated_effort}")
print(f"优先级: {impact.priority}")
```

### 半自动更新

```python
from pathlib import Path
from organs.D_Logos.organs import MetaEvolveEngine, UpdateSuggestion

engine = MetaEvolveEngine(Path("."))

# 生成建议
semantics = engine.analyze_code_changes(before_code, after_code, "module.py")
suggestions = engine.generate_update_suggestions(semantics, current_doc)

# 半自动更新
def approve_callback(suggestion: UpdateSuggestion) -> bool:
    print(f"建议: {suggestion.description}")
    print(f"置信度: {suggestion.confidence:.2f}")
    # 这里可以询问用户或自动判断
    return suggestion.confidence >= 0.8

result = engine.auto_update(suggestions, approve_callback)

print(f"成功: {result.success}")
print(f"已应用: {len(result.applied_suggestions)}")
print(f"已跳过: {len(result.failed_suggestions)}")
print(f"备注: {result.notes}")
```

---

## CLI 使用

### 基础命令

```bash
# 扫描文档和代码
python -m organs.D_Logos.organs.cli scan --docs docs --code organs

# 生成差异报告
python -m organs.D_Logos.organs.cli diff --output diff-report.json

# 生成人类可读报告
python -m organs.D_Logos.organs.cli report --input diff-report.json --format markdown

# 自动修复
python -m organs.D_Logos.organs.cli fix --input diff-report.json --type A --dry-run

# CI 验证
python -m organs.D_Logos.organs.cli verify --threshold 90 --fail-on type_b
```

### 增强命令

```bash
# 增强版对齐验证
python -m organs.D_Logos.organs.cli align --docs docs --code organs --format markdown

# 需求管理
python -m organs.D_Logos.organs.cli req create --title "新功能" --type functional --priority P0
python -m organs.D_Logos.organs.cli req list
python -m organs.D_Logos.organs.cli req link --req REQ-001 --code module.function
python -m organs.D_Logos.organs.cli req export --output requirements.json

# 元验证
python -m organs.D_Logos.organs.cli meta-validate --benchmark tiny --output meta-validate.json

# 元演化
python -m organs.D_Logos.organs.cli meta-evolve --before old.py --after new.py --doc README.md --output suggestions.json
```

---

## 完整工作流示例

```python
"""完整的 D-Logos 工作流示例"""

from pathlib import Path
from organs.D_Logos.organs import (
    AlignmentEngine,
    RequirementManager,
    RequirementType,
    RequirementStatus,
    MetaValidateEngine,
    MetaEvolveEngine,
)

# 1. 需求管理
print("=== 1. 需求管理 ===")
req_manager = RequirementManager(Path("."))

# 创建需求
req = req_manager.create_requirement(
    title="实现文档对齐功能",
    req_type=RequirementType.FUNCTIONAL,
    description="自动验证文档与代码的一致性",
    priority="P0",
)
req_manager.save_requirements()

# 2. 对齐验证
print("\n=== 2. 对齐验证 ===")
align_engine = AlignmentEngine(Path("."))

# 扫描
scan_result = align_engine.scan(
    docs_dir=Path("docs"),
    code_dir=Path("organs"),
)

# 分析
report = align_engine.analyze(
    doc_ast_path=scan_result.doc_ast_path,
    impl_manifest_path=scan_result.impl_manifest_path,
)

print(f"对齐率: {report.alignment_rate:.1f}%")

# 3. 元验证
print("\n=== 3. 元验证 ===")
meta_validate = MetaValidateEngine(Path("."))

# 运行基准测试
benchmark = meta_validate.run_benchmark("tiny")
print(f"基准测试通过率: {benchmark.pass_rate:.1%}")

# 4. 元演化（模拟代码变更）
print("\n=== 4. 元演化 ===")
meta_evolve = MetaEvolveEngine(Path("."))

before_code = ""
after_code = """
def new_alignment_feature():
    \"\"\"新增对齐功能\"\"\"
    pass
"""

semantics = meta_evolve.analyze_code_changes(
    before_code, after_code, "alignment.py"
)
print(f"变更类型: {semantics.change_type.value}")

# 5. 关联需求到代码
print("\n=== 5. 关联追踪 ===")
req_manager.link_to_code(req.id, "AlignmentEngine.analyze")
req_manager.change_status(req.id, RequirementStatus.IMPLEMENTED)
req_manager.save_requirements()

# 6. 生成追踪矩阵
print("\n=== 6. 追踪矩阵 ===")
matrix = req_manager.get_traceability_matrix()
print(f"需求覆盖率: {matrix.coverage:.1f}%")

print("\n✅ 完整工作流完成!")
```

---

## 最佳实践

### 需求管理

1. **创建需求时**：提供清晰的标题和详细描述
2. **设置优先级**：P0（阻塞）、P1（重要）、P2（次要）
3. **关联代码**：实现后立即关联到相应的代码实体
4. **关联测试**：添加测试用例来验证需求
5. **定期更新**：保持需求状态与实际进度同步

### 对齐验证

1. **定期扫描**：建议每次提交后运行对齐检查
2. **设置阈值**：根据项目需要设置合适的对齐率阈值
3. **审查差异**：Type B 差异需要特别关注
4. **及时修复**：优先修复 Type A 和 Type C 差异

### 元验证

1. **运行基准测试**：每次修改验证工具后运行基准测试
2. **审查误报**：定期检查误报，优化验证规则
3. **补充漏报**：发现漏报时及时添加匹配模式
4. **建立基准真值**：通过人工审核建立可靠的基准

### 元演化

1. **分析变更**：每次代码变更后分析影响
2. **审查建议**：高置信度建议可以自动应用
3. **学习模式**：记录应用成功的更新模式
4. **人工审核**：中等和低置信度建议需要人工确认

---

## 故障排查

### 导入错误

**问题**: `ModuleNotFoundError: No module named 'organs'`

**解决**: 确保从项目根目录运行，或正确设置 `sys.path`

```python
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
```

### 需求加载失败

**问题**: `load_requirements()` 没有加载需求

**解决**: 检查 JSON 文件格式是否正确

```python
import json
data = json.load(open("data/requirements/requirements.json"))
print(len(data.get("requirements", [])))
```

### 对齐率为 0

**问题**: 对齐率显示为 0%

**解决**: 检查扫描是否正确生成了文档 AST 和实现清单

```bash
ls -la output/
cat output/doc-ast.json | head -20
```

---

**[@Kiro 签名]**
Version: 2.1.0
Date: 2026-03-05
Status: PRODUCTION_READY
