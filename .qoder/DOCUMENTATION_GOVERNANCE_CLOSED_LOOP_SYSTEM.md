# 基于 Z-Logos 的文档治理闭环系统设计

**版本**: 1.0.0  
**日期**: 2026-03-13  
**设计者**: AI Architect (P8 Level)  
**状态**: DESIGN_REVIEW  

---

## 📊 执行摘要

本方案基于现有 **Z-Logos 文档引擎**，设计一套**自愈合、自演化、自优化**的文档治理闭环系统，系统性解决前期分析发现的五大核心问题：

| 问题 | 当前状态 | 目标状态 | 解决机制 |
|------|----------|----------|----------|
| **自动生成元数据泛滥 (45%)** | P0 危机 | <5% | Meta-Validate + Quality Gate |
| **AI 上下文缺失 (75%)** | P0 危机 | >90% 覆盖 | Context Compiler + Auto-Enrichment |
| **占位符文档 (3 篇)** | P1 问题 | 100% 充实 | Meta-Evolve + Content Generator |
| **命名违规** | P1 问题 | 100% 合规 | Automated Linting + CI Gate |
| **孤立文档 (12 篇)** | P2 问题 | 0 孤立 | Authority Graph + Auto-Linking |

### 核心价值主张

1. **从"人治"到"自治"**: 将文档质量检查从人工审查转为自动化闭环
2. **从"被动"到"主动"**: 文档自动感知代码变更并主动请求更新
3. **从"静态"到"动态"**: 建立持续演化的文档生态系统
4. **从"成本"到"资产"**: 文档成为可度量、可增值的系统资产

---

## 🏛️ 系统架构设计

### 整体架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                    Documentation Genome (文档基因组)             │
│                     SSOT: Single Source of Truth                │
└─────────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐
│   Perception     │ │    Cognition     │ │    Execution     │
│   Layer (感知层)  │ │   Layer (认知层)  │ │   Layer (执行层)  │
├──────────────────┤ ├──────────────────┤ ├──────────────────┤
│ • Doc Scanner    │ │ • Alignment      │ │ • Auto-Fix       │
│ • Change Detector│ │   Engine         │ │ • Enrichment     │
│ • Quality Probe  │ │ • Meta-Validate  │ │ • Evolution      │
│ • Authority Graph│ │ • Meta-Evolve    │ │ • Link Builder   │
└──────────────────┘ └──────────────────┘ └──────────────────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              ▼
                    ┌──────────────────┐
                    │   Feedback &     │
                    │   Learning Loop  │
                    │   (反馈学习环)    │
                    └──────────────────┘
```

### 核心组件映射（基于现有 Z-Logos）

| 新组件 | 基于现有模块 | 增强功能 |
|--------|-------------|----------|
| **DocScanner** | `doc_extractor.py`, `impl_scanner.py` | 实时扫描 + 变更检测 |
| **QualityProbe** | `meta_validate.py`, `context_compiler.py` | 质量探针 + 自动评分 |
| **AuthorityGraph** | `version_control.py` | 引用图谱 + 孤立检测 |
| **AlignmentEngine++** | `alignment_engine.py`, `diff_analyzer.py` | 智能对齐 + 语义理解 |
| **MetaEvolve++** | `meta_evolve.py` | 内容生成 + 自动充实 |
| **AutoFixEngine** | `doc_generator.py`, `pipeline.py` | 自动修复 + 批量处理 |
| **FeedbackLoop** | `plugin_system.py` | 学习优化 + 规则进化 |

---

## 🔄 闭环机制设计

### 机制一：文档质量自愈闭环

#### 工作流

```
┌─────────────┐
│  Code Commit│
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────┐
│  1. Quality Gate (CI/CD)        │
│     - Frontmatter Check         │
│     - Naming Convention Check   │
│     - Formal Summary Check      │
│     - AI Context Check          │
└──────┬──────────────────────────┘
       │
       ├─────❌ Fail ─────►┌─────────────────┐
       │                   │ 2. Auto-Fix     │
       │                   │    - Fix naming │
       │                   │    - Add stub   │
       │                   │    - Flag review│
       │                   └───────┬─────────┘
       │                           │
       │                           ▼
       │                   ┌─────────────────┐
       │                   │ 3. Human Review │
       │                   │    - PR Comment │
       │                   │    - Task Assign│
       │                   └───────┬─────────┘
       │                           │
       ▼                           ▼
┌──────────────────────────────────────────┐
│  4. Meta-Validate (Verify the Fix)       │
│     - Confidence Score Calculation       │
│     - False Positive Detection           │
│     - Benchmark Validation               │
└──────┬───────────────────────────────────┘
       │
       ├─────❌ Low Confidence ────┐
       │                           │
       ▼                           │
┌──────────────┐                  │
│ 5. Merge OK  │◄─────────────────┘
│ 6. Update DB │  (Retry with human)
└──────────────┘
```

#### 实现细节

**Step 1: Quality Gate (CI/CD)**

```yaml
# .github/workflows/docs-closed-loop.yml
name: Documentation Closed-Loop Quality Gate

on:
  pull_request:
    paths: ['docs/**/*.md']

jobs:
  quality-gate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Install Z-Logos
        run: pip install -e organs/D-Logos
      
      - name: Run Quality Probe
        run: python3 -m organs.D_Logos.quality_probe \
          --check frontmatter,naming,formal_summary,ai_context \
          --threshold 0.85 \
          --auto-fix true
      
      - name: Generate Quality Report
        if: always()
        run: python3 -m organs.D_Logos.report_generator \
          --format markdown \
          --output /tmp/quality-report.md
      
      - name: Upload Report
        uses: actions/upload-artifact@v3
        with:
          name: quality-report
          path: /tmp/quality-report.md
      
      - name: Post PR Comment
        if: always()
        uses: marocchino/sticky-pull-request-comment@v2
        with:
          path: /tmp/quality-report.md
```

**Step 2: Auto-Fix Engine**

```python
# organs/D-Logos/organs/auto_fix_engine.py
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Callable, Dict, List

