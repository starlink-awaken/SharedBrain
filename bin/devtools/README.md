---
Type: Documentation
Status: ACTIVE
Layer: L4-Operations
Version: 1.0.0
Owner: '@Kiro'
Authority: AGENTS.md
Created: 2026-03-07
Updated: 2026-03-07
Summary: DevTools 工具集使用指南 — 元数据管理、审计、模板生成工具的完整文档
Tags:
  - documentation
  - devtools
  - metadata
  - automation
  - guide
---

# DevTools 工具集使用指南

本目录包含用于 SharedBrain B-OS 开发和维护的各种工具，特别是元数据管理相关的自动化工具。

## 📁 目录结构

```
bin/devtools/
├── README.md                           # 本文档
├── templates/
│   └── generate_metadata.py          # 元数据模板生成器
├── audit/
│   └── metadata_audit.py              # 元数据审计工具
└── cleanup/
    └── remove_invalid_organ_directories.py
```

## 🛠️ 工具列表

### 1. 元数据模板生成器 (generate_metadata.py)

为新文件自动生成符合全息元数据标准公理 (R0-ACT-SYS-AX01-10) 的 YAML frontmatter 元数据。

#### 功能特性

- ✅ 自动检测文件类型（Test, Organ, Framework, Infrastructure, Documentation, Report）
- ✅ 自动检测架构层级（L-∞, L0, L1, L2, L3, L4）
- ✅ 自动检测所属域（D-Execution, D-Economy, D-Memory 等）
- ✅ 自动生成 Authority 字段（指向上游文档）
- ✅ 支持自定义所有元数据字段
- ✅ 可直接写入文件或输出到标准输出

#### 使用方法

**基本用法（自动检测所有字段）：**

```bash
# 生成元数据并打印到标准输出
python3 bin/devtools/templates/generate_metadata.py \
  --file tests/unit/organs/D-Execution/test_new_feature.py

# 生成元数据并写入文件开头
python3 bin/devtools/templates/generate_metadata.py \
  --file tests/unit/organs/D-Execution/test_new_feature.py \
  --output
```

**自定义元数据字段：**

```bash
python3 bin/devtools/templates/generate_metadata.py \
  --file organs/D-Execution/organs/new_orchestrator.py \
  --type organ \
  --layer L3-Execution \
  --owner Kiro \
  --summary "新的任务编排器 — 支持动态优先级调度" \
  --description "实现基于优先级的动态任务调度算法" \
  --constraint "PRIORITY_SCHEDULING" \
  --output
```

**为文档文件生成元数据：**

```bash
python3 bin/devtools/templates/generate_metadata.py \
  --file docs/90-internal/reports/2026-03-08-performance-analysis.md \
  --type report \
  --summary "性能分析报告 — 2026-03-08" \
  --output
```

#### 参数说明

| 参数 | 必需 | 说明 | 默认值 |
|------|------|------|--------|
| `--file` | ✅ | 目标文件路径 | - |
| `--type` | ❌ | 文件类型 | 自动检测 |
| `--layer` | ❌ | 架构层级 | 自动检测 |
| `--domain` | ❌ | 所属域 | 自动检测 |
| `--owner` | ❌ | 所有者 | Kiro |
| `--summary` | ❌ | 一句话摘要 | TODO |
| `--description` | ❌ | 详细描述 | TODO |
| `--constraint` | ❌ | 约束声明 | TODO_CONSTRAINT |
| `--output` | ❌ | 写入文件（否则打印） | false |

#### 自动检测规则

**文件类型检测：**
- `test_*.py` → Test
- `*report*.md` → Report
- `*.md` → Documentation
- `organs/D-*/organs/*.py` → Organ
- `*engine*.py` or `*base*.py` → Framework
- 其他 `.py` → Infrastructure

**层级检测：**
- `Z-Spore/` or `dna/` → L-∞
- `Z-Core/` → L0
- `Z-Microkernel/` → L2
- `organs/D-*/` → L3
- `tests/` → L3 (根据测试目标)
- `docs/` or `bin/` → L4-Operations

