---
Type: Guide
Status: ACTIVE
Layer: L4
Summary: Complete organization guide for docs/90-internal - naming conventions, structure, and rules
Created: '2026-03-07'
Updated: '2026-03-07'
Tags:
  - organization
  - guide
  - standards
  - conventions
Authority: docs/AGENTS.md
---

# 90-internal 文档组织规范

## 📋 目录结构

```
docs/90-internal/
├── README.md                          # 总索引
├── ORGANIZATION_GUIDE.md              # 本文档 - 组织规范
├── ORGANIZATION_SUMMARY.md            # 组织总结
│
├── reports/                           # 项目报告
│   ├── README.md                      # 报告索引
│   └── YYYY-MM-DD-{task-name}/        # 按日期和任务分组
│       ├── README.md                  # 任务概览
│       ├── {NN}-{report-name}.md      # 报告文件（编号）
│       └── {NN}-{report-name}-zh.md   # 中文报告（-zh 后缀）
│
├── plans/                             # 计划文档
│   └── YYYY-MM-DD-{plan-name}.md      # 计划文件
│
├── archive/                           # 历史归档
│   ├── README.md                      # 归档索引
│   ├── YYYY-MM-DD-{doc-name}.md       # 归档文档
│   │
│   ├── strategy/                      # 策略文档归档
│   │   └── YYYY-MM-DD-{strategy-name}.md
│   │
│   ├── architecture-process/          # 架构过程归档
│   │   └── YYYY-MM-DD-{process-name}.md
│   │
│   ├── assessments/                   # 评估归档
│   │   ├── YYYY-MM-DD-{assessment-name}.md
│   │   └── YYYY-MM-DD-{project-name}/ # 项目评估
│   │       ├── {NN}-{doc-name}.md
│   │       └── README.md
│   │
│   └── implementation/                # 实施归档
│       ├── YYYY-MM-DD-{impl-name}.md
│       ├── YYYY-MM-DD-{project-name}/ # 项目实施
│       │   ├── {NN}-{doc-name}.md
│       │   └── README.md
│       └── completed/                 # 已完成项目
│           ├── README.md
│           ├── YYYY-MM-DD-{doc-name}.md
│           ├── YYYY-MM-DD-{project-name}/
│           │   ├── {NN}-{doc-name}.md
│           │   └── README.md
│           └── architecture/          # 架构相关
│               └── {NN}-{doc-name}.md
│
└── governance/                        # 治理文档
    ├── README.md                      # 治理索引
    │
    ├── adr/                           # 架构决策记录
    │   ├── README.md
    │   └── ADR-{NNN}-{title}.md       # ADR 编号格式
    │
    ├── debt/                          # 技术债务
    │   ├── README.md
    │   └── {NN}-{topic}.md            # 按优先级编号
    │
    └── reports/                       # 治理报告
        └── YYYY-MM-DD-{report-name}.md
```

## 📝 命名规范

### 1. 日期格式

**统一使用**: `YYYY-MM-DD` 格式

✅ **正确示例**:
- `2026-03-07-file-management`
- `2026-03-01-architecture-audit.md`
- `2026-03-05-gitnexus-assessment`

❌ **错误示例**:
- `20260307-file-management` (连写)
- `2026-03-file-management` (缺少日期)
- `2026-file-management` (只有年份)

### 2. 文件命名

#### 2.1 报告文件 (reports/)

**格式**: `{NN}-{descriptive-name}.md` 或 `{NN}-{descriptive-name}-zh.md`

- `{NN}`: 两位数字编号 (01, 02, 03...)
- `{descriptive-name}`: 描述性名称，使用 kebab-case
- `-zh`: 中文文档后缀

**编号规则**:
- `00-`: 提案和规划文档
- `01-`: 主要实施报告
- `02-`: 次要报告和总结
- `03-`: 额外分析和细节
- `04-`: 完成通知和公告

**示例**:
```
reports/2026-03-07-file-management/
├── 00-proposal-zh.md
├── 01-implementation-report.md
├── 02-final-migration-report.md
├── 03-summary-zh.md
└── 04-completion-notice-zh.md
```

#### 2.2 计划文件 (plans/)

**格式**: `YYYY-MM-DD-{plan-name}.md`

**示例**:
- `2026-03-07-final-cleanup-plan.md`
- `2026-03-10-database-migration-plan.md`

#### 2.3 归档文件 (archive/)

**格式**: `YYYY-MM-DD-{doc-name}.md` 或 `YYYY-MM-DD-{doc-name}-zh.md`

**示例**:
- `2026-03-01-organization-summary-zh.md`
- `2026-03-02-architecture-consolidation-plan.md`

#### 2.4 治理文件 (governance/)

**ADR 格式**: `ADR-{NNN}-{title}.md`
- `{NNN}`: 三位数字编号 (001, 002, 003...)
- `{title}`: kebab-case 标题