class FixType(Enum):
    NAMING = "naming"
    FRONTMATTER = "frontmatter"
    FORMAL_SUMMARY = "formal_summary"
    AI_CONTEXT = "ai_context"
    AUTHORITY = "authority"
    BROKEN_LINK = "broken_link"

@dataclass
class AutoFixResult:
    file_path: Path
    fix_type: FixType
    success: bool
    before: str
    after: str
    confidence: float
    requires_review: bool

class AutoFixEngine:
    """自动修复引擎"""
    
    def __init__(self):
        self.fix_strategies: Dict[FixType, Callable] = {
            FixType.NAMING: self._fix_naming,
            FixType.FRONTMATTER: self._fix_frontmatter,
            FixType.FORMAL_SUMMARY: self._add_formal_summary_stub,
            FixType.AI_CONTEXT: self._add_ai_context_stub,
            FixType.AUTHORITY: self._fix_authority,
            FixType.BROKEN_LINK: self._fix_broken_link,
        }
    
    def auto_fix(self, file_path: Path, issues: List[dict]) -> List[AutoFixResult]:
        """自动修复文档问题"""
        results = []
        
        for issue in issues:
            fix_type = FixType(issue['type'])
            strategy = self.fix_strategies.get(fix_type)
            
            if not strategy:
                continue
            
            try:
                before = file_path.read_text()
                after = strategy(file_path, issue)
                
                result = AutoFixResult(
                    file_path=file_path,
                    fix_type=fix_type,
                    success=(before != after),
                    before=before,
                    after=after,
                    confidence=self._calculate_confidence(fix_type, before, after),
                    requires_review=self._requires_human_review(fix_type, before, after)
                )
                
                if result.success:
                    file_path.write_text(after)
                
                results.append(result)
                
            except Exception as e:
                _log.error(f"Auto-fix failed for {file_path}: {e}")
        
        return results
    
    def _fix_naming(self, path: Path, issue: dict) -> str:
        """修复命名违规"""
        content = path.read_text()
        # TODO: 实现命名修复逻辑
        return content
    
    def _fix_frontmatter(self, path: Path, issue: dict) -> str:
        """修复 Frontmatter 缺失"""
        import yaml
        from datetime import datetime
        
        content = path.read_text()
        
        # 解析现有 frontmatter
        match = re.search(r'^---\s*\n(.*?)\n---\s*$', content, re.DOTALL)
        if match:
            fm = yaml.safe_load(match.group(1))
        else:
            fm = {}
        
        # 补充缺失字段
        required_fields = {
            'Type': 'Unknown',
            'Status': 'ACTIVE',
            'Version': '1.0.0',
            'Owner': '@Unassigned',  # 需要人工确认
            'Authority': 'docs/AGENTS.md',
            'Updated': datetime.now().strftime('%Y-%m-%d')
        }
        
        for key, value in required_fields.items():
            if key not in fm:
                fm[key] = value
        
        # 重建 frontmatter
        fm_yaml = yaml.dump(fm, default_flow_style=False, allow_unicode=True)
        
        if match:
            content = content.replace(match.group(0), f'---\n{fm_yaml}---')
        else:
            content = f'---\n{fm_yaml}---\n\n{content}'
        
        return content
    
    def _add_formal_summary_stub(self, path: Path, issue: dict) -> str:
        """添加形式化摘要模板"""
        content = path.read_text()
        
        stub = """
## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

"""
        # 插入到第一个一级标题之前
        match = re.search(r'\n# ', content)
        if match:
            content = content[:match.start()] + stub + content[match.start():]
        else:
            content = stub + content
        
        return content
    
    def _add_ai_context_stub(self, path: Path, issue: dict) -> str:
        """添加 AI Semantic Context 模板"""
        content = path.read_text()
        
        stub = """
## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]

"""
        # 插入到形式化摘要之后
        match = re.search(r'## 0\. 形式化摘要.*?\n```', content, re.DOTALL)
        if match:
            end_pos = match.end()
            # 找到代码块结束位置
            code_block_end = content.find('```\n', end_pos) + 4
            content = content[:code_block_end] + stub + content[code_block_end:]
        
        return content
    
    def _calculate_confidence(self, fix_type: FixType, before: str, after: str) -> float:
        """计算修复置信度"""
        # TODO: 实现基于规则的置信度计算
        return 0.85
    
    def _requires_human_review(self, fix_type: FixType, before: str, after: str) -> bool:
        """判断是否需要人工审查"""
        # Owner 修改、Authority 修改等需要人工确认
        if fix_type in [FixType.FRONTMATTER, FixType.AUTHORITY]:
            return True
        return False
```

**Step 3: Meta-Validate (验证修复)**

```python
# organs/D-Logos/organs/meta_validate_closed_loop.py
from dataclasses import dataclass
from enum import Enum
from typing import List, Dict
import time

class ValidationConfidence(Enum):
    HIGH = "high"      # > 0.9
    MEDIUM = "medium"  # 0.7-0.9
    LOW = "low"        # < 0.7

@dataclass
class MetaValidationResult:
    original_issues: int
    fixed_issues: int
    remaining_issues: int
    false_positives: int
    confidence_score: float
    confidence_level: ValidationConfidence
    recommendations: List[str]

