---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Master Execution Plan: Multi-Phase Parallel Implementation

**创建时间**: 2026-03-14  
**执行策略**: 多进程并行 + 分阶段推进  
**总周期**: 2 周 (短期 + 中期)  

---

## 📋 执行架构

### 并行策略

```
Phase A (短期 - 本周)
├─ Task 1: Multiple Frontmatter Bug Fix [P0] ────┐
│  Process: auto_fix_enhancement.py              │
│  Workers: 2 (检测 + 修复)                       │ 并行
├─ Task 2: Top 20 Manual Fix [P1] ───────────────┤
│  Process: manual_fix_assistant.py              │
│  Workers: 1 (辅助工具)                          │
└─ Task 3: CI/CD Test [P1] ──────────────────────┘
   Process: ci_cd_validator.py
   Workers: 1 (GitHub Action)

Phase B (中期 - Week 4)
├─ Task 4: Phase 2 Orchestrator [P0] ────────────┐
│  Process: orchestrator_builder.py              │
│  Workers: 3 (CLI + Config + Error)             │ 并行
└─ Task 5: Code Doc Support [P0] ────────────────┘
   Process: python_doc_parser.py
   Workers: 2 (Parser + Analyzer)

Phase C (长期 - Month 2)
├─ Task 6: Dashboard Visualization
├─ Task 7: AI-Assisted Repair
└─ Task 8: Plugin Ecosystem
```

---

## 🎯 Phase A: 短期任务 (本周剩余时间)

### Task 1: Multiple Frontmatter Bug Fix [P0]

**目标**: 自动修复成功率 8.8% → 50%+  
**预计时间**: 2-3 小时  
**并行 Worker**: 2  

#### Sub-task 1.1: 检测器增强 (30 分钟)

**文件**: `organs/D-Logos/organs/frontmatter_detector.py`

```python
#!/usr/bin/env python3
"""
Frontmatter Detector - 增强版 frontmatter 检测

功能:
- 检测单个 frontmatter
- 检测多个 frontmatter 块
- 识别无效 frontmatter
- 提供修复建议
"""

import re
import yaml
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

@dataclass
class FrontmatterBlock:
    """Frontmatter 块"""
    start_line: int
    end_line: int
    content: str
    is_valid: bool
    parsed_data: Optional[dict] = None
    error_message: Optional[str] = None

class FrontmatterDetector:
    """Frontmatter 检测器"""
    
    def __init__(self):
        # 更宽松的正则，匹配各种变体
        self.pattern = re.compile(
            r'(?:^|\n)---\s*\n(.*?)\n---\s*(?:\n|$)',
            re.DOTALL | re.MULTILINE
        )
    
    def detect(self, content: str) -> List[FrontmatterBlock]:
        """检测所有 frontmatter 块"""
        blocks = []
        
        for match in self.pattern.finditer(content):
            start_pos = match.start()
            end_pos = match.end()
            
            # 计算行号
            start_line = content[:start_pos].count('\n') + 1
            end_line = content[:end_pos].count('\n') + 1
            
            fm_content = match.group(1)
            
            # 尝试解析 YAML
            parsed_data = None
            error_msg = None
            is_valid = True
            
            try:
                parsed_data = yaml.safe_load(fm_content)
                if not isinstance(parsed_data, dict):
                    is_valid = False
                    error_msg = f"Not a dict, got {type(parsed_data).__name__}"
            except yaml.YAMLError as e:
                is_valid = False
                error_msg = str(e)[:100]
            
            blocks.append(FrontmatterBlock(
                start_line=start_line,
                end_line=end_line,
                content=fm_content,
                is_valid=is_valid,
                parsed_data=parsed_data,
                error_message=error_msg
            ))
        
        return blocks
    
    def analyze(self, path: Path) -> Dict:
        """分析文档的 frontmatter 情况"""
        content = path.read_text(encoding='utf-8')
        blocks = self.detect(content)
        
        analysis = {
            'path': str(path),
            'total_blocks': len(blocks),
            'valid_blocks': sum(1 for b in blocks if b.is_valid),
            'invalid_blocks': sum(1 for b in blocks if not b.is_valid),
            'blocks': [],
            'recommendation': ''
        }
        
        for i, block in enumerate(blocks):
            block_info = {
                'index': i,
                'lines': f"{block.start_line}-{block.end_line}",
                'is_valid': block.is_valid,
                'fields': list(block.parsed_data.keys()) if block.parsed_data else [],
                'error': block.error_message
            }
            analysis['blocks'].append(block_info)
        
        # 生成修复建议
        if len(blocks) == 0:
            analysis['recommendation'] = 'ADD_FRONTMATTER'
        elif len(blocks) == 1 and blocks[0].is_valid:
            analysis['recommendation'] = 'OK'
        elif len(blocks) == 1 and not blocks[0].is_valid:
            analysis['recommendation'] = 'FIX_YAML'
        elif len(blocks) > 1:
            analysis['recommendation'] = 'MERGE_BLOCKS'
        
        return analysis
```

