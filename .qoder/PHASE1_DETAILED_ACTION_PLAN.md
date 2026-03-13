# Phase 1 详细行动计划 - 基础闭环建设

**周期**: Week 1-4 (2026-03-17 ~ 2026-04-13)  
**目标**: 建立自动化质量门禁和基础自愈能力  
**负责人**: @Architect  
**状态**: PENDING_APPROVAL  

---

## 📋 Week 1: Quality Gate CI/CD 集成

### 目标
在 GitHub Actions 中集成文档质量门禁，实现自动检查和 PR 评论

### 任务分解

#### Task 1.1: Quality Probe 核心实现 (2 天)

**交付物**: `organs/D-Logos/organs/quality_probe.py`

```python
"""
Quality Probe - 文档质量探针

功能:
- Frontmatter 完整性检查
- 命名规范检查
- 形式化摘要检查
- AI Context 检查
- 综合评分计算
"""

from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import Enum

class Severity(Enum):
    CRITICAL = "critical"  # 阻断级
    MAJOR = "major"       # 严重级
    MINOR = "minor"       # 轻微级
    INFO = "info"         # 提示级

@dataclass
class QualityIssue:
    """质量问题"""
    file_path: Path
    check_type: str
    severity: Severity
    message: str
    suggestion: str
    line_number: Optional[int] = None
    auto_fixable: bool = False

class QualityProbe:
    """质量探针"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config = self._load_config(config_path)
        self.checks = {
            'frontmatter': self._check_frontmatter,
            'naming': self._check_naming,
            'formal_summary': self._check_formal_summary,
            'ai_context': self._check_ai_context,
        }
    
    def scan(self, path: Path, 
             check_types: Optional[List[str]] = None) -> List[QualityIssue]:
        """扫描文档质量问题"""
        issues = []
        
        if check_types is None:
            check_types = list(self.checks.keys())
        
        for check_type in check_types:
            check_func = self.checks.get(check_type)
            if not check_func:
                continue
            
            found_issues = check_func(path)
            issues.extend(found_issues)
        
        return issues
    
    def _check_frontmatter(self, path: Path) -> List[QualityIssue]:
        """检查 YAML Frontmatter"""
        issues = []
        content = path.read_text()
        
        # 解析 frontmatter
        import yaml
        match = re.search(r'^---\s*\n(.*?)\n---\s*$', content, re.DOTALL)
        
        if not match:
            issues.append(QualityIssue(
                file_path=path,
                check_type='frontmatter',
                severity=Severity.CRITICAL,
                message='Missing YAML frontmatter',
                suggestion='Add YAML frontmatter with required fields',
                auto_fixable=True
            ))
            return issues
        
        fm = yaml.safe_load(match.group(1))
        
        # 检查必需字段
        required_fields = ['Type', 'Status', 'Version', 'Owner', 'Authority']
        for field in required_fields:
            if field not in fm:
                issues.append(QualityIssue(
                    file_path=path,
                    check_type='frontmatter',
                    severity=Severity.MAJOR,
                    message=f'Missing required field: {field}',
                    suggestion=f'Add "{field}" to frontmatter',
                    auto_fixable=True
                ))
        
        # 检查自动生成元数据
        if fm.get('Owner') == '@Sisyphus' or 'AUTO_ADDED_METADATA' in str(fm.get('Constraint', '')):
            issues.append(QualityIssue(
                file_path=path,
                check_type='frontmatter',
                severity=Severity.MAJOR,
                message='Auto-generated metadata detected',
                suggestion='Replace with real owner and remove AUTO_ADDED_METADATA',
                auto_fixable=False
            ))
        
        return issues
    
    def _check_naming(self, path: Path) -> List[QualityIssue]:
        """检查命名规范"""
        issues = []
        filename = path.name
        
        # 检查大写字母（除了特定情况）
        if re.search(r'[A-Z]', filename):
            if not any(allowed in filename for allowed in ['README', 'ADR-', 'RFC-', 'API', 'EU', 'BOS']):
                issues.append(QualityIssue(
                    file_path=path,
                    check_type='naming',
                    severity=Severity.MINOR,
                    message=f'Uppercase letters in filename: {filename}',
                    suggestion='Use kebab-case (lowercase with hyphens)',
                    auto_fixable=True
                ))
        
        # 检查下划线
        if '_' in filename and not filename.startswith('__'):
            issues.append(QualityIssue(
                file_path=path,
                check_type='naming',
                severity=Severity.MINOR,
                message=f'Underscores in filename: {filename}',
                suggestion='Use hyphens instead of underscores',
                auto_fixable=True
            ))
        
        # 检查 Process 文档日期前缀
        if '25-implementation' in str(path):
            if not re.match(r'^\d{8}-', filename):
                issues.append(QualityIssue(
                    file_path=path,
                    check_type='naming',
                    severity=Severity.MINOR,
                    message='Process document missing date prefix',
                    suggestion='Add YYYYMMDD- prefix (e.g., 20260317-feature.md)',
                    auto_fixable=True
                ))
        
        return issues
    
    def _check_formal_summary(self, path: Path) -> List[QualityIssue]:
        """检查形式化摘要"""
        issues = []
        content = path.read_text()
        
        if '## 0. 形式化摘要 ≝' not in content:
            issues.append(QualityIssue(
                file_path=path,
                check_type='formal_summary',
                severity=Severity.MAJOR,
                message='Missing formal summary section',
                suggestion='Add "## 0. 形式化摘要 ≝" section with logic block',
                auto_fixable=True
            ))
        
        return issues
    
    def _check_ai_context(self, path: Path) -> List[QualityIssue]:
        """检查 AI Semantic Context"""
        issues = []
        content = path.read_text()
        
        if '## 🤖 AI Semantic Context' not in content:
            issues.append(QualityIssue(
                file_path=path,
                check_type='ai_context',
                severity=Severity.MINOR,
                message='Missing AI Semantic Context section',
                suggestion='Add "## 🤖 AI Semantic Context" section',
                auto_fixable=True
            ))
        
        return issues
    
    def calculate_score(self, issues: List[QualityIssue]) -> float:
        """计算质量评分 (0-100)"""
        if not issues:
            return 100.0
        
        severity_weights = {
            Severity.CRITICAL: 30,
            Severity.MAJOR: 15,
            Severity.MINOR: 5,
            Severity.INFO: 1
        }
        
        total_penalty = sum(severity_weights[i.severity] for i in issues)
        score = max(0, 100 - total_penalty)
        
        return round(score, 2)
    
    def _load_config(self, config_path: Optional[str]) -> dict:
        """加载配置文件"""
        default_config = {
            'threshold': 0.85,
            'auto_fix_enabled': True,
            'checks': ['frontmatter', 'naming', 'formal_summary', 'ai_context']
        }
        
        if config_path and Path(config_path).exists():
            import json
            with open(config_path) as f:
                default_config.update(json.load(f))
        
        return default_config
```

