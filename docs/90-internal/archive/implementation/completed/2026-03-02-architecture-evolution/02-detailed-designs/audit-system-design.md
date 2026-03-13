---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Updated: '2026-03-14'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: Auto-generated metadata for audit-system-design.md
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# 审计机制详细设计

**版本**: 1.0.0
**作者**: @Kiro
**日期**: 2026-03-02
**状态**: 详细设计，待审批
## 🛡️ 生物学隐喻：免疫系统

审计机制对应免疫系统的"自我/非我识别"：
- 语法审计 = 先天免疫（快速识别明显异常）
- 语义审计 = 适应性免疫（深度分析潜在风险）
- 行为审计 = 免疫记忆（基于历史经验判断）
## 📝 Layer 1: 语法审计

### 目标
快速检查代码是否能编译/解析

### 检查项
- Python: `ast.parse()`
- JavaScript: `esprima.parse()`
- TypeScript: `tsc --noEmit`
- JSON: `json.loads()`
- YAML: `yaml.safe_load()`

### 实现

```python
class SyntaxAuditor(BaseMembrane):
    """语法审计器"""

    def audit(self, staging_id: str) -> AuditResult:
        """执行语法审计"""
        self._constraint_check(f"syntax_audit: {staging_id}")

        staging_dir = f"/tmp/sharedbrain/staging/{staging_id}/"
        metadata = self._load_metadata(staging_dir)

        errors = []
        for file_path in metadata["modified_files"]:
            file_full_path = os.path.join(staging_dir, "changes", file_path)

            # 根据文件扩展名选择解析器
            ext = os.path.splitext(file_path)[1]

            try:
                if ext == ".py":
                    self._check_python(file_full_path)
                elif ext in [".js", ".jsx"]:
                    self._check_javascript(file_full_path)
                elif ext in [".ts", ".tsx"]:
                    self._check_typescript(file_full_path)
                elif ext == ".json":
                    self._check_json(file_full_path)
                elif ext in [".yaml", ".yml"]:
                    self._check_yaml(file_full_path)
            except SyntaxError as e:
                errors.append({
                    "file": file_path,
                    "error": str(e),
                    "line": getattr(e, "lineno", None)
                })

        if errors:
            return AuditResult(
                status="failed",
                layer="syntax",
                errors=errors,
                message="Syntax errors detected"
            )

        return AuditResult(
            status="passed",
            layer="syntax",
            message="Syntax check passed"
        )

    def _check_python(self, file_path: str) -> None:
        """检查 Python 语法"""
        with open(file_path, "r") as f:
            code = f.read()
        ast.parse(code)  # 会抛出 SyntaxError

    def _check_javascript(self, file_path: str) -> None:
        """检查 JavaScript 语法"""
        result = subprocess.run(
            ["node", "-c", file_path],
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            raise SyntaxError(result.stderr)
```
## 🧪 Layer 3: 行为审计

### 目标
运行时检查代码执行效果

### 检查项
- 测试执行（单元测试、集成测试）
- 沙盒运行（隔离执行，观察行为）
- Diff 分析（对比预期效果）
- 性能测试（资源消耗）

### 实现

```python
class BehavioralAuditor(BaseMembrane):
    """行为审计器"""

    def audit(self, staging_id: str) -> AuditResult:
        """执行行为审计"""
        self._constraint_check(f"behavioral_audit: {staging_id}")

        staging_dir = f"/tmp/sharedbrain/staging/{staging_id}/"
        metadata = self._load_metadata(staging_dir)

        issues = []

        # 1. 运行测试
        test_result = self._run_tests(staging_dir)
        if not test_result["passed"]:
            issues.append({
                "type": "test_failure",
                "severity": "high",
                "message": f"Tests failed: {test_result['failures']}",
                "details": test_result
            })

        # 2. 沙盒执行（可选）
        if self._should_sandbox_run(metadata):
            sandbox_result = self._sandbox_run(staging_dir)
            if sandbox_result["has_issues"]:
                issues.extend(sandbox_result["issues"])

        # 3. Diff 分析
        diff_issues = self._analyze_diff(staging_dir)
        issues.extend(diff_issues)

        # 4. 性能检查
        perf_issues = self._check_performance(staging_dir)
        issues.extend(perf_issues)

        if any(i["severity"] == "critical" for i in issues):
            return AuditResult(
                status="failed",
                layer="behavioral",
                issues=issues,
                message="Behavioral issues detected"
            )

        return AuditResult(
            status="passed",
            layer="behavioral",
            issues=issues,
            message="Behavioral check passed"
        )

    def _run_tests(self, staging_dir: str) -> Dict:
        """运行测试"""
        # 临时应用修改到测试环境
        test_env = self._create_test_env(staging_dir)

        # 运行测试
        result = subprocess.run(
            ["pytest", "-v", "--tb=short"],
            cwd=test_env,
            capture_output=True,
            text=True,
            timeout=300  # 5 分钟超时
        )

        passed = result.returncode == 0

        return {
            "passed": passed,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "failures": self._parse_test_failures(result.stdout)
        }

    def _analyze_diff(self, staging_dir: str) -> List[Dict]:
        """分析 diff"""
        issues = []

        diff_path = os.path.join(staging_dir, "diff.patch")
        with open(diff_path, "r") as f:
            diff_content = f.read()

        # 检查大规模删除
        lines = diff_content.split("\n")
        deletions = len([l for l in lines if l.startswith("-")])
        additions = len([l for l in lines if l.startswith("+")])

        if deletions > 1000:
            issues.append({
                "type": "large_deletion",
                "severity": "warning",
                "message": f"Large number of deletions: {deletions} lines"
            })

        if additions > 5000:
            issues.append({
                "type": "large_addition",
                "severity": "warning",
                "message": f"Large number of additions: {additions} lines"
            })

        return issues
```
## 📊 审计结果数据结构

```python
@dataclass
class AuditResult:
    """单层审计结果"""
    status: str  # "passed" | "failed" | "warning"
    layer: str   # "syntax" | "semantic" | "behavioral"
    errors: List[Dict] = field(default_factory=list)
    issues: List[Dict] = field(default_factory=list)
    message: str = ""

@dataclass
class AuditReport:
    """完整审计报告"""
    staging_id: str
    final_status: str = "pending"  # "approved" | "rejected" | "requires_approval"
    results: Dict[str, AuditResult] = field(default_factory=dict)
    rejection_reason: str = ""
    approval_reason: str = ""
    timestamp: float = field(default_factory=time.time)

    def add_result(self, layer: str, result: AuditResult) -> None:
        """添加审计结果"""
        self.results[layer] = result
```

---

**[Kiro 签名]**
文档创建日期: 2026-03-02
版本: 1.0.0
状态: 待审批