**域检测：**
- `D-Execution/` → execution
- `D-Economy/` → economy
- `D-Memory/` → memory
- `D-Immunity/` → immunity
- `D-Genesis/` → genesis
- `D-Excretion/` → excretion
- `D-Gateway/` → gateway
- `D-Logos/` → logos

### 2. 元数据审计工具 (metadata_audit.py)

定期扫描系统中所有文件的元数据完整性，生成详细的审计报告。

#### 功能特性

- ✅ 扫描所有 Python 和 Markdown 文件
- ✅ 检查元数据完整性（必需字段）
- ✅ 统计元数据合规率
- ✅ 按类型、层级统计文件分布
- ✅ 生成摘要或详细报告
- ✅ 支持输出到文件或标准输出

#### 使用方法

**快速审计（摘要报告）：**

```bash
# 审计当前目录，打印摘要
python3 bin/devtools/audit/metadata_audit.py

# 审计指定目录
python3 bin/devtools/audit/metadata_audit.py --directory organs/D-Execution
```

**详细审计报告：**

```bash
# 生成详细报告并保存
python3 bin/devtools/audit/metadata_audit.py \
  --report detailed \
  --output .agent/metadata-audit-detailed.md
```

**每周审计报告：**

```bash
# 生成带时间戳的每周报告
python3 bin/devtools/audit/metadata_audit.py \
  --report weekly \
  --output .agent/reports/metadata-audit-weekly.md
# 输出: .agent/reports/metadata-audit-weekly-2026-03-07.md
```

#### 参数说明

| 参数 | 必需 | 说明 | 默认值 |
|------|------|------|--------|
| `--directory` | ❌ | 要审计的目录 | . (当前目录) |
| `--report` | ❌ | 报告类型 | summary |
| `--output` | ❌ | 输出文件路径 | - (打印到标准输出) |

**报告类型：**
- `summary`: 摘要报告（总体统计 + 按类型/层级统计）
- `detailed`: 详细报告（包含缺失元数据的文件列表）
- `weekly`: 每周报告（详细报告 + 时间戳文件名）

#### 审计报告示例

```
================================================================================
元数据审计报告 (Metadata Audit Report)
================================================================================
审计时间: 2026-03-07 16:25:00
审计目录: /path/to/SharedBrain

## 总体统计
--------------------------------------------------------------------------------
总文件数: 450
包含元数据: 432 (96.0%)
缺失元数据: 18
元数据不完整: 5

## 按类型统计
--------------------------------------------------------------------------------
  Organ: 85
  Framework: 32
  Infrastructure: 45
  Test: 180
  Documentation: 90

## 按层级统计
--------------------------------------------------------------------------------
  L-∞: 12
  L0: 8
  L2: 45
  L3: 320
  L4-Operations: 47

## 审计结论
--------------------------------------------------------------------------------
✅ 优秀 - 元数据完整性达到 95% 以上

================================================================================
```

### 3. Pre-commit Hook (pre-commit-metadata-validation)

在 Git 提交前自动验证暂存文件的元数据完整性。

#### 安装方法

```bash
# 方法 1: 使用 Git hooks 目录（推荐）
ln -s ../../.githooks/pre-commit-metadata-validation .git/hooks/pre-commit

# 方法 2: 配置 Git hooks 路径
git config core.hooksPath .githooks
```

#### 工作原理

1. 检测所有暂存的 `.py` 和 `.md` 文件
2. 验证每个文件是否包含 YAML frontmatter
3. 检查必需字段（Type, Status, Summary）
4. 如果验证失败，阻止提交并显示错误信息

#### 跳过验证

如果需要临时跳过验证（不推荐）：

```bash
git commit --no-verify -m "message"
```

## 📋 工作流程示例

### 场景 1: 创建新的测试文件

```bash
# 1. 创建文件
touch tests/unit/organs/D-Execution/test_priority_scheduler.py

# 2. 生成元数据
python3 bin/devtools/templates/generate_metadata.py \
  --file tests/unit/organs/D-Execution/test_priority_scheduler.py \
  --summary "优先级调度器单元测试 — 动态优先级调整、任务抢占" \
  --output

# 3. 编写测试代码
vim tests/unit/organs/D-Execution/test_priority_scheduler.py

# 4. 提交（自动验证元数据）
git add tests/unit/organs/D-Execution/test_priority_scheduler.py
git commit -m "test: add priority scheduler unit tests"
```