**测试文件**: `tests/unit/organs/D-Logos/test_quality_probe.py`

---

#### Task 1.2: GitHub Action 工作流 (1 天)

**交付物**: `.github/workflows/docs-quality-gate.yml`

```yaml
name: Documentation Quality Gate

on:
  pull_request:
    paths:
      - 'docs/**/*.md'
      - 'nucleus/**/*.md'
      - 'organs/**/*.md'

jobs:
  quality-check:
    runs-on: ubuntu-latest
    name: Check documentation quality
    
    steps:
      - uses: actions/checkout@v3
        with:
          fetch-depth: 0
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.13'
      
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install pyyaml networkx
          pip install -e organs/D-Logos
      
      - name: Get changed files
        id: changed-files
        uses: tj-actions/changed-files@v35
        with:
          files: |
            **/*.md
      
      - name: Run Quality Probe
        id: quality-probe
        run: |
          python3 -m organs.D_Logos.quality_probe \
            --files "${{ steps.changed-files.outputs.all_changed_files }}" \
            --config .github/config/docs-quality-config.json \
            --output /tmp/quality-issues.json \
            --threshold 0.85
      
      - name: Generate Quality Report
        if: always()
        run: |
          python3 -m organs.D_Logos.report_generator \
            --input /tmp/quality-issues.json \
            --format markdown \
            --output /tmp/quality-report.md
      
      - name: Upload Quality Report
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: quality-report
          path: /tmp/quality-report.md
      
      - name: Post PR Comment
        if: always()
        uses: marocchino/sticky-pull-request-comment@v2
        with:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          path: /tmp/quality-report.md
          header: docs-quality-report
          delete_on_success: false
      
      - name: Fail if below threshold
        if: steps.quality-probe.outputs.passed == 'false'
        run: |
          echo "❌ Documentation quality check failed!"
          exit 1
```