class MetaValidateClosedLoop:
    """元验证闭环"""
    
    def __init__(self, benchmark_suite: 'BenchmarkSuite'):
        self.benchmark_suite = benchmark_suite
        self.false_positive_tracker: Dict[str, int] = {}
    
    def validate_fixes(self, auto_fix_results: List[AutoFixResult]) -> MetaValidationResult:
        """验证自动修复的结果"""
        
        # 1. 重新运行质量检查
        recheck_results = self._recheck_quality(auto_fix_results)
        
        # 2. 检测误报
        false_positives = self._detect_false_positives(auto_fix_results, recheck_results)
        
        # 3. 计算置信度
        confidence = self._calculate_overall_confidence(
            auto_fix_results,
            recheck_results,
            false_positives
        )
        
        # 4. 生成建议
        recommendations = self._generate_recommendations(confidence, false_positives)
        
        return MetaValidationResult(
            original_issues=len(auto_fix_results),
            fixed_issues=sum(1 for r in auto_fix_results if r.success),
            remaining_issues=recheck_results.remaining_issues,
            false_positives=len(false_positives),
            confidence_score=confidence,
            confidence_level=self._to_confidence_level(confidence),
            recommendations=recommendations
        )
    
    def _detect_false_positives(self, fixes: List[AutoFixResult], 
                                 recheck: dict) -> List[FalsePositive]:
        """检测误报"""
        false_positives = []
        
        for fix in fixes:
            # 使用 meta_validate.py 的 FalsePositive 检测逻辑
            if self._is_false_positive(fix):
                fp = FalsePositive(
                    id=f"fp-{int(time.time())}",
                    declaration_name=str(fix.file_path),
                    issue_type=self._classify_fp_type(fix),
                    description=f"Auto-fix applied but may be unnecessary",
                    original_alignment_issue_id="",
                    root_cause="Rule too strict or context missing",
                    suggestion="Review rule threshold or add context exception"
                )
                false_positives.append(fp)
                
                # 追踪重复出现的误报
                key = f"{fix.fix_type.value}:{fix.file_path.name}"
                self.false_positive_tracker[key] = \
                    self.false_positive_tracker.get(key, 0) + 1
        
        return false_positives
    
    def _calculate_overall_confidence(self, fixes: List[AutoFixResult],
                                       recheck: dict,
                                       fps: List[FalsePositive]) -> float:
        """计算整体置信度"""
        
        # 基础置信度 = 修复成功率
        base_confidence = sum(1 for f in fixes if f.success) / len(fixes) if fixes else 1.0
        
        # 惩罚因子 = 误报率
        penalty = len(fps) / len(fixes) if fixes else 0
        
        # 基准测试调整
        benchmark_factor = self.benchmark_suite.get_latest_pass_rate()
        
        final_confidence = (base_confidence * (1 - penalty)) * benchmark_factor
        
        return max(0.0, min(1.0, final_confidence))
```

---

### 机制二：文档内容自演化闭环

#### 工作流

```
┌──────────────────┐
│  Code Change     │
│  (Git Diff)      │
└───────┬──────────┘
        │
        ▼
┌─────────────────────────────────┐
│  1. Change Semantics Analyzer   │
│     (Meta-Evolve Engine)        │
│                                 │
│     Input: Git Diff             │
│     Output: ChangeSemantics     │
│     - API_ADD/REMOVE/CHANGE     │
│     - PARAM_CHANGE              │
│     - BEHAVIOR_CHANGE           │
└───────┬─────────────────────────┘
        │
        ▼
┌─────────────────────────────────┐
│  2. Impact Assessment           │
│                                 │
│     Docs to Update:             │
│     - API Reference (P1)        │
│     - Architecture (P0)         │
│     - User Guide (P3)           │
│     - Examples (P2)             │
└───────┬─────────────────────────┘
        │
        ▼
┌─────────────────────────────────┐
│  3. Update Suggestion Generator │
│                                 │
│     For each doc:               │
│     - What to change            │
│     - Why (linked to code)      │
│     - Priority (BREAKING/MAJOR) │
└───────┬─────────────────────────┘
        │
        ├─────►┌──────────────────────────────┐
        │      │ 4a. Auto-Update (Low Risk)   │
        │      │    - Update API signatures   │
        │      │    - Add deprecation notes   │
        │      │    - Update examples         │
        │      └───────────┬──────────────────┘
        │                  │
        │                  ▼
        │      ┌──────────────────────────────┐
        │      │ 5. Meta-Validate Auto-Update │
        │      │    - Verify accuracy         │
        │      │    - Check formatting        │
        │      └───────────┬──────────────────┘
        │                  │
        ▼                  ▼
┌──────────────────────────────────────────────┐
│ 4b. Human Review (High Risk/Breaking)        │
│     - Create GitHub Issue                    │
│     - Assign to @Owner                       │
│     - Due date based on impact level         │
└──────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────┐
│  6. Pattern Learner             │
│     (UpdatePatternLearner)      │
│                                 │
│     Learn from:                 │
│     - Accepted suggestions      │
│     - Rejected suggestions      │
│     - Human edits               │
│                                 │
│     Update:                     │
│     - Suggestion rules          │
│     - Impact estimation         │
└─────────────────────────────────┘
```

#### 实现增强（基于现有 meta_evolve.py）

```python
# organs/D-Logos/organs/meta_evolve_closed_loop.py
from typing import List, Dict, Optional
from dataclasses import dataclass, field
import logging
from pathlib import Path

from .meta_evolve import (
    MetaEvolveEngine,
    ChangeSemantics,
    UpdateSuggestion,
    ChangeType,
    ImpactLevel
)

_log = logging.getLogger(__name__)

@dataclass
class EvolutionTask:
    """演化任务"""
    doc_path: Path
    suggestions: List[UpdateSuggestion]
    priority: str  # CRITICAL, HIGH, MEDIUM, LOW
    auto_updateable: bool
    owner: Optional[str] = None
    due_date: Optional[str] = None
    status: str = "pending"  # pending, in_progress, completed, rejected

@dataclass
class EvolutionCycle:
    """演化周期"""
    commit_hash: str
    changed_files: List[Path]
    tasks: List[EvolutionTask]
    auto_updated: int = 0
    human_reviewed: int = 0
    learning_applied: bool = False