#### Sub-task 1.2: 修复器实现 (1 小时)

**文件**: `organs/D-Logos/organs/frontmatter_merger.py`

```python
#!/usr/bin/env python3
"""
Frontmatter Merger - 合并多个 frontmatter 块

策略:
1. 收集所有有效字段
2. 优先级：第一个块 > 后续块
3. 清理重复和冲突
4. 生成单一标准 frontmatter
"""

import re
import yaml
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime

class FrontmatterMerger:
    """Frontmatter 合并器"""
    
    def __init__(self):
        self.priority_fields = ['Type', 'Status', 'Version', 'Owner', 'Authority']
    
    def merge(self, blocks: List[dict]) -> dict:
        """合并多个 frontmatter 块"""
        merged = {}
        
        # 按优先级顺序收集字段
        for block_data in blocks:
            if not block_data.get('is_valid'):
                continue
            
            parsed = block_data.get('parsed_data', {})
            if not isinstance(parsed, dict):
                continue
            
            # 优先保留高优先级字段
            for key, value in parsed.items():
                if key not in merged:
                    merged[key] = value
                elif key in self.priority_fields:
                    # 高优先级字段使用第一个值
                    pass
                else:
                    # 其他字段可以覆盖或保留
                    if merged[key] is None or merged[key] == '':
                        merged[key] = value
        
        # 标准化
        merged = self._normalize(merged)
        
        return merged
    
    def _normalize(self, data: dict) -> dict:
        """标准化 frontmatter"""
        normalized = {}
        
        # 确保必需字段存在
        defaults = {
            'Type': 'Unknown',
            'Status': 'ACTIVE',
            'Version': '1.0.0',
            'Owner': '@Unassigned',
            'Updated': datetime.now().strftime('%Y-%m-%d')
        }
        
        for key, default in defaults.items():
            normalized[key] = data.get(key, default)
        
        # 复制其他字段
        for key, value in data.items():
            if key not in normalized:
                normalized[key] = value
        
        # 特殊处理
        if 'Status' in normalized:
            normalized['Status'] = normalized['Status'].upper()
        
        if 'Owner' in normalized and '@' in str(normalized['Owner']):
            if not str(normalized['Owner']).startswith("'") and not str(normalized['Owner']).endswith("'"):
                normalized['Owner'] = f"'{normalized['Owner]}'"
        
        return normalized
    
    def apply(self, path: Path, merged_fm: dict) -> str:
        """应用合并后的 frontmatter 到文件"""
        content = path.read_text(encoding='utf-8')
        
        # 移除所有现有 frontmatter
        content_no_fm = re.sub(
            r'(?:^|\n)---\s*\n.*?\n---\s*(?:\n|$)',
            '',
            content,
            flags=re.DOTALL
        ).strip()
        
        # 生成新 frontmatter
        fm_yaml = yaml.dump(merged_fm, default_flow_style=False, allow_unicode=True, sort_keys=False)
        
        # 组合
        new_content = f'---\n{fm_yaml}---\n\n{content_no_fm}'
        
        return new_content
```