**配置文件**: `.github/config/docs-quality-config.json`

```json
{
  "threshold": 0.85,
  "auto_fix_enabled": true,
  "auto_fix_types": ["naming", "frontmatter_stub"],
  "require_review_for": ["authority_change", "owner_change", "auto_metadata"],
  "exclude_patterns": [
    "**/archive/**",
    "**/90-internal/**",
    "**/CHANGELOG.md"
  ],
  "severity_weights": {
    "critical": 30,
    "major": 15,
    "minor": 5,
    "info": 1
  }
}
```

---

#### Task 1.3: Auto-Fix 基础功能 (2 天)

**交付物**: `organs/D-Logos/organs/auto_fix_engine.py`

参考主方案中的实现，重点实现以下修复器：

1. **Frontmatter 修复器**: 补充缺失的必需字段
2. **命名修复器**: 自动重命名违规文件
3. **Formal Summary 模板添加器**: 插入标准模板
4. **AI Context 模板添加器**: 插入标准模板

**关键代码片段**:

```python
def fix_all(self, issues: List[QualityIssue], 
            dry_run: bool = True) -> List[AutoFixResult]:
    """批量自动修复"""
    results = []
    
    # 按文件分组问题
    issues_by_file: Dict[Path, List[QualityIssue]] = {}
    for issue in issues:
        if issue.auto_fixable:
            if issue.file_path not in issues_by_file:
                issues_by_file[issue.file_path] = []
            issues_by_file[issue.file_path].append(issue)
    
    # 逐个文件修复
    for file_path, file_issues in issues_by_file.items():
        original_content = file_path.read_text()
        new_content = original_content
        
        for issue in file_issues:
            fix_func = self.fix_strategies.get(issue.check_type)
            if fix_func:
                new_content = fix_func(file_path, issue, new_content)
        
        if new_content != original_content:
            result = AutoFixResult(
                file_path=file_path,
                success=True,
                before=original_content,
                after=new_content,
                requires_review=self._needs_review(file_issues)
            )
            
            if not dry_run:
                file_path.write_text(new_content)
            
            results.append(result)
    
    return results
```

---

#### Task 1.4: 测试和文档 (1 天)

**测试覆盖率目标**: >85%

**测试文件**:
- `tests/unit/organs/D-Logos/test_quality_probe.py`
- `tests/unit/organs/D-Logos/test_auto_fix_engine.py`
- `tests/integration/test_docs_quality_gate.py`

**文档**:
- `docs/30-user-guides/docs-quality-gate-guide.md`
- `organs/D-Logos/QUALITY_PROBE_README.md`

---

### Week 1 验收标准

- ✅ Quality Probe 能检测所有 P0/P1 问题
- ✅ GitHub Action 在 PR 中自动运行并评论
- ✅ 能自动修复简单问题（命名、frontmatter stub）
- ✅ 质量评分准确反映文档健康度
- ✅ 测试覆盖率>85%

---

## 📋 Week 2: Meta-Validate 验证闭环

### 目标
实现元验证引擎，验证"验证工具"的正确性

### 任务分解

#### Task 2.1: Meta-Validate 核心实现 (2 天)

**交付物**: `organs/D-Logos/organs/meta_validate_closed_loop.py`

基于现有 `meta_validate.py` 增强：

