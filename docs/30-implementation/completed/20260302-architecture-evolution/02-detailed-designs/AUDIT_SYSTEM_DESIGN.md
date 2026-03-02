# 审计机制详细设计

**版本**: 1.0.0  
**作者**: @Kiro  
**日期**: 2026-03-02  
**状态**: 详细设计，待审批

---

## 📋 概述

本文档详细描述 SharedBrain 的三层审计机制，确保 Agent 执行结果的质量和安全性。

---

## 🛡️ 生物学隐喻：免疫系统

审计机制对应免疫系统的"自我/非我识别"：
- 语法审计 = 先天免疫（快速识别明显异常）
- 语义审计 = 适应性免疫（深度分析潜在风险）
- 行为审计 = 免疫记忆（基于历史经验判断）

---

## 🏗️ 三层审计架构

```
Agent 完成 → 提交到 Staging
    ↓
Layer 1: 语法审计 (Syntax Audit)
    ↓ 通过
Layer 2: 语义审计 (Semantic Audit)
    ↓ 通过
Layer 3: 行为审计 (Behavioral Audit)
    ↓ 通过
合并到 Master
```

---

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

---

## 🔍 Layer 2: 语义审计

### 目标
深度检查代码逻辑和安全风险

### 检查项
- 静态分析（pylint, eslint）
- 安全扫描（bandit, semgrep）
- 代码规范（black, prettier）
- 依赖检查（safety, npm audit）
- LLM 审查（可选）

### 实现

```python
class SemanticAuditor(BaseMembrane):
    """语义审计器"""
    
    def audit(self, staging_id: str) -> AuditResult:
        """执行语义审计"""
        self._constraint_check(f"semantic_audit: {staging_id}")
        
        staging_dir = f"/tmp/sharedbrain/staging/{staging_id}/"
        metadata = self._load_metadata(staging_dir)
        
        issues = []
        
        # 1. 静态分析
        for file_path in metadata["modified_files"]:
            file_full_path = os.path.join(staging_dir, "changes", file_path)
            ext = os.path.splitext(file_path)[1]
            
            if ext == ".py":
                issues.extend(self._pylint_check(file_full_path))
            elif ext in [".js", ".jsx", ".ts", ".tsx"]:
                issues.extend(self._eslint_check(file_full_path))
        
        # 2. 安全扫描
        security_issues = self._security_scan(staging_dir)
        issues.extend(security_issues)
        
        # 3. 规则引擎检查
        rule_violations = self._check_rules(staging_dir, metadata)
        issues.extend(rule_violations)
        
        # 4. LLM 审查（可选，高级特性）
        if self._should_use_llm_review(issues):
            llm_issues = self._llm_review(staging_dir, metadata)
            issues.extend(llm_issues)
        
        # 分类问题严重程度
        critical = [i for i in issues if i["severity"] == "critical"]
        high = [i for i in issues if i["severity"] == "high"]
        medium = [i for i in issues if i["severity"] == "medium"]
        low = [i for i in issues if i["severity"] == "low"]
        
        if critical:
            return AuditResult(
                status="failed",
                layer="semantic",
                issues=issues,
                message=f"Critical issues detected: {len(critical)}"
            )
        elif high:
            return AuditResult(
                status="warning",
                layer="semantic",
                issues=issues,
                message=f"High severity issues detected: {len(high)}, requires approval"
            )
        
        return AuditResult(
            status="passed",
            layer="semantic",
            issues=issues,
            message="Semantic check passed"
        )
    
    def _security_scan(self, staging_dir: str) -> List[Dict]:
        """安全扫描"""
        issues = []
        
        # 使用 bandit 扫描 Python 代码
        result = subprocess.run(
            ["bandit", "-r", staging_dir, "-f", "json"],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            bandit_results = json.loads(result.stdout)
            for issue in bandit_results.get("results", []):
                issues.append({
                    "type": "security",
                    "severity": issue["issue_severity"].lower(),
                    "message": issue["issue_text"],
                    "file": issue["filename"],
                    "line": issue["line_number"]
                })
        
        return issues
    
    def _check_rules(self, staging_dir: str, metadata: Dict) -> List[Dict]:
        """检查 L2 规则"""
        violations = []
        
        # 加载 L2 规则
        rules = self._load_l2_rules()
        
        for rule in rules:
            if not self._check_rule(staging_dir, metadata, rule):
                violations.append({
                    "type": "rule_violation",
                    "severity": rule.get("severity", "medium"),
                    "message": f"Violates rule: {rule['name']}",
                    "rule_id": rule["id"]
                })
        
        return violations
    
    def _llm_review(self, staging_dir: str, metadata: Dict) -> List[Dict]:
        """LLM 审查（可选）"""
        from cognitive_bus import Bus
        
        # 读取修改的代码
        diff_path = os.path.join(staging_dir, "diff.patch")
        with open(diff_path, "r") as f:
            diff_content = f.read()
        
        # 请求 LLM 审查
        prompt = f"""
        Review the following code changes for:
        1. Logic errors
        2. Security vulnerabilities
        3. Performance issues
        4. Best practice violations
        
        Diff:
        {diff_content}
        
        Return a JSON array of issues with: type, severity, message, file, line
        """
        
        result = Bus.think(prompt, schema={"type": "json_object"})
        return result.get("issues", [])
```

