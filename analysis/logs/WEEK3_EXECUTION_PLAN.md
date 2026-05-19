---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Week 3 Execution Plan: Mass Repair Campaign

**日期**: 2026-03-13  
**目标**: 将文档质量达标率从 47.4% 提升到 80%+  
**范围**: 全部 285 篇文档  
**前置条件**: Phase 1 架构优化已完成 ✅  

---

## 📊 当前状态基线

根据最新 Benchmark 报告：

```
Total Documents: 285
Average Score: 74.98/100
Pass Rate (≥85): 47.4%  ← 需要提升到 80%+
Pass Rate (≥70): 66.3%

Score Distribution:
  90-100:  46 docs (16.1%)  ← 优秀，保持
  85-89:   89 docs (31.2%)  ← 达标，可优化到 90+
  70-84:   54 docs (18.9%)  ← 重点修复对象
  <70:     96 docs (33.7%)  ← 优先修复对象
```

### 修复优先级

**P0 - 紧急 (96 篇 <70 分)**
- 目标：至少提升到 70+
- 预计修复问题：~400 个
- 预估时间：2-3 小时

**P1 - 重要 (54 篇 70-84 分)**
- 目标：提升到 85+
- 预计修复问题：~150 个
- 预估时间：1-2 小时

**P2 - 优化 (89 篇 85-89 分)**
- 目标：部分优化到 90+
- 预计修复问题：~50 个
- 预估时间：30 分钟

---

## 🛠️ 修复策略

### 使用优化后的架构

```python
# 新的统一 API
from organs.D_Logos.organs import (
    QualityProbe,
    AutoFixEngine,
    GovernanceConfig,
    open_document
)

# 加载配置
config = GovernanceConfig.load()

# 批量修复流程
for doc_path in low_score_docs:
    doc = open_document(doc_path)
    
    # 扫描
    probe = QualityProbe(config=config.quality)
    result = probe.scan(doc.path)
    
    # 修复
    fixer = AutoFixEngine(config=config.auto_fix)
    fixed_content = fixer.fix_all(result.issues)
    
    # 验证
    new_result = probe.scan(doc.path)
    if new_result.score >= target_score:
        print(f"✅ {doc_path}: {result.score} → {new_result.score}")
```

### 配置文件优化

使用 `.governance-config.yaml` 调整参数：

```yaml
quality:
  pass_threshold: 85.0  # 目标分数
  
auto_fix:
  dry_run_by_default: false  # 实际修复
  backup_before_fix: true    # 保留备份
  enabled_strategies:
    - frontmatter
    - formal_summary
    - ai_context
```

---

## 📋 执行步骤

### Step 1: 准备环境 (5 分钟)

```bash
# 激活虚拟环境（如果有）
source .venv/bin/activate

# 确认依赖
pip install pyyaml rich networkx

# 备份当前状态
git status
git add -A
git commit -m "chore: snapshot before Week 3 mass repair"
```

### Step 2: 运行基准扫描 (2 分钟)

```bash
cd /Users/xiamingxing/SharedBrain
PYTHONPATH=. python3 bin/devtools/governance/benchmark_suite.py --quality --scan docs/
```

记录当前分数分布。

### Step 3: 识别低分文档 (1 分钟)

```bash
PYTHONPATH=. python3 -c "
from organs.D_Logos.organs.quality_probe import QualityProbe
from pathlib import Path

probe = QualityProbe()
results = probe.scan_directory(Path('docs/'))

# 按分数排序
sorted_results = sorted(results, key=lambda r: r.score)

print('Low Scoring Docs (<70):')
for r in sorted_results:
    if r.score < 70:
        print(f'  {r.score:.0f}  {r.file_path}')

print(f'\nTotal: {sum(1 for r in results if r.score < 70)} docs')
"
```

### Step 4: 批量自动修复 (30-60 分钟)

```bash
# 使用优化后的 batch_auto_fix（支持配置）
PYTHONPATH=. python3 bin/devtools/governance/batch_auto_fix.py \
  --scan docs/ \
  --min-score 70 \
  --apply \
  --output analysis/analysis/logs/batch_fix_week3.json \
  --verbose
```

### Step 5: 手动修复复杂问题 (1-2 小时)

针对自动修复失败的文档：