class MetaEvolveClosedLoop:
    """元演化闭环引擎"""
    
    def __init__(self, evolve_engine: MetaEvolveEngine):
        self.evolve_engine = evolve_engine
        self.task_queue: List[EvolutionTask] = []
        self.history: List[EvolutionCycle] = []
    
    def process_code_change(self, commit_hash: str, 
                            changed_files: List[Path]) -> EvolutionCycle:
        """处理代码变更，触发文档演化"""
        
        cycle = EvolutionCycle(
            commit_hash=commit_hash,
            changed_files=changed_files,
            tasks=[]
        )
        
        for file_path in changed_files:
            # 1. 分析代码变更语义
            semantics = self.evolve_engine.analyze_code_changes(
                before=self._get_file_before(commit_hash, file_path),
                after=self._get_file_after(commit_hash, file_path),
                filepath=str(file_path)
            )
            
            # 2. 识别相关文档
            related_docs = self._find_related_docs(file_path, semantics)
            
            # 3. 生成更新建议
            for doc_path in related_docs:
                suggestions = self.evolve_engine.generate_update_suggestions(
                    semantics=semantics,
                    current_doc=doc_path.read_text()
                )
                
                if not suggestions:
                    continue
                
                # 4. 创建演化任务
                task = self._create_evolution_task(
                    doc_path=doc_path,
                    suggestions=suggestions,
                    semantics=semantics
                )
                
                cycle.tasks.append(task)
                self.task_queue.append(task)
        
        # 5. 执行自动更新（低风险任务）
        for task in cycle.tasks:
            if task.auto_updateable and task.priority in ["LOW", "MEDIUM"]:
                self._auto_update_doc(task)
                cycle.auto_updated += 1
            else:
                self._create_human_review_task(task)
                cycle.human_reviewed += 1
        
        self.history.append(cycle)
        
        # 6. 应用学习
        self._apply_learning(cycle)
        
        return cycle
    
    def _find_related_docs(self, code_file: Path, 
                           semantics: ChangeSemantics) -> List[Path]:
        """查找相关文档"""
        related = []
        
        # 策略 1: 基于 Authority 引用
        # 如果 code_file 被某些文档引用，这些文档需要更新
        
        # 策略 2: 基于路径映射
        # organs/D-Execution/organs/foo.py → docs/60-api/foo-api.md
        
        # 策略 3: 基于实体名匹配
        # 扫描文档中是否包含变更的类/函数名
        
        # TODO: 实现完整的查找逻辑
        return related
    
    def _create_evolution_task(self, doc_path: Path,
                                suggestions: List[UpdateSuggestion],
                                semantics: ChangeSemantics) -> EvolutionTask:
        """创建演化任务"""
        
        # 确定优先级
        if semantics.breaking or any(s.update_type == "REMOVE_SECTION" 
                                      for s in suggestions):
            priority = "CRITICAL"
            auto_updateable = False
        elif semantics.impact_level == ImpactLevel.MAJOR:
            priority = "HIGH"
            auto_updateable = False
        elif semantics.impact_level == ImpactLevel.MINOR:
            priority = "MEDIUM"
            auto_updateable = True
        else:
            priority = "LOW"
            auto_updateable = True
        
        # 确定 Owner
        owner = self._extract_doc_owner(doc_path)
        
        # 确定截止日期
        due_date = self._calculate_due_date(priority)
        
        return EvolutionTask(
            doc_path=doc_path,
            suggestions=suggestions,
            priority=priority,
            auto_updateable=auto_updateable,
            owner=owner,
            due_date=due_date
        )
    
    def _auto_update_doc(self, task: EvolutionTask) -> bool:
        """自动更新文档"""
        try:
            content = task.doc_path.read_text()
            
            for suggestion in task.suggestions:
                # 应用更新建议
                content = self._apply_suggestion(content, suggestion)
            
            task.doc_path.write_text(content)
            task.status = "completed"
            
            _log.info(f"Auto-updated {task.doc_path}")
            return True
            
        except Exception as e:
            _log.error(f"Auto-update failed for {task.doc_path}: {e}")
            task.status = "rejected"
            return False
    
    def _create_human_review_task(self, task: EvolutionTask):
        """创建人工审查任务"""
        # 创建 GitHub Issue
        issue_body = f"""
## 📝 文档更新建议

**文档**: `{task.doc_path}`  
**优先级**: {task.priority}  
**截止日期**: {task.due_date}

### 变更原因

代码发生变更，以下文档内容可能需要更新：

"""
        for i, suggestion in enumerate(task.suggestions, 1):
            issue_body += f"""
#### {i}. {suggestion.description}
- **类型**: {suggestion.update_type}
- **影响**: {suggestion.impact_level}
- **建议操作**: {suggestion.suggested_action}
"""
        
        # TODO: 调用 GitHub API 创建 Issue
        _log.info(f"Created human review task for {task.doc_path}")
    
    def _apply_learning(self, cycle: EvolutionCycle):
        """应用学习"""
        # 从已完成的更新中学习模式
        completed_tasks = [t for t in cycle.tasks if t.status == "completed"]
        
        for task in completed_tasks:
            # 提取更新模式
            pattern = self._extract_update_pattern(task)
            
            # 更新模式库
            self.evolve_engine.learn_update_pattern(
                code_change=cycle.changed_files,
                doc_update=pattern
            )
        
        cycle.learning_applied = True
```

---

### 机制三：文档权威引用图谱闭环

#### 工作流程

```
┌──────────────────┐
│  Scan All Docs   │
│  (Full Corpus)   │
└───────┬──────────┘
        │
        ▼
┌─────────────────────────────────┐
│  1. Authority Graph Builder     │
│                                 │
│     Extract:                    │
│     - Authority fields          │
│     - Inline links              │
│     - Cross-references          │
│                                 │
│     Build:                      │
│     - Directed graph (DAG)      │
│     - Nodes = Documents         │
│     - Edges = References        │
└───────┬─────────────────────────┘
        │
        ▼
┌─────────────────────────────────┐
│  2. Graph Analysis              │
│                                 │
│     Detect:                     │
│     - Orphan docs (in-degree=0) │
│     - Dead ends (out-degree=0)  │
│     - Broken links              │
│     - Circular deps (cycles)    │
│     - Central hubs (high degree)│
└───────┬─────────────────────────┘
        │
        ▼
┌─────────────────────────────────┐
│  3. Auto-Healing                │
│                                 │
│     For orphans:                │
│     - Suggest parent links      │
│     - Add to README indexes     │
│     - Flag for archive          │
│                                 │
│     For broken links:           │
│     - Find similar targets      │
│     - Suggest replacements      │
│     - Auto-fix if confident     │
└───────┬─────────────────────────┘
        │
        ▼