**Debt 格式**: `{NN}-{topic}.md`
- `{NN}`: 两位数字优先级 (01=最高)
- `{topic}`: kebab-case 主题

**示例**:
```
governance/
├── adr/
│   ├── ADR-001-use-sqlite-for-persistence.md
│   └── ADR-002-adopt-microkernel-architecture.md
└── debt/
    ├── 01-test-fixes-needed.md
    └── 02-storage-provider-migration.md
```

### 3. 目录命名

#### 3.1 任务目录 (reports/, archive/)

**格式**: `YYYY-MM-DD-{task-name}`

- 使用 kebab-case
- 描述性名称
- 不包含时间戳（只有日期）

**示例**:
- `2026-03-07-file-management`
- `2026-03-07-cleanup`
- `2026-03-05-gitnexus-assessment`

#### 3.2 分类目录

**固定名称** (不使用日期前缀):
- `strategy/` - 策略文档
- `architecture-process/` - 架构过程
- `assessments/` - 评估文档
- `implementation/` - 实施文档
- `completed/` - 已完成项目
- `adr/` - 架构决策记录
- `debt/` - 技术债务

### 4. 语言标识

**中文文档**: 使用 `-zh` 后缀

**示例**:
- `01-implementation-report.md` (英文)
- `01-implementation-report-zh.md` (中文)
- `00-proposal-zh.md` (中文)

## 📂 文档分类

### 1. Reports (reports/)

**用途**: 项目完成报告和实施总结

**特点**:
- 按日期和任务组织
- 每个任务有独立目录
- 包含 README.md 索引
- 文件按编号排序

**适用文档**:
- 项目实施报告
- 完成总结
- 阶段报告
- 通知公告

### 2. Plans (plans/)

**用途**: 计划文档和执行策略

**特点**:
- 扁平结构（无子目录）
- 按日期排序
- 面向未来的规划

**适用文档**:
- 项目计划
- 迁移计划
- 清理计划
- 实施策略

### 3. Archive (archive/)

**用途**: 历史文档和已废弃内容

**特点**:
- 按类型分类（strategy, architecture-process, assessments, implementation）
- 保留原始内容
- 不再活跃更新
- 用于历史参考

**适用文档**:
- 已废弃的策略
- 历史架构文档
- 过时的评估
- 已完成的实施

### 4. Governance (governance/)

**用途**: 治理文档和决策记录

**特点**:
- ADR 不可变（一旦接受）
- Debt 按优先级排序
- 持续更新

**适用文档**:
- 架构决策记录 (ADR)
- 技术债务跟踪
- 治理报告
- 标准和规范

## 🔍 文档查找

### 按日期查找

1. **最新文档**: 查看 `reports/` 目录
2. **历史文档**: 查看 `archive/` 目录
3. **按时间排序**: 目录和文件名都以日期开头，自然排序即可

### 按任务查找

1. **活跃项目**: `reports/YYYY-MM-DD-{task-name}/`
2. **历史项目**: `archive/implementation/YYYY-MM-DD-{project-name}/`
3. **已完成项目**: `archive/implementation/completed/YYYY-MM-DD-{project-name}/`

### 按类型查找

1. **报告**: `reports/` 或 `governance/reports/`
2. **计划**: `plans/`
3. **策略**: `archive/strategy/`
4. **架构**: `archive/architecture-process/`
5. **评估**: `archive/assessments/`
6. **实施**: `archive/implementation/`
7. **决策**: `governance/adr/`
8. **债务**: `governance/debt/`

### 按语言查找

1. **英文文档**: 标准 `.md` 扩展名
2. **中文文档**: `-zh.md` 后缀

## ✅ 添加新文档

### 1. 添加报告

```bash
# 1. 创建任务目录
mkdir -p docs/90-internal/reports/YYYY-MM-DD-{task-name}

# 2. 创建 README.md
cat > docs/90-internal/reports/YYYY-MM-DD-{task-name}/README.md << 'EOF'
---
Type: Index
Status: COMPLETE
Summary: {Task description}
Created: 'YYYY-MM-DD'
---
# {Task Name}
...
EOF

# 3. 添加报告文件
# 使用编号: 01-, 02-, 03-...
# 中文文档使用 -zh 后缀
```

### 2. 添加计划

```bash
# 直接在 plans/ 目录创建
cat > docs/90-internal/plans/YYYY-MM-DD-{plan-name}.md << 'EOF'
---
Type: Plan
Status: ACTIVE
Created: 'YYYY-MM-DD'
---
# {Plan Name}
...
EOF
```

### 3. 添加归档