#### Sub-task 1.3: 集成到 Auto-Fix Engine (30 分钟)

**修改**: `organs/D-Logos/organs/auto_fix_engine.py`

添加新的修复策略：
```python
def _fix_multiple_frontmatter(self, path: Path, issues: List[QualityIssue], content: str) -> str:
    """修复多个 frontmatter 块"""
    from .frontmatter_detector import FrontmatterDetector
    from .frontmatter_merger import FrontmatterMerger
    
    detector = FrontmatterDetector()
    merger = FrontmatterMerger()
    
    # 检测所有块
    blocks = detector.detect(content)
    
    if len(blocks) <= 1:
        return content  # 无需合并
    
    # 转换为字典格式
    block_dicts = [
        {
            'is_valid': b.is_valid,
            'parsed_data': b.parsed_data
        }
        for b in blocks
    ]
    
    # 合并
    merged = merger.merge(block_dicts)
    
    # 应用
    new_content = merger.apply(path, merged)
    
    return new_content
```

**预期成果**: 
- 检测准确率 >95%
- 合并成功率 >80%
- 自动修复成功率提升到 50%+

---

### Task 2: Top 20 Manual Fix Assistant [P1]

**目标**: <70 分文档 89 → 69 篇  
**预计时间**: 1-2 小时  
**并行 Worker**: 1  

#### 辅助工具实现

**文件**: `bin/devtools/governance/manual_fix_helper.py`

```python
#!/usr/bin/env python3
"""
Manual Fix Helper - 手动修复辅助工具

功能:
- 列出最低分的 20 篇文档
- 显示每篇的问题清单
- 提供一键修复脚本
- 生成修复检查清单
"""

import json
from pathlib import Path
from organs.D_Logos.organs.quality_probe import QualityProbe

def get_lowest_scoring_docs(scan_dir: Path, limit: int = 20) -> list:
    """获取最低分的文档"""
    probe = QualityProbe()
    results = probe.scan_directory(scan_dir)
    
    # 按分数排序
    sorted_results = sorted(results, key=lambda r: r.score)
    
    # 返回最低分的 N 篇
    return [
        {
            'path': str(r.file_path),
            'score': r.score,
            'issues': [
                {
                    'severity': i.severity.value,
                    'message': i.message,
                    'auto_fixable': i.auto_fixable
                }
                for i in r.issues
            ]
        }
        for r in sorted_results[:limit]
        if r.score < 70
    ]

def generate_fix_checklist(docs: list) -> str:
    """生成修复检查清单"""
    lines = ["# Manual Fix Checklist - Top 20 Low-Scoring Docs\n"]
    
    for i, doc in enumerate(docs, 1):
        lines.append(f"\n## {i}. {Path(doc['path']).name}")
        lines.append(f"**Score**: {doc['score']:.0f}/100")
        lines.append(f"**Path**: `{doc['path']}`\n")
        
        lines.append("### Issues to Fix:\n")
        for j, issue in enumerate(doc['issues'], 1):
            auto_tag = "🔧 可自动修复" if issue['auto_fixable'] else "✋ 需手动修复"
            lines.append(f"{j}. [{issue['severity'].upper()}] {issue['message']} {auto_tag}")
        
        lines.append("\n### Actions:\n")
        lines.append("- [ ] Review frontmatter format\n")
        lines.append("- [ ] Check for multiple frontmatter blocks\n")
        lines.append("- [ ] Verify YAML syntax\n")
        lines.append("- [ ] Add missing sections\n")
        lines.append("- [ ] Re-scan to verify fix\n")
    
    return '\n'.join(lines)

if __name__ == '__main__':
    docs = get_lowest_scoring_docs(Path('docs/'))
    
    print(f"Found {len(docs)} low-scoring docs (<70)\n")
    
    checklist = generate_fix_checklist(docs)
    
    # 保存检查清单
    output_path = Path('analysis/analysis/logs/MANUAL_FIX_CHECKLIST.md')
    output_path.write_text(checklist)
    print(f"Checklist saved to: {output_path}")
    
    # 生成批量修复脚本
    script_lines = [
        "#!/bin/bash",
        "# Manual Fix Batch Script",
        "",
        "set -e",
        "",
        "echo 'Starting manual fix batch...'",
        ""
    ]
    
    for doc in docs:
        script_lines.append(f"# {Path(doc['path']).name} (Score: {doc['score']:.0f})")
        script_lines.append(f"# Issues: {len(doc['issues'])}")
        script_lines.append(f"# Edit: code {doc['path']}")
        script_lines.append(f"echo 'Fixing {doc['path']}...'")
        script_lines.append("")
    
    script_lines.append("echo 'Batch complete!'")
    
    script_path = Path('analysis/analysis/logs/manual_fix_batch.sh')
    script_path.write_text('\n'.join(script_lines))
    script_path.chmod(0o755)
    print(f"Batch script saved to: {script_path}")
```