```bash
# 查看修复报告
cat analysis/analysis/logs/batch_fix_week3.json | python3 -m json.tool | less

# 找出仍然低分的文档
PYTHONPATH=. python3 -c "
import json
with open('analysis/analysis/logs/batch_fix_week3.json') as f:
    data = json.load(f)

for result in data.get('all_results', []):
    if result['post_score'] < 85:
        print(f\"{result['file_path']}: {result['pre_score']} → {result['post_score']}\")
        print(f\"  Remaining issues: {result['issues_after']}\")
"
```

手动编辑这些文档，解决：
- Frontmatter 格式错误
- 多个 frontmatter 块
- YAML 语法错误
- 字段值不规范

### Step 6: 验证修复效果 (5 分钟)

```bash
PYTHONPATH=. python3 bin/devtools/governance/benchmark_suite.py \
  --run-all \
  --scan docs/ \
  --output analysis/analysis/logs/benchmark_post_week3.json
```

对比修复前后的数据。

### Step 7: 生成报告 (5 分钟)

创建 `analysis/analysis/logs/ITERATION_07_WEEK3_MASS_REPAIR.md` 报告。

---

## 🎯 成功标准

**必须达成**:
- [ ] 达标率 (≥85) 从 47.4% 提升到 **80%+**
- [ ] 平均分从 74.98 提升到 **85+**
- [ ] <70 分的文档从 96 篇减少到 **<20 篇**

**争取达成**:
- [ ] 90+ 分的文档比例提升
- [ ] 零 Critical 级别问题
- [ ] 所有文档都有完整的 frontmatter

---

## ⏱️ 时间估算

| 步骤 | 预计时间 |
|------|----------|
| 准备环境 | 5 分钟 |
| 基准扫描 | 2 分钟 |
| 识别低分文档 | 1 分钟 |
| 批量自动修复 | 30-60 分钟 |
| 手动修复 | 1-2 小时 |
| 验证效果 | 5 分钟 |
| 生成报告 | 5 分钟 |
| **总计** | **2.5-4 小时** |

---

## 🔧 工具和脚本

### 已有工具

1. `bin/devtools/governance/batch_auto_fix.py` - 批量修复
2. `bin/devtools/governance/benchmark_suite.py` - 基准测试
3. `organs/D-Logos/organs/quality_probe.py` - 质量检测
4. `organs/D-Logos/organs/auto_fix_engine.py` - 自动修复

### 新增工具（Phase 1 优化）

1. `organs/D-Logos/organs/document.py` - 文档抽象层
2. `organs/D-Logos/organs/config_manager.py` - 配置管理
3. `.governance-config.yaml` - 统一配置文件

---

## 📊 预期成果

### Before (Week 2 结束)

```
Average Score: 74.98
Pass Rate (≥85): 47.4%
Pass Rate (≥70): 66.3%

90-100:  46 docs (16.1%)
85-89:   89 docs (31.2%)
70-84:   54 docs (18.9%)
<70:     96 docs (33.7%)
```

### After (Week 3 目标)

```
Average Score: 85.0+ 
Pass Rate (≥85): 80.0%+  ← +32.6%
Pass Rate (≥70): 93.0%+  ← +26.7%

90-100:  80 docs (28.1%)  ← +12.0%
85-89:  148 docs (51.9%)  ← +20.7%
70-84:   40 docs (14.0%)  ← -4.9%
<70:     17 docs (6.0%)   ← -27.7%
```

---

## 🚨 风险与应对

### 风险 1: 自动修复引入新问题

**概率**: 中  
**影响**: 高

**应对**:
- ✅ 启用 `backup_before_fix: true`
- ✅ 使用 git 追踪变更
- ✅ 修复后运行完整测试套件

### 风险 2: 某些文档无法自动修复

**概率**: 高  
**影响**: 中

**应对**:
- ✅ 优先修复能自动修复的
- ✅ 标记需要手动修复的
- ✅ 分配专门时间手动处理

### 风险 3: 性能问题

**概率**: 低  
**影响**: 低

**应对**:
- ✅ 当前性能 2860 docs/s，足够快
- ✅ 分批处理（每次 50-100 篇）
- ✅ 监控系统资源

---

## 📝 后续行动

Week 3 完成后：

1. **CI/CD 上线** (Week 4 P0)
   - 部署 GitHub Action
   - 在真实 PR 中测试

2. **Code 文档支持** (Week 4 P1)
   - 实现 Python 文档解析
   - 建立 Markdown ↔ Code 引用

3. **Dashboard 可视化** (Week 5)
   - Web UI 展示质量指标
   - 实时趋势图表

---

**准备就绪**: ✅ Phase 1 架构优化完成  
**开始时间**: 随时可以启动  
**预计完成**: 2.5-4 小时

