# SharedBrain 根目录清理计划

**执行时间**: 2026-03-23 23:30
**目标**: 整理根目录，清理临时文件，移动文档到合适位置

---

## 📊 问题分析

### 需要删除的文件（应在gitignore中）

| 文件 | 大小 | 原因 |
|------|------|------|
| `coverage.json` | 9.3MB | ⚠️ 覆盖率报告，在gitignore中 |
| `messages.db` | 20KB | ⚠️ 运行时数据库，*.db在gitignore中 |
| `registry.db` | 29KB | ⚠️ 运行时数据库，*.db在gitignore中 |

**总计浪费**: ~9.35MB

### 需要移动的目录/文件

| 原位置 | 类型 | 建议目标位置 |
|--------|------|--------------|
| `analysis/` | 分析报告 | → `MEMORY/WORK/analysis/` |
| `Plans/` | 计划文件 | → `MEMORY/WORK/plans/` |
| `task_plan.md` | 任务计划 | → `MEMORY/WORK/task_plan.md` |
| `validation_issues.md` | 验证报告 | → `MEMORY/WORK/validation_issues.md` |
| `findings.md` | 发现报告 | → `MEMORY/WORK/findings.md` |
| `conductor/` | 产品文档 | → `docs/conductor/` |

---

## 🎯 清理方案

### 方案A: 激进清理（推荐）

```bash
# 1. 删除应该在gitignore中的文件
rm coverage.json messages.db registry.db

# 2. 移动分析报告到MEMORY/WORK
mkdir -p MEMORY/WORK/analysis
mv analysis/* MEMORY/WORK/analysis/
rmdir analysis

# 3. 移动计划文件到MEMORY/WORK
mkdir -p MEMORY/WORK/plans
mv Plans/* MEMORY/WORK/plans/
rmdir Plans

# 4. 移动根目录报告文件到MEMORY/WORK
mv task_plan.md validation_issues.md findings.md MEMORY/WORK/

# 5. 移动产品文档到docs
mkdir -p docs/conductor
mv conductor/* docs/conductor/
rmdir conductor

# 6. 清理日志目录（可选）
rm -rf logs/*
touch logs/.gitkeep
```

### 方案B: 保守清理（保留备份）

```bash
# 创建备份目录
mkdir -p .cleanup_backup/$(date +%Y%m%d)

# 备份而不是删除
mv coverage.json .cleanup_backup/$(date +%Y%m%d)/
mv messages.db .cleanup_backup/$(date +%Y%m%d)/
mv registry.db .cleanup_backup/$(date +%Y%m%d)/

# 其他步骤同方案A...
```

---

## ✅ 执行后的目录结构

### 清理前的根目录
```
SharedBrain/
├── analysis/           # ❌ 应该在MEMORY/WORK/
├── Plans/              # ❌ 应该在MEMORY/WORK/
├── conductor/          # ❌ 应该在docs/
├── coverage.json       # ❌ 9.3MB，应该被gitignore
├── messages.db         # ❌ 应该被gitignore
├── registry.db         # ❌ 应该被gitignore
├── task_plan.md        # ❌ 应该在MEMORY/WORK/
├── validation_issues.md # ❌ 应该在MEMORY/WORK/
├── findings.md         # ❌ 应该在MEMORY/WORK/
└── ...
```

### 清理后的根目录
```
SharedBrain/
├── bin/                # ✅ CLI工具
├── nucleus/            # ✅ 核心层
├── organs/             # ✅ 器官层
├── tests/              # ✅ 测试
├── docs/               # ✅ 文档
│   └── conductor/      # ✅ 产品文档
├── MEMORY/             # ✅ 记忆
│   └── WORK/           # ✅ 工作记录
│       ├── analysis/   # ✅ 分析报告
│       ├── plans/      # ✅ 计划文件
│       └── *.md       # ✅ 各种报告
├── config/             # ✅ 配置
├── scripts/            # ✅ 脚本
├── requirements/       # ✅ 依赖
├── logs/               # ✅ 日志（空）
└── ...
```

---

## 📋 清理清单

### 删除（3项）
- [ ] coverage.json (9.3MB)
- [ ] messages.db
- [ ] registry.db

### 移动（6项）
- [ ] analysis/ → MEMORY/WORK/analysis/
- [ ] Plans/ → MEMORY/WORK/plans/
- [ ] task_plan.md → MEMORY/WORK/
- [ ] validation_issues.md → MEMORY/WORK/
- [ ] findings.md → MEMORY/WORK/
- [ ] conductor/ → docs/conductor/

### 可选清理
- [ ] 清空logs/目录
- [ ] 清理__pycache__
- [ ] 清理.pytest_cache

---

## 🔍 验证步骤

清理后验证：

```bash
# 1. 确认文件已删除
ls coverage.json messages.db registry.db
# 应该返回: No such file or directory

# 2. 确认目录已移动
ls analysis Plans conductor
# 应该返回: No such file or directory

# 3. 确认文件在新位置
ls MEMORY/WORK/analysis/
ls MEMORY/WORK/plans/
ls docs/conductor/

# 4. 检查git状态
git status
# 应该只显示真正的代码变更，不包含临时文件
```

---

## ⚠️ 注意事项

1. **coverage.json (9.3MB)** - 这是测试覆盖率报告，可以随时重新生成
2. **messages.db, registry.db** - 运行时数据库，会在下次运行时重新生成
3. **analysis/, Plans/** - 这些是工作文档，应该在MEMORY/WORK/中
4. **备份建议** - 执行前可以先commit当前状态

---

**建议方案**: 方案A（激进清理）
**预计节省空间**: ~9.35MB
**预计整理文件**: 6个目录/文件