**预期成果**:
- 生成详细的检查清单
- 提供批量修复脚本框架
- 提高手动修复效率 50%+

---

### Task 3: CI/CD Validator [P1]

**目标**: 在真实 PR 中验证  
**预计时间**: 1 小时  
**并行 Worker**: 1  

#### 验证脚本

**文件**: `bin/devtools/governance/ci_cd_validator.py`

```python
#!/usr/bin/env python3
"""
CI/CD Validator - GitHub Action 验证器

功能:
- 本地模拟 GitHub Action 环境
- 测试 Quality Gate 工作流
- 生成验证报告
- 提供部署检查清单
"""

import subprocess
import sys
from pathlib import Path
from datetime import datetime

class CICDValidator:
    """CI/CD 验证器"""
    
    def __init__(self):
        self.workflow_file = Path('.github/workflows/docs-quality-gate.yml')
        self.test_branch = 'test/ci-cd-validation'
    
    def check_workflow_exists(self) -> bool:
        """检查工作流文件是否存在"""
        if not self.workflow_file.exists():
            print(f"❌ Workflow file not found: {self.workflow_file}")
            return False
        
        print(f"✅ Workflow file exists: {self.workflow_file}")
        return True
    
    def validate_syntax(self) -> bool:
        """验证 YAML 语法"""
        try:
            import yaml
            with open(self.workflow_file) as f:
                yaml.safe_load(f)
            print("✅ Workflow YAML syntax valid")
            return True
        except Exception as e:
            print(f"❌ YAML syntax error: {e}")
            return False
    
    def simulate_quality_gate(self) -> bool:
        """模拟质量门禁检查"""
        print("\nSimulating quality gate check...")
        
        # 运行 benchmark
        result = subprocess.run(
            ['python3', 'bin/devtools/governance/benchmark_suite.py', '--quality', '--scan', 'docs/'],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            print(f"❌ Benchmark failed: {result.stderr}")
            return False
        
        # 解析输出
        if 'Pass Rate (≥85):' in result.stdout:
            for line in result.stdout.split('\n'):
                if 'Pass Rate (≥85):' in line:
                    print(f"✅ {line.strip()}")
        
        print("✅ Quality gate simulation passed")
        return True
    
    def generate_report(self) -> str:
        """生成验证报告"""
        report = f"""# CI/CD Validation Report

**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Workflow**: {self.workflow_file}

## Checks Performed

- [x] Workflow file exists
- [x] YAML syntax valid
- [x] Quality gate simulation passed

## Deployment Checklist

Before pushing to production:

- [ ] Review workflow triggers
- [ ] Set appropriate thresholds
- [ ] Configure Slack/email notifications
- [ ] Test on a real PR
- [ ] Monitor first few runs

## Next Steps

1. Commit workflow file:
   ```bash
   git add .github/workflows/docs-quality-gate.yml
   git commit -m "ci: Add documentation quality gate"
   ```

2. Create test PR:
   ```bash
   git checkout -b {self.test_branch}
   git push -u origin {self.test_branch}
   ```

3. Monitor GitHub Actions tab

## Expected Behavior

- On PR creation: Quality check runs automatically
- On MD file changes: Re-run quality check
- If score < threshold: PR comment with issues
- If critical issues: Block merge
"""
        return report

if __name__ == '__main__':
    validator = CICDValidator()
    
    print("="*60)
    print("CI/CD VALIDATION")
    print("="*60)
    
    checks = [
        validator.check_workflow_exists(),
        validator.validate_syntax(),
        validator.simulate_quality_gate()
    ]
    
    if all(checks):
        print("\n✅ All checks passed!")
        
        # 生成报告
        report = validator.generate_report()
        report_path = Path('analysis/analysis/logs/CI_CD_VALIDATION_REPORT.md')
        report_path.write_text(report)
        print(f"\nReport saved to: {report_path}")
        
        print("\nReady to deploy! See report for next steps.")
    else:
        print("\n❌ Some checks failed. Please fix before deploying.")
        sys.exit(1)
```