```python
class MetaValidateClosedLoop:
    """元验证闭环引擎"""
    
    def __init__(self):
        self.false_positive_tracker = FalsePositiveTracker()
        self.benchmark_suite = BenchmarkSuite()
    
    def validate_quality_check(self, issues: List[QualityIssue],
                                human_feedback: Optional[Dict] = None) -> MetaValidationResult:
        """验证质量检查的结果"""
        
        # 1. 重新扫描验证
        recheck_result = self._recheck_documents(issues)
        
        # 2. 检测误报
        false_positives = self._detect_false_positives(issues, recheck_result)
        
        # 3. 检测漏报
        false_negatives = self._detect_false_negatives(issues, recheck_result)
        
        # 4. 计算置信度
        confidence = self._calculate_confidence(
            issues=issues,
            fps=false_positives,
            fns=false_negatives,
            benchmark_pass_rate=self.benchmark_suite.get_latest_pass_rate()
        )
        
        # 5. 生成建议
        recommendations = self._generate_recommendations(
            confidence=confidence,
            fps=false_positives,
            fns=false_negatives
        )
        
        # 6. 记录到追踪器
        if human_feedback:
            self.false_positive_tracker.record_feedback(false_positives, human_feedback)
        
        return MetaValidationResult(
            confidence_score=confidence,
            false_positive_count=len(false_positives),
            false_negative_count=len(false_negatives),
            recommendations=recommendations
        )
    
    def _detect_false_positives(self, issues: List[QualityIssue],
                                 recheck: dict) -> List[FalsePositive]:
        """检测误报"""
        false_positives = []
        
        for issue in issues:
            # 规则 1: 如果重新扫描没有问题，可能是误报
            if issue.file_path not in recheck['problematic_files']:
                fp = FalsePositive(
                    id=f"fp-{int(time.time())}",
                    declaration_name=str(issue.file_path),
                    issue_type=FalsePositiveType.OVER_STRICT,
                    description=f"Rule flagged {issue.file_path} but recheck passed",
                    original_alignment_issue_id="",
                    root_cause="Rule may be too strict",
                    suggestion="Review rule threshold"
                )
                false_positives.append(fp)
            
            # 规则 2: 检查是否有例外情况
            elif self._has_valid_exception(issue):
                fp = FalsePositive(
                    id=f"fp-{int(time.time())}",
                    declaration_name=str(issue.file_path),
                    issue_type=FalsePositiveType.CONTEXT_MISSING,
                    description=f"File has valid exception context",
                    original_alignment_issue_id="",
                    root_cause="Exception not in allowlist",
                    suggestion="Add to exception allowlist"
                )
                false_positives.append(fp)
        
        return false_positives
```

**配套组件**:
- `FalsePositiveTracker`: 误报追踪器
- `BenchmarkSuite`: 基准测试套件

---

#### Task 2.2: Benchmark Suite (1 天)

**交付物**: `organs/D-Logos/organs/benchmark_suite.py`

```python
class BenchmarkSuite:
    """基准测试套件"""
    
    def __init__(self, ground_truth_path: str = "organs/D-Logos/data/ground_truth"):
        self.ground_truth_path = Path(ground_truth_path)
        self.test_cases = self._load_test_cases()
    
    def run_benchmark(self, probe: QualityProbe) -> BenchmarkResult:
        """运行基准测试"""
        results = []
        
        for test_case in self.test_cases:
            # 扫描测试文档
            issues = probe.scan(test_case.doc_path)
            
            # 对比标准答案
            expected_issues = test_case.expected_issues
            
            # 计算精确率和召回率
            tp = len([i for i in issues if i.message in expected_issues])
            fp = len([i for i in issues if i.message not in expected_issues])
            fn = len([i for i in expected_issues if i not in [issue.message for issue in issues]])
            
            precision = tp / (tp + fp) if (tp + fp) > 0 else 0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0
            f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
            
            results.append(TestCaseResult(
                test_case_id=test_case.id,
                precision=precision,
                recall=recall,
                f1_score=f1
            ))
        
        # 计算平均分
        avg_precision = sum(r.precision for r in results) / len(results)
        avg_recall = sum(r.recall for r in results) / len(results)
        avg_f1 = sum(r.f1_score for r in results) / len(results)
        
        return BenchmarkResult(
            test_cases_run=len(results),
            avg_precision=avg_precision,
            avg_recall=avg_recall,
            avg_f1_score=avg_f1,
            pass_rate=avg_f1  # 使用 F1 作为通过率
        )
```

**地面真实数据集**: `organs/D-Logos/data/ground_truth/quality_check_ground_truth.json`

---

#### Task 2.3: 置信度计算和动态阈值调整 (1 天)

**交付物**: `organs/D-Logos/organs/confidence_calculator.py`