### 场景 2: 创建新的 Organ

```bash
# 1. 创建文件
touch organs/D-Execution/organs/priority_scheduler.py

# 2. 生成元数据
python3 bin/devtools/templates/generate_metadata.py \
  --file organs/D-Execution/organs/priority_scheduler.py \
  --type organ \
  --summary "优先级调度器 — 基于优先级的动态任务调度" \
  --constraint "PRIORITY_SCHEDULING" \
  --output

# 3. 实现代码
vim organs/D-Execution/organs/priority_scheduler.py

# 4. 提交
git add organs/D-Execution/organs/priority_scheduler.py
git commit -m "feat(execution): add priority scheduler organ"
```

### 场景 3: 每周元数据审计

```bash
# 1. 运行每周审计
python3 bin/devtools/audit/metadata_audit.py \
  --report weekly \
  --output .agent/reports/metadata-audit-weekly.md

# 2. 查看报告
cat .agent/reports/metadata-audit-weekly-2026-03-07.md

# 3. 如果发现缺失元数据的文件，批量补充
for file in $(grep "❌" .agent/reports/metadata-audit-weekly-2026-03-07.md | awk '{print $2}'); do
  python3 bin/devtools/templates/generate_metadata.py --file "$file" --output
done

# 4. 提交审计报告
git add .agent/reports/metadata-audit-weekly-2026-03-07.md
git commit -m "docs: weekly metadata audit report"
```

## 🔧 高级用法

### 批量生成元数据

```bash
# 为所有缺失元数据的测试文件生成元数据
find tests/unit -name "test_*.py" -type f | while read file; do
  if ! head -n 20 "$file" | grep -q "^---$"; then
    echo "Generating metadata for $file"
    python3 bin/devtools/templates/generate_metadata.py --file "$file" --output
  fi
done
```

### 自定义审计规则

编辑 `bin/devtools/audit/metadata_audit.py`，修改 `REQUIRED_FIELDS` 字典：

```python
REQUIRED_FIELDS = {
    "python": ["Type:", "Status:", "Version:", "Owner:", "Authority:", "Layer:", "Summary:", "Tags:"],
    "markdown": ["Type:", "Status:", "Version:", "Owner:", "Authority:", "Summary:", "Tags:"]
}
```

### CI/CD 集成

在 `.github/workflows/metadata-check.yml` 中添加：

```yaml
name: Metadata Check

on: [push, pull_request]

jobs:
  metadata-audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.13'
      - name: Run metadata audit
        run: |
          python3 bin/devtools/audit/metadata_audit.py --report detailed
```

## 📚 相关文档

- [全息元数据标准公理](../../nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md)
- [元数据审计报告](../../.agent/METADATA_AUDIT_REPORT.md)
- [元数据补充报告](../../.agent/METADATA_SUPPLEMENT_2026-03-07.md)
- [AGENTS.md 全局导航](../../AGENTS.md)

## 🐛 故障排除

### 问题 1: 生成的元数据不准确

**解决方案**: 使用自定义参数明确指定元数据字段

```bash
python3 bin/devtools/templates/generate_metadata.py \
  --file your_file.py \
  --type organ \
  --layer L3 \
  --domain execution \
  --summary "Your custom summary" \
  --output
```

### 问题 2: Pre-commit hook 不工作

**解决方案**: 检查 hook 是否可执行

```bash
chmod +x .githooks/pre-commit-metadata-validation
ls -la .git/hooks/pre-commit
```

### 问题 3: 审计工具扫描太慢

**解决方案**: 限制扫描范围

```bash
# 只审计特定域
python3 bin/devtools/audit/metadata_audit.py --directory organs/D-Execution
```

## 🤝 贡献指南

如果需要添加新的工具或改进现有工具：

1. 在相应目录下创建新的 Python 脚本
2. 添加完整的 YAML frontmatter 元数据
3. 更新本 README 文档
4. 添加单元测试（如果适用）
5. 提交 PR

---

**维护者**: @Kiro  
**最后更新**: 2026-03-07  
**版本**: 1.0.0