┌─────────────────────────────────┐
│  4. Visualization & Alert       │
│                                 │
│     Generate:                   │
│     - Mermaid diagram           │
│     - Interactive D3.js graph   │
│     - Health dashboard          │
│                                 │
│     Alert:                      │
│     - New orphans detected      │
│     - Broken link threshold     │
└─────────────────────────────────┘
```

#### 实现方案

```python
# organs/D-Logos/organs/authority_graph.py
import networkx as nx
from pathlib import Path
from typing import Dict, List, Set, Tuple
from dataclasses import dataclass
import re

@dataclass
class GraphNode:
    """图节点"""
    doc_path: str
    doc_type: str
    layer: str
    in_degree: int = 0
    out_degree: int = 0
    is_orphan: bool = False
    is_hub: bool = False

@dataclass
class GraphEdge:
    """图边"""
    source: str
    target: str
    link_type: str  # authority, inline_link, cross_ref
    anchor: str = ""

class AuthorityGraph:
    """权威引用图谱"""
    
    def __init__(self, docs_dir: Path):
        self.docs_dir = docs_dir
        self.graph = nx.DiGraph()
        self.nodes: Dict[str, GraphNode] = {}
        self.edges: List[GraphEdge] = []
    
    def build_graph(self):
        """构建引用图谱"""
        all_docs = list(self.docs_dir.rglob('*.md'))
        
        # Step 1: 创建所有节点
        for doc_path in all_docs:
            rel_path = str(doc_path.relative_to(self.docs_dir))
            metadata = self._parse_frontmatter(doc_path)
            
            node = GraphNode(
                doc_path=rel_path,
                doc_type=metadata.get('Type', 'Unknown'),
                layer=metadata.get('Layer', 'Unknown')
            )
            
            self.graph.add_node(rel_path)
            self.nodes[rel_path] = node
        
        # Step 2: 提取所有引用关系
        for doc_path in all_docs:
            rel_path = str(doc_path.relative_to(self.docs_dir))
            content = doc_path.read_text()
            
            # 提取 Authority 字段
            authority_refs = self._extract_authority_refs(content)
            for target in authority_refs:
                edge = GraphEdge(
                    source=rel_path,
                    target=target,
                    link_type='authority'
                )
                self.edges.append(edge)
                self.graph.add_edge(rel_path, target, type='authority')
            
            # 提取内联链接
            inline_links = self._extract_inline_links(content)
            for target, anchor in inline_links:
                edge = GraphEdge(
                    source=rel_path,
                    target=target,
                    link_type='inline_link',
                    anchor=anchor
                )
                self.edges.append(edge)
                self.graph.add_edge(rel_path, target, type='inline_link')
        
        # Step 3: 计算度数
        for node_id in self.graph.nodes():
            self.nodes[node_id].in_degree = self.graph.in_degree(node_id)
            self.nodes[node_id].out_degree = self.graph.out_degree(node_id)
            self.nodes[node_id].is_orphan = (self.graph.in_degree(node_id) == 0)
            self.nodes[node_id].is_hub = (self.graph.out_degree(node_id) > 10)
    
    def find_orphans(self) -> List[GraphNode]:
        """查找孤立文档"""
        return [
            node for node in self.nodes.values()
            if node.is_orphan and not node.doc_path.endswith('README.md')
        ]
    
    def find_broken_links(self) -> List[GraphEdge]:
        """查找断裂链接"""
        broken = []
        for edge in self.edges:
            target_path = self.docs_dir / edge.target
            if not target_path.exists() and not target_path.is_symlink():
                broken.append(edge)
        return broken
    
    def find_cycles(self) -> List[List[str]]:
        """查找循环依赖"""
        return list(nx.simple_cycles(self.graph))
    
    def get_central_hubs(self, top_k: int = 10) -> List[GraphNode]:
        """获取中心枢纽文档"""
        sorted_nodes = sorted(
            self.nodes.values(),
            key=lambda n: n.in_degree + n.out_degree,
            reverse=True
        )
        return sorted_nodes[:top_k]
    
    def suggest_parents_for_orphan(self, orphan: GraphNode) -> List[str]:
        """为孤立文档建议父级引用"""
        # 策略 1: 基于文档类型和层级
        # 同类型的其他文档通常有相似的父级
        
        # 策略 2: 基于内容相似度
        # 使用 TF-IDF 或 Embedding 计算相似度
        
        # 策略 3: 基于路径接近性
        # 同一目录下的文档可能有关系
        
        # TODO: 实现完整的建议逻辑
        return []
    
    def export_mermaid(self) -> str:
        """导出 Mermaid 格式的图谱"""
        mermaid_lines = ["graph TD"]
        
        # 只导出核心文档（P0/P1 优先级）
        core_nodes = {
            n.doc_path for n in self.nodes.values()
            if n.layer in ['L0', 'L1', 'L2'] or n.doc_type in ['Architecture', 'Standard']
        }
        
        for edge in self.edges:
            if edge.source in core_nodes and edge.target in core_nodes:
                source_id = edge.source.replace('/', '_').replace('.', '_').replace('-', '_')
                target_id = edge.target.replace('/', '_').replace('.', '_').replace('-', '_')
                mermaid_lines.append(f"  {source_id} --> {target_id}")
        
        return "\n".join(mermaid_lines)
    
    def _extract_authority_refs(self, content: str) -> List[str]:
        """提取 Authority 引用"""
        refs = []
        match = re.search(r'Authority:\s*(.+)', content)
        if match:
            authority = match.group(1).strip()
            # 清理路径
            authority_clean = authority.split('#')[0]
            if authority_clean.startswith('/'):
                authority_clean = authority_clean[1:]
            refs.append(authority_clean)
        return refs
    
    def _extract_inline_links(self, content: str) -> List[Tuple[str, str]]:
        """提取内联链接"""
        links = []
        # Markdown 链接：[text](url)
        for match in re.finditer(r'\[([^\]]+)\]\(([^)]+)\)', content):
            url = match.group(2).split('#')[0]  # 移除锚点
            if url.startswith('/'):
                url = url[1:]
            if url.endswith('.md'):
                links.append((url, match.group(1)))
        return links
    
    def _parse_frontmatter(self, path: Path) -> dict:
        """解析 YAML frontmatter"""
        import yaml
        content = path.read_text()
        match = re.search(r'^---\s*\n(.*?)\n---\s*$', content, re.DOTALL)
        if match:
            return yaml.safe_load(match.group(1))
        return {}