```python
class ConfidenceCalculator:
    """置信度计算器"""
    
    def calculate(self, base_metrics: Dict, 
                  historical_data: Dict,
                  benchmark_results: BenchmarkResult) -> float:
        """计算综合置信度"""
        
        # 基础置信度 = 修复成功率
        base_confidence = base_metrics.get('fix_success_rate', 0.8)
        
        # 历史置信度 = 过去的准确率
        historical_confidence = historical_data.get('accuracy', 0.85)
        
        # 基准测试调整因子
        benchmark_factor = benchmark_results.avg_f1_score
        
        # 误报惩罚
        fp_penalty = min(0.3, historical_data.get('false_positive_rate', 0.1) * 3)
        
        # 综合计算
        final_confidence = (
            0.4 * base_confidence +
            0.3 * historical_confidence +
            0.3 * benchmark_factor
        ) * (1 - fp_penalty)
        
        return max(0.0, min(1.0, final_confidence))
    
    def adjust_threshold(self, current_confidence: float,
                         target_fp_rate: float = 0.05) -> float:
        """动态调整阈值"""
        
        # 如果置信度高，可以降低阈值（更宽松）
        # 如果置信度低，需要提高阈值（更严格）
        
        if current_confidence > 0.9:
            return 0.80  # 宽松
        elif current_confidence > 0.7:
            return 0.85  # 标准
        else:
            return 0.90  # 严格
```

---

### Week 2 验收标准

- ✅ Meta-Validate 能检测误报和漏报
- ✅ Benchmark Suite 包含>20 个测试用例
- ✅ 置信度计算准确反映系统可靠性
- ✅ 动态阈值调整有效降低误报率
- ✅ 测试覆盖率>85%

---

## 📋 Week 3: Authority Graph 构建

### 目标
实现权威引用图谱，可视化文档关系

### 任务分解

#### Task 3.1: Authority Graph 核心实现 (2 天)

**交付物**: `organs/D-Logos/organs/authority_graph.py`

参考主方案中的完整实现

---

#### Task 3.2: 可视化工具 (1 天)

**交付物**: `bin/devtools/visualize_authority_graph.py`

```python
#!/usr/bin/env python3
"""Authority Graph Visualizer"""

import argparse
from pathlib import Path
from organs.D_Logos.organs.authority_graph import AuthorityGraph

def main():
    parser = argparse.ArgumentParser(description='Visualize documentation authority graph')
    parser.add_argument('--docs-dir', type=str, default='docs/',
                        help='Documentation directory')
    parser.add_argument('--output', type=str, default='/tmp/authority-graph.md',
                        help='Output file (Mermaid format)')
    parser.add_argument('--format', type=str, choices=['mermaid', 'dot', 'json'],
                        default='mermaid', help='Output format')
    
    args = parser.parse_args()
    
    # Build graph
    graph = AuthorityGraph(Path(args.docs_dir))
    graph.build_graph()
    
    # Analyze
    orphans = graph.find_orphans()
    broken_links = graph.find_broken_links()
    cycles = graph.find_cycles()
    hubs = graph.get_central_hubs(top_k=10)
    
    # Export
    if args.format == 'mermaid':
        mermaid = graph.export_mermaid()
        Path(args.output).write_text(mermaid)
        print(f"✅ Graph exported to {args.output}")
        
        # Print summary
        print(f"\n📊 Graph Summary:")
        print(f"  Total nodes: {len(graph.nodes)}")
        print(f"  Total edges: {len(graph.edges)}")
        print(f"  Orphan docs: {len(orphans)}")
        print(f"  Broken links: {len(broken_links)}")
        print(f"  Cycles: {len(cycles)}")
        print(f"\n🔝 Top Hubs:")
        for hub in hubs[:5]:
            print(f"  {hub.in_degree + hub.out_degree}: {hub.doc_path}")

if __name__ == '__main__':
    main()
```

---

#### Task 3.3: 孤立文档解决建议 (1 天)

**交付物**: `organs/D-Logos/organs/orphan_resolver.py`

```python
class OrphanResolver:
    """孤立文档解决器"""
    
    def suggest_parents(self, orphan: GraphNode, 
                        graph: AuthorityGraph) -> List[Suggestion]:
        """为孤立文档建议父级引用"""
        suggestions = []
        
        # 策略 1: 同类型文档的父级
        same_type_nodes = [
            n for n in graph.nodes.values()
            if n.doc_type == orphan.doc_type and not n.is_orphan
        ]
        
        for node in same_type_nodes[:5]:
            parents = self._get_parents(node, graph)
            for parent in parents:
                suggestions.append(Suggestion(
                    orphan=orphan.doc_path,
                    suggested_parent=parent.doc_path,
                    reason=f"Same type ({orphan.doc_type}) documents often reference this",
                    confidence=0.7
                ))
        
        # 策略 2: 同目录文档
        same_dir_nodes = [
            n for n in graph.nodes.values()
            if str(n.doc_path).startswith(str(orphan.doc_path).rsplit('/', 1)[0])
            and not n.is_orphan
        ]
        
        # 策略 3: 内容相似度
        # TODO: 使用 TF-IDF 或 Embedding
        
        return suggestions
```