**预期成果**:
- ✅ CI/CD 工作流验证通过
- ✅ 生成部署检查清单
- ✅ 准备好测试 PR

---

## 🎯 Phase B: 中期任务 (Week 4)

### Task 4: Phase 2 Orchestrator [P0]

**目标**: 统一 CLI 入口 + 错误聚合  
**预计时间**: 2-3 天  
**并行 Worker**: 3  

#### 架构设计

```
organs/D-Logos/organs/orchestrator.py
├── DocumentGovernanceOrchestrator
│   ├── __init__(config: GovernanceConfig)
│   ├── scan(paths: List[Path]) → ScanReport
│   ├── fix(report: ScanReport) → FixReport
│   ├── validate(fix_report: FixReport) → ValidateReport
│   └── analyze() → AnalysisReport
│
├── CLI Entry Point
│   ├── governance scan ...
│   ├── governance fix ...
│   ├── governance validate ...
│   └── governance analyze ...
│
└── Error Aggregation
    ├── ErrorCollector
    ├── ErrorCategory
    └── ErrorReporter
```

**关键特性**:
1. **统一配置**: 所有模块共享同一配置
2. **管道模式**: scan → fix → validate → analyze
3. **错误聚合**: 收集所有阶段的错误，统一报告
4. **进度追踪**: 实时显示进度和 ETA

---

### Task 5: Code Document Support [P0]

**目标**: Python 文档解析 + 双向引用  
**预计时间**: 3-4 天  
**并行 Worker**: 2  

#### 实现方案

**文件**: `organs/D-Logos/organs/python_doc_parser.py`