```

---

## 📊 度量指标体系

### 核心指标定义

```python
# organs/D-Logos/organs/metrics_dashboard.py
from dataclasses import dataclass
from typing import List, Dict
from datetime import datetime, timedelta

@dataclass
class DocHealthMetrics:
    """文档健康度指标"""
    
    # 质量指标
    frontmatter_completeness: float  # Frontmatter 完整率
    formal_summary_coverage: float   # 形式化摘要覆盖率
    ai_context_coverage: float       # AI Context 覆盖率
    naming_compliance: float         # 命名规范合规率
    
    # 对齐指标
    alignment_rate: float            # 文档 - 代码对齐率
    type_b_issues: int               # Type B 差异数（必须修复）
    type_c_issues: int               # Type C 差异数（建议修复）
    
    # 演化指标
    docs_auto_updated: int           # 自动更新文档数
    docs_human_reviewed: int         # 人工审查文档数
    avg_update_latency_hours: float  # 平均更新延迟（小时）
    
    # 图谱指标
    orphan_docs_count: int           # 孤立文档数
    broken_links_count: int          # 断裂链接数
    avg_in_degree: float             # 平均入度（被引用次数）
    
    # 计算整体健康度
    @property
    def overall_health_score(self) -> float:
        weights = {
            'frontmatter_completeness': 0.15,
            'formal_summary_coverage': 0.15,
            'ai_context_coverage': 0.15,
            'naming_compliance': 0.10,
            'alignment_rate': 0.20,
            'orphan_docs_inverse': 0.10,
            'broken_links_inverse': 0.15
        }
        
        score = (
            weights['frontmatter_completeness'] * self.frontmatter_completeness +
            weights['formal_summary_coverage'] * self.formal_summary_coverage +
            weights['ai_context_coverage'] * self.ai_context_coverage +
            weights['naming_compliance'] * self.naming_compliance +
            weights['alignment_rate'] * self.alignment_rate +
            weights['orphan_docs_inverse'] * (1 - min(1, self.orphan_docs_count / 50)) +
            weights['broken_links_inverse'] * (1 - min(1, self.broken_links_count / 20))
        )
        
        return round(score * 100, 2)  # 0-100 分

@dataclass
class EvolutionMetrics:
    """演化指标"""
    
    total_changes_detected: int       # 检测到的变更数
    update_suggestions_generated: int # 生成的更新建议数
    auto_update_success_rate: float   # 自动更新成功率
    human_review_acceptance_rate: float  # 人工审查接受率
    
    # 学习能力指标
    patterns_learned: int             # 学习的模式数
    suggestion_accuracy_improvement: float  # 建议准确率提升

class MetricsDashboard:
    """指标仪表盘"""
    
    def __init__(self):
        self.history: List[Dict] = []
    
    def collect_metrics(self) -> DocHealthMetrics:
        """收集当前指标"""
        # TODO: 实现完整的指标收集逻辑
        return DocHealthMetrics(
            frontmatter_completeness=0.55,  # 当前值
            formal_summary_coverage=0.35,
            ai_context_coverage=0.25,
            naming_compliance=0.91,
            alignment_rate=0.78,
            orphan_docs_count=12,
            broken_links_count=0,
            avg_in_degree=2.3
        )
    
    def generate_trend_report(self, days: int = 30) -> str:
        """生成趋势报告"""
        # 对比历史数据，生成趋势分析
        pass
    
    def export_prometheus_format(self) -> str:
        """导出 Prometheus 格式指标"""
        metrics = self.collect_metrics()
        
        return f"""
# HELP doc_health_score Overall documentation health score
# TYPE doc_health_score gauge
doc_health_score {metrics.overall_health_score}

# HELP frontmatter_completeness Frontmatter completeness ratio
# TYPE frontmatter_completeness gauge
frontmatter_completeness {metrics.frontmatter_completeness}

# HELP formal_summary_coverage Formal summary coverage ratio
# TYPE formal_summary_coverage gauge
formal_summary_coverage {metrics.formal_summary_coverage}

# HELP ai_context_coverage AI context coverage ratio
# TYPE ai_context_coverage gauge
ai_context_coverage {metrics.ai_context_coverage}

# HELP alignment_rate Doc-code alignment rate
# TYPE alignment_rate gauge
alignment_rate {metrics.alignment_rate}

# HELP orphan_docs_count Number of orphan documents
# TYPE orphan_docs_count gauge
orphan_docs_count {metrics.orphan_docs_count}
"""
```

### 目标值 vs 当前值

| 指标 | 当前值 | Phase 1 目标 | Phase 2 目标 | Phase 3 目标 |
|------|--------|------------|------------|------------|
| **Frontmatter 完整率** | 55% | 80% | 95% | 99% |
| **形式化摘要覆盖率** | 35% | 60% | 85% | 95% |
| **AI Context 覆盖率** | 25% | 50% | 80% | 90% |
| **命名规范合规率** | 91% | 98% | 100% | 100% |
| **文档 - 代码对齐率** | 78% | 85% | 92% | 95% |
| **孤立文档数** | 12 | 5 | 1 | 0 |
| **自动生成元数据占比** | 45% | 20% | 5% | <1% |

---

## 🗓️ 实施路线图

### Phase 1: 基础闭环 (Week 1-4)

**目标**: 建立自动化质量门禁和基础自愈能力

**里程碑**:
- [ ] M1.1: Quality Gate CI/CD集成 (Week 1)
- [ ] M1.2: Auto-Fix Engine 基础功能 (Week 2)
- [ ] M1.3: Meta-Validate 验证闭环 (Week 3)
- [ ] M1.4: Dashboard v1.0 (Week 4)

**关键交付物**:
```python
# Week 1: Quality Gate
- organs/D-Logos/organs/quality_probe.py
- .github/workflows/docs-closed-loop.yml
- bin/devtools/governance/docs_quality_gate.py