---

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

---

## 🎯 AuditEngine 统一接口

```python
class AuditEngine(BaseMembrane):
    """审计引擎 - 统一的审计接口"""
    
    def __init__(self):
        super().__init__(metadata_path="D-Immunity/organs/audit_engine.py")
        self.syntax_auditor = SyntaxAuditor()
        self.semantic_auditor = SemanticAuditor()
        self.behavioral_auditor = BehavioralAuditor()
    
    def full_audit(self, staging_id: str) -> AuditReport:
        """完整的三层审计"""
        self._constraint_check(f"full_audit: {staging_id}")
        
        report = AuditReport(staging_id=staging_id)
        
        # Layer 1: 语法审计
        print(f"🔍 [Layer 1] Syntax Audit...")
        syntax_result = self.syntax_auditor.audit(staging_id)
        report.add_result("syntax", syntax_result)
        
        if syntax_result.status == "failed":
            report.final_status = "rejected"
            report.rejection_reason = "Syntax errors"
            return report
        
        # Layer 2: 语义审计
        print(f"🔍 [Layer 2] Semantic Audit...")
        semantic_result = self.semantic_auditor.audit(staging_id)
        report.add_result("semantic", semantic_result)
        
        if semantic_result.status == "failed":
            report.final_status = "rejected"
            report.rejection_reason = "Critical semantic issues"
            return report
        elif semantic_result.status == "warning":
            report.final_status = "requires_approval"
            report.approval_reason = "High severity issues detected"
            return report
        
        # Layer 3: 行为审计
        print(f"🔍 [Layer 3] Behavioral Audit...")
        behavioral_result = self.behavioral_auditor.audit(staging_id)
        report.add_result("behavioral", behavioral_result)
        
        if behavioral_result.status == "failed":
            report.final_status = "rejected"
            report.rejection_reason = "Behavioral issues"
            return report
        
        # 所有审计通过
        report.final_status = "approved"
        return report
    
    def approve_and_merge(self, staging_id: str) -> bool:
        """审批并合并到主工作空间"""
        self._constraint_check(f"approve_and_merge: {staging_id}")
        
        staging_dir = f"/tmp/sharedbrain/staging/{staging_id}/"
        metadata = self._load_metadata(staging_dir)
        
        # 原子性合并
        try:
            for file_path in metadata["modified_files"]:
                src = os.path.join(staging_dir, "changes", file_path)
                dst = os.path.join(os.getcwd(), file_path)
                
                # 创建备份
                if os.path.exists(dst):
                    backup = f"{dst}.backup_{int(time.time())}"
                    shutil.copy2(dst, backup)
                
                # 复制文件
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
            
            print(f"✅ Merged staging {staging_id} to master workspace")
            
            # 记录到 D-Memory（共识记忆）
            self._record_to_consensus_memory(staging_id, metadata)
            
            return True
        except Exception as e:
            print(f"❌ Merge failed: {e}")
            # 回滚
            self._rollback(metadata)
            return False
```

---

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