---

### Week 3 验收标准

- ✅ Authority Graph 能正确构建引用关系
- ✅ 能检测孤立文档、断裂链接、循环依赖
- ✅ Mermaid 可视化正常显示
- ✅ 能为孤立文档提供合理的父级建议
- ✅ 测试覆盖率>85%

---

## 📋 Week 4: Dashboard v1.0 和集成测试

### 目标
完成指标仪表盘，进行系统集成测试

### 任务分解

#### Task 4.1: Metrics Dashboard (2 天)

**交付物**: `organs/D-Logos/organs/metrics_dashboard.py`

参考主方案中的完整实现

**额外功能**:
- Prometheus 格式导出
- Markdown 报告生成
- 趋势分析图表

---

#### Task 4.2: 端到端集成测试 (1 天)

**交付物**: `tests/integration/test_closed_loop_system.py`

```python
class TestClosedLoopSystem:
    """闭环系统端到端测试"""
    
    def test_full_workflow(self):
        """测试完整工作流"""
        # 1. 创建有质量问题的测试文档
        test_doc = self._create_test_doc_with_issues()
        
        # 2. Quality Probe 扫描
        probe = QualityProbe()
        issues = probe.scan(test_doc)
        assert len(issues) > 0
        
        # 3. Auto-Fix 修复
        fixer = AutoFixEngine()
        results = fixer.fix_all(issues, dry_run=False)
        assert any(r.success for r in results)
        
        # 4. Meta-Validate 验证
        validator = MetaValidateClosedLoop()
        validation_result = validator.validate_quality_check(issues)
        assert validation_result.confidence_score > 0.7
        
        # 5. 重新扫描验证修复效果
        recheck_issues = probe.scan(test_doc)
        assert len(recheck_issues) < len(issues)
        
        # 6. 更新指标
        dashboard = MetricsDashboard()
        metrics = dashboard.collect_metrics()
        assert metrics.naming_compliance > 0.9
```

---

#### Task 4.3: 性能优化和文档 (1 天)

**性能目标**:
- 单文档扫描 <100ms
- 百文档扫描 <5s
- 千文档扫描 <30s

**文档**:
- `docs/30-user-guides/closed-loop-system-guide.md`
- `organs/D-Logos/ARCHITECTURE_PHASE1.md`
- `docs/90-internal/reports/phase1-retrospective.md`

---

### Week 4 验收标准

- ✅ Dashboard 能实时显示质量指标
- ✅ 端到端测试通过
- ✅ 性能达到目标
- ✅ 用户文档完整
- ✅ Phase 1 回顾报告完成

---

## 📊 Phase 1 总体成功指标

| 指标 | 基线 | 目标 | 测量方法 |
|------|------|------|----------|
| **CI 拦截率** | 0% | >90% | PR 中被标记的质量问题比例 |
| **自动修复率** | 0% | >60% | 简单问题的自动修复比例 |
| **质量评分提升** | 88 | >92 | 综合健康评分 |
| **自动生成元数据减少** | 45% | <30% | 占比下降 |
| **形式化摘要覆盖提升** | 35% | >50% | 覆盖率提升 |
| **团队满意度** | N/A | >4.0/5.0 | 调研问卷 |

---

## 🎯 每日站会模板

```markdown
## Date: YYYY-MM-DD

### Yesterday
- [Completed tasks]

### Today
- [Planned tasks]

### Blockers
- [Any blockers]

### Metrics
- Quality issues detected: X
- Auto-fixes applied: Y
- False positives detected: Z
- Current health score: XX.XX
```

---

## 📞 关键联系人

| 角色 | 人员 | 职责 |
|------|------|------|
| **Product Owner** | @Prime | 需求优先级决策 |
| **Tech Lead** | @Architect | 技术方案审查 |
| **Dev Lead** | TBD | 开发进度追踪 |
| **QA Lead** | TBD | 测试质量把关 |

---

**编制日期**: 2026-03-13  
**下次审查**: 2026-03-17 (Phase 1 Kickoff)  
**版本**: 1.0.0  

*"千里之行，始于足下。Phase 1 是闭环系统的基石，必须夯实。"*