# Week 2: Auto-Fix Engine
- organs/D-Logos/organs/auto_fix_engine.py
- templates/auto_fix_stubs.py
- config/auto_fix_rules.json

# Week 3: Meta-Validate
- organs/D-Logos/organs/meta_validate_closed_loop.py
- organs/D-Logos/organs/benchmark_suite.py
- tests/unit/test_meta_validate_closed_loop.py

# Week 4: Dashboard
- organs/D-Logos/organs/metrics_dashboard.py
- docs/90-internal/reports/doc-health-dashboard.md
- bin/devtools/generate_doc_metrics.py
```

**验收标准**:
- ✅ CI 能自动拦截质量问题（拦截率>90%）
- ✅ 能自动修复简单问题（命名、frontmatter）
- ✅ 能生成质量报告并评论到 PR
- ✅ 指标dashboard 能正常显示

---

### Phase 2: 演化闭环 (Week 5-8)

**目标**: 实现文档自演化能力和图谱分析

**里程碑**:
- [ ] M2.1: Meta-Evolve 增强版 (Week 5)
- [ ] M2.2: Authority Graph 构建 (Week 6)
- [ ] M2.3: Auto-Healing 链接修复 (Week 7)
- [ ] M2.4: Pattern Learner 初版 (Week 8)

**关键交付物**:
```python
# Week 5: Meta-Evolve Enhanced
- organs/D-Logos/organs/meta_evolve_closed_loop.py
- organs/D-Logos/organs/change_semantics_analyzer.py
- config/evolution_rules.json

# Week 6: Authority Graph
- organs/D-Logos/organs/authority_graph.py
- bin/devtools/build_authority_graph.py
- docs/90-internal/reports/authority-graph-viz.md

# Week 7: Auto-Healing
- organs/D-Logos/organs/link_healer.py
- organs/D-Logos/organs/orphan_resolver.py
- tests/unit/test_authority_graph.py

# Week 8: Pattern Learner
- organs/D-Logos/organs/pattern_learner.py
- organs/D-Logos/organs/update_pattern_db.py
- data/patterns/update_patterns.json
```

**验收标准**:
- ✅ 能自动检测代码变更并生成文档更新建议
- ✅ 能自动修复低风险文档更新（成功率>85%）
- ✅ 能可视化 Authority 引用图谱
- ✅ 能从历史更新中学习模式

---

### Phase 3: 优化闭环 (Week 9-12)

**目标**: 系统自优化和全面集成

**里程碑**:
- [ ] M3.1: Feedback Loop 完整实现 (Week 9)
- [ ] M3.2: Plugin System 扩展 (Week 10)
- [ ] M3.3: Performance Optimization (Week 11)
- [ ] M3.4: Production Rollout (Week 12)

**关键交付物**:
```python
# Week 9: Feedback Loop
- organs/D-Logos/organs/feedback_collector.py
- organs/D-Logos/organs/rule_optimizer.py
- config/feedback_config.json

# Week 10: Plugin System
- organs/D-Logos/plugins/custom_quality_rule.py
- organs/D-Logos/plugins/custom_evolution_strategy.py
- docs/90-internal/plugins/plugin-dev-guide.md

# Week 11: Performance
- organs/D-Logos/organs/cache_manager.py
- organs/D-Logos/organs/parallel_scanner.py
- benchmarks/performance_report.md

# Week 12: Production
- deployment/kubernetes/logos-deployment.yaml
- docs/40-operations/logos-runbook.md
- docs/30-user-guides/logos-user-manual.md
```

**验收标准**:
- ✅ 系统能自动优化质量规则（误报率下降>50%）
- ✅ 支持自定义插件扩展
- ✅ 大规模文档库扫描<10 秒
- ✅ 全面上线运行，所有文档纳入闭环管理

---

## 🔧 技术栈和依赖

### 核心技术栈

```yaml
Runtime:
  - Python 3.13+
  - NetworkX (图谱分析)
  - PyYAML (Frontmatter 解析)
  - Tree-sitter (代码解析)

CI/CD:
  - GitHub Actions
  - pytest (单元测试)
  - coverage.py (覆盖率)

Visualization:
  - Mermaid.js (图谱可视化)
  - Plotly (指标图表)
  - D3.js (交互式图谱)

Storage:
  - SQLite (元数据存储)
  - Redis (缓存层 - 可选)

Monitoring:
  - Prometheus (指标采集)
  - Grafana (仪表盘)
```

### 与现有系统集成

```python
# 集成 BOS-URI 路由
from nucleus.Z_Microkernel.organs.bos_controller import Controller

# 注册 Logos 服务
Controller.register_service('logos', {
    'scan': 'bos://logos/scan',
    'validate': 'bos://logos/validate',
    'evolve': 'bos://logos/evolve',
    'metrics': 'bos://logos/metrics'
})

# 集成 BaseMembrane
from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class QualityProbe(BaseMembrane):
    """质量探针继承 BaseMembrane，获得沙盒和 EU 计费能力"""
    pass

# 集成 EU 经济模型
from organs.D_Economy.organs.energy_ledger import EnergyLedger

def charge_for_scan(doc_count: int) -> float:
    """文档扫描的 EU 成本"""
    return doc_count * 0.01  # 每篇文档 0.01 EU