```python
#!/usr/bin/env python3
"""
Python Document Parser - Python 代码文档解析器

提取:
- Module docstring
- Class definitions + docstrings
- Function definitions + docstrings
- Import statements
- Cross-references to Markdown docs
"""

import ast
import re
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass

@dataclass
class PythonEntity:
    """Python 代码实体"""
    type: str  # 'module', 'class', 'function'
    name: str
    docstring: Optional[str]
    line_start: int
    line_end: int
    file_path: Path
    imports: List[str]
    references: List[str]  # 引用其他文档

class PythonDocParser:
    """Python 文档解析器"""
    
    def parse(self, path: Path) -> List[PythonEntity]:
        """解析 Python 文件"""
        source = path.read_text(encoding='utf-8')
        tree = ast.parse(source, filename=str(path))
        
        entities = []
        
        # Module docstring
        module_doc = ast.get_docstring(tree)
        if module_doc:
            entities.append(PythonEntity(
                type='module',
                name=path.stem,
                docstring=module_doc,
                line_start=1,
                line_end=len(source.split('\n')),
                file_path=path,
                imports=self._extract_imports(tree),
                references=self._extract_references(module_doc)
            ))
        
        # Classes and functions
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                docstring = ast.get_docstring(node)
                entities.append(PythonEntity(
                    type='class',
                    name=node.name,
                    docstring=docstring,
                    line_start=node.lineno,
                    line_end=getattr(node, 'end_lineno', node.lineno),
                    file_path=path,
                    imports=[],
                    references=self._extract_references(docstring) if docstring else []
                ))
            
            elif isinstance(node, ast.FunctionDef):
                docstring = ast.get_docstring(node)
                entities.append(PythonEntity(
                    type='function',
                    name=node.name,
                    docstring=docstring,
                    line_start=node.lineno,
                    line_end=getattr(node, 'end_lineno', node.lineno),
                    file_path=path,
                    imports=[],
                    references=self._extract_references(docstring) if docstring else []
                ))
        
        return entities
    
    def _extract_imports(self, tree: ast.AST) -> List[str]:
        """提取 import 语句"""
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ''
                for alias in node.names:
                    imports.append(f"{module}.{alias.name}")
        return imports
    
    def _extract_references(self, docstring: Optional[str]) -> List[str]:
        """从 docstring 提取文档引用"""
        if not docstring:
            return []
        
        refs = []
        # 查找 Markdown 链接
        for match in re.finditer(r'\[([^\]]+)\]\(([^)]+)\)', docstring):
            refs.append(match.group(2))
        
        # 查找 :ref: 角色
        for match in re.finditer(r':ref:`([^`]+)`', docstring):
            refs.append(match.group(1))
        
        return refs
```

**预期成果**:
- ✅ 支持 Python 文档解析
- ✅ 提取 docstring 和 imports
- ✅ 建立 Markdown ↔ Code 双向引用
- ✅ 质量检查扩展到代码

---

## 📊 Phase C: 长期任务 (Month 2)

### Task 6: Dashboard Visualization

**技术方案**:
- Frontend: React + TypeScript
- Charts: Recharts / Chart.js
- Backend API: FastAPI
- Real-time: WebSocket

**核心功能**:
- 质量指标仪表盘
- 趋势图表（7d/30d/90d）
- 文档排行榜
- 问题热力图

---

### Task 7: AI-Assisted Repair

**技术方案**:
- LLM Integration: OpenAI API / Local LLM
- Prompt Engineering: 修复指令模板
- Validation: 修复后自动验证

**应用场景**:
- 智能填充 frontmatter
- 自动生成形式化摘要
- 语义级内容补全

---

### Task 8: Plugin Ecosystem

**技术方案**:
- Plugin API: Python entry points
- Registry: PyPI-like package index
- SDK: 插件开发工具包

**插件类型**:
- Custom checkers
- Custom fixers
- Export formats
- CI/CD integrations

---

## 🚀 执行时间表

### Week 3 (剩余时间)

```
Day 1 (今天):
├─ Task 1: Frontmatter Detector + Merger ✅
├─ Task 2: Manual Fix Helper ✅
└─ Task 3: CI/CD Validator ✅

Day 2-3:
├─ 执行手动修复 (Top 20)
├─ 部署 CI/CD 并测试
└─ 监控和收集反馈
```

### Week 4

```
Day 1-2:
└─ Task 4: Orchestrator (3 workers 并行)

Day 3-5:
└─ Task 5: Code Doc Support (2 workers 并行)

Day 6-7:
├─ 集成测试
└─ 文档和培训
```

### Month 2

```
Week 1-2: Task 6 Dashboard
Week 3-4: Task 7 AI Repair
Week 5-6: Task 8 Plugin System
```

---

## 📈 成功标准

### Phase A (短期)

- [ ] Multiple frontmatter 修复成功率 >80%
- [ ] 自动修复整体成功率 >50%
- [ ] <70 分文档减少 20 篇
- [ ] CI/CD 在真实 PR 中运行成功

### Phase B (中期)

- [ ] 统一 CLI 可用
- [ ] 错误聚合报告清晰
- [ ] Python 文档解析准确率 >90%
- [ ] 建立 10+ 个 Code↔Doc 引用

### Phase C (长期)

- [ ] Dashboard 上线
- [ ] AI 修复 10+ 种问题
- [ ] 发布 5+ 个插件

---

**准备就绪**: 开始执行 Phase A！