```bash
# 选择合适的子目录
# strategy/, architecture-process/, assessments/, implementation/

# 创建文件
cat > docs/90-internal/archive/{category}/YYYY-MM-DD-{doc-name}.md << 'EOF'
---
Type: Archive
Status: ARCHIVED
Created: 'YYYY-MM-DD'
---
# {Document Name}
...
EOF
```

### 4. 添加 ADR

```bash
# 获取下一个 ADR 编号
NEXT_NUM=$(ls docs/90-internal/governance/adr/ADR-*.md 2>/dev/null | wc -l | xargs printf "%03d")

# 创建 ADR
cat > docs/90-internal/governance/adr/ADR-${NEXT_NUM}-{title}.md << 'EOF'
---
Type: ADR
Status: PROPOSED
Created: 'YYYY-MM-DD'
---
# ADR-{NNN}: {Title}

## Status
PROPOSED

## Context
...

## Decision
...

## Consequences
...
EOF
```

### 5. 添加技术债务

```bash
# 按优先级编号 (01=最高)
cat > docs/90-internal/governance/debt/{NN}-{topic}.md << 'EOF'
---
Type: Debt
Priority: {NN}
Status: OPEN
Created: 'YYYY-MM-DD'
---
# {Topic}

## Description
...

## Impact
...

## Resolution Plan
...
EOF
```

## 🚫 禁止事项

### 1. 命名禁止

❌ **禁止使用**:
- 连写日期: `20260307` (应该用 `2026-03-07`)
- 只有年月: `2026-03` (应该用 `2026-03-XX`)
- 只有年份: `2026` (应该用 `2026-XX-XX`)
- 时间戳: `20260307-143000` (只用日期，不用时间)
- 下划线: `2026_03_07` (应该用 `-`)
- 大写: `REPORT.md` (应该用 `report.md`)
- 空格: `my report.md` (应该用 `my-report.md`)

### 2. 结构禁止

❌ **禁止**:
- 在 `reports/` 下直接放文件（必须有任务目录）
- 在 `archive/` 下混合不同类型（使用子目录分类）
- 创建超过 3 层的嵌套目录
- 在同一目录混合英文和中文文件名（使用 `-zh` 后缀）

### 3. 内容禁止

❌ **禁止**:
- 重复内容（检查是否已存在）
- 临时文件（使用 `.runtime/` 或 `.gitignore`）
- 二进制文件（除非必要）
- 敏感信息（使用环境变量或配置）

## 📊 元数据规范

### 必需字段

所有文档必须包含 YAML front matter:

```yaml
---
Type: {Document Type}
Status: {Status}
Layer: {Layer}  # 可选
Summary: {One-line description}
Created: 'YYYY-MM-DD'
Updated: 'YYYY-MM-DD'  # 可选
Tags:  # 可选
  - tag1
  - tag2
---
```

### Type 类型

- `Index` - 索引文件
- `Report` - 报告
- `Plan` - 计划
- `Archive` - 归档
- `ADR` - 架构决策记录
- `Debt` - 技术债务
- `Guide` - 指南

### Status 状态

- `ACTIVE` - 活跃
- `COMPLETE` - 完成
- `ARCHIVED` - 已归档
- `PROPOSED` - 提议中
- `ACCEPTED` - 已接受
- `DEPRECATED` - 已废弃
- `OPEN` - 开放
- `RESOLVED` - 已解决

## 🔄 维护流程

### 1. 定期检查

**每周**:
- 检查新文档是否符合命名规范
- 更新 README.md 索引
- 清理临时文件

**每月**:
- 归档已完成项目
- 更新技术债务状态
- 审查 ADR 状态

### 2. 归档流程

**何时归档**:
- 项目完成超过 30 天
- 文档不再活跃更新
- 内容已被新文档替代

**如何归档**:
1. 移动到 `archive/` 相应子目录
2. 更新 Status 为 `ARCHIVED`
3. 在原位置添加重定向说明
4. 更新相关索引

### 3. 清理流程

**定期清理**:
```bash
# 查找重复文件
find docs/90-internal -type f -name "*.md" -exec md5 {} \; | sort | uniq -d

# 查找空目录
find docs/90-internal -type d -empty

# 查找不符合命名规范的文件
find docs/90-internal -type f -name "*.md" | grep -v -E "^docs/90-internal/(reports|plans|archive|governance)/"
```

## 📚 参考资料

### 相关文档

- `docs/90-internal/README.md` - 总索引
- `docs/90-internal/reports/README.md` - 报告索引
- `docs/90-internal/archive/README.md` - 归档索引
- `docs/90-internal/governance/README.md` - 治理索引

### 工具脚本

- `bin/devtools/validation/validate_file_structure.py` - 文件结构验证
- `bin/devtools/cleanup/cleanup_temp.py` - 临时文件清理

---

**维护者**: Architecture Team  
**最后更新**: 2026-03-07  
**版本**: 1.0.0