```

---

## 🎯 成功度量

### 短期成功指标 (Phase 1 完成)

| 指标 | 基线 | 目标 | 测量方法 |
|------|------|------|----------|
| **CI 拦截率** | 0% | >90% | PR 中被标记的质量问题比例 |
| **自动修复率** | 0% | >60% | 简单问题的自动修复比例 |
| **质量报告生成时间** | N/A | <30 秒 | 从 commit 到报告生成的时间 |
| **团队满意度** | N/A | >4.0/5.0 | 团队调研问卷 |

### 中期成功指标 (Phase 2 完成)

| 指标 | 基线 | 目标 | 测量方法 |
|------|------|------|----------|
| **文档更新延迟** | 7 天 | <2 天 | 代码变更到文档更新的平均时间 |
| **自动更新成功率** | 0% | >85% | 自动更新无需人工干预的比例 |
| **孤立文档减少** | 12 篇 | <5 篇 | 孤立文档数量 |
| **演化模式学习** | 0 | >20 个 | 学习的更新模式数量 |

### 长期成功指标 (Phase 3 完成)

| 指标 | 基线 | 目标 | 测量方法 |
|------|------|------|----------|
| **文档健康度** | 88/100 | >95/100 | 综合健康评分 |
| **人工审查工作量** | 100% | <30% | 需要人工审查的更新比例 |
| **误报率** | N/A | <5% | Meta-Validate 的误报比例 |
| **系统性能** | N/A | <10 秒 | 千文档规模扫描时间 |

---

## 🚨 风险和缓解策略

### 技术风险

| 风险 | 概率 | 影响 | 缓解策略 |
|------|------|------|----------|
| **Auto-Fix 引入新问题** | 中 | 高 | - Meta-Validate 双重验证<br>- 人工审查高风险修复<br>- 快速回滚机制 |
| **Meta-Evolve 误判变更语义** | 中 | 中 | - 置信度阈值控制<br>- Pattern Learner 持续优化<br>- 人工反馈闭环 |
| **Authority Graph 性能瓶颈** | 低 | 中 | - 增量构建算法<br>- 缓存层优化<br>- 异步处理 |
| **与现有工具链冲突** | 低 | 高 | - 向后兼容设计<br>- 渐进式迁移<br>- 充分测试 |

### 组织风险

| 风险 | 概率 | 影响 | 缓解策略 |
|------|------|------|----------|
| **团队抵触自动化** | 中 | 中 | - 早期 Demo 展示价值<br>- 渐进式推广<br>- 培训和文档 |
| **过度依赖自动化** | 低 | 中 | - 明确自动化边界<br>- 保留人工审查通道<br>- 定期人工抽查 |
| **维护成本过高** | 低 | 高 | - 模块化设计<br>- 充分单元测试<br>- 知识共享文档 |

---

## 📋 附录

### A. 关键 API 接口

```python
# Quality Probe API
class QualityProbe:
    def scan(self, path: Path) -> List[QualityIssue]
    def auto_fix(self, issue: QualityIssue) -> AutoFixResult
    def validate(self, path: Path) -> ValidationResult

# Meta-Evolve API
class MetaEvolveEngine:
    def analyze_code_change(self, diff: GitDiff) -> ChangeSemantics
    def generate_update_suggestions(self, semantics: ChangeSemantics, 
                                     doc: str) -> List[UpdateSuggestion]
    def auto_update(self, suggestions: List[UpdateSuggestion]) -> UpdateResult
    def learn_pattern(self, code_change: GitDiff, doc_update: str) -> UpdatePattern

# Authority Graph API
class AuthorityGraph:
    def build(self) -> None
    def find_orphans(self) -> List[GraphNode]
    def find_broken_links(self) -> List[GraphEdge]
    def suggest_parents(self, orphan: GraphNode) -> List[str]
    def export_mermaid(self) -> str

# Metrics Dashboard API
class MetricsDashboard:
    def collect_metrics(self) -> DocHealthMetrics
    def generate_trend_report(self, days: int) -> str
    def export_prometheus(self) -> str
```

### B. 配置文件示例

```json
// config/closed_loop_config.json
{
  "quality_gate": {
    "enabled": true,
    "checks": ["frontmatter", "naming", "formal_summary", "ai_context"],
    "threshold": 0.85,
    "auto_fix_enabled": true,
    "auto_fix_types": ["naming", "frontmatter_stub"],
    "require_review_for": ["authority_change", "owner_change"]
  },
  
  "meta_evolve": {
    "enabled": true,
    "auto_update_threshold": 0.8,
    "breaking_change_require_human": true,
    "learn_from_history": true,
    "pattern_db_path": "data/patterns/update_patterns.json"
  },
  
  "authority_graph": {
    "enabled": true,
    "scan_interval_hours": 24,
    "alert_on_new_orphan": true,
    "auto_heal_broken_links": false,
    "visualization_format": "mermaid"
  },
  
  "metrics": {
    "collection_interval_minutes": 60,
    "export_formats": ["prometheus", "json", "markdown"],
    "retention_days": 90
  }
}
```

### C. 部署清单

```yaml
# deployment/docker-compose.yml
version: '3.8'

services:
  logos-core:
    build: ./organs/D-Logos
    environment:
      - BOS_ROOT=/app
      - LOGOS_CONFIG=/config/closed_loop_config.json
    volumes:
      - ../..:/app
      - ./config:/config
    command: python3 -m organs.D_Logos.closed_loop_daemon
  
  logos-metrics:
    image: prom/prometheus:latest
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - logos-data:/prometheus
    ports:
      - "9090:9090"
  
  logos-dashboard:
    image: grafana/grafana:latest
    volumes:
      - grafana-data:/var/lib/grafana
      - ./grafana/dashboards:/etc/grafana/provisioning/dashboards
    ports:
      - "3000:3000"
  
  logos-redis:
    image: redis:7-alpine
    volumes:
      - redis-data:/data

volumes:
  logos-data:
  grafana-data:
  redis-data:
```

---

**方案编制**: AI Architect (P8 Level)  
**审查人**: @Prime, @Architect  
**下次审查日期**: 2026-03-20  
**版本**: 1.0.0  
**状态**: DESIGN_REVIEW  

*"优秀的系统不是设计出来的，是演化出来的。但这个闭环，将为演化提供最肥沃的土壤。"*
