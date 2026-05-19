---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# 项目根目录整理报告

## 执行时间
2026-04-04

## 整理内容

### 1. 文档分类整理

#### 核心文档 (保留在根目录)
| 文件 | 说明 |
|------|------|
| README.md | 项目主文档 |
| AGENTS.md | Agent 使用指南 |
| docs/archive/root_cleanup_20260428/AGENTS-USAGE.md | Agent 使用详细说明 |
| ARCHITECTURE.md | 架构文档 |
| docs/archive/root_cleanup_20260428/SOUL.md | 系统核心设计理念 |
| CHANGELOG.md | 变更日志 |
| CONTRIBUTING.md | 贡献指南 |
| SECURITY.md | 安全政策 |
| CODE_OF_CONDUCT.md | 行为准则 |
| SUPPORT.md | 支持信息 |
| QUICKSTART.md | 快速入门 |
| TECHNICAL_DEBT.md | 技术债务追踪 |
| LICENSE | 许可证文件 |

#### 分析报告 (移动到 `analysis/`)

**analysis/reviews/** - 场景评审报告
- SCENE_REVIEW_01_02.md
- SCENE_REVIEW_03_04.md
- SCENE_REVIEW_05_06.md
- SCENE_REVIEW_07_10.md
- SCENE_REVIEW_11_13.md

**analysis/plans/** - 优化计划
- CRITICAL_FIXES_ROADMAP.md
- SCENE_03_04_OPTIMIZATION_PLAN.md
- SCENE_05_06_OPTIMIZATION_PLAN.md
- SCENE_07_10_OPTIMIZATION_PLAN.md
- SCENE_11_13_OPTIMIZATION_PLAN.md

**analysis/audits/** - 审计报告
- GEEK_AUDIT_SUMMARY.md
- TECHNICAL_AUDIT_REPORT.md

**analysis/deliverables/** - 交付物
- COMPREHENSIVE_ALL_SCENES_REVIEW.md
- ALL_SCENES_REVIEW_REFLECTION.md
- DOCUMENTATION_ANALYSIS_REPORT.md
- DOCUMENTATION_CHECKLIST.md
- DOCUMENTATION_COMPLETE.md
- DOCUMENTATION_OPTIMIZATION_REPORT.md
- docs/archive/root_cleanup_20260428/FEATURES_OVERVIEW.md
- docs/archive/root_cleanup_20260428/PRODUCT_ARCHITECTURE.md
- ITERATION_OPTIMIZATION_REPORT.md
- REFLECTION_ITERATION.md
- SCENE_07_10_COMPLETION_REPORT.md
- SCENE_11_13_COMPLETION_REPORT.md

**analysis/milestones/** - 里程碑文档
- M6_PROGRESS.md
- M6_RELEASE_NOTES.md

### 2. 临时文件清理

#### 已删除文件
| 文件类型 | 数量 | 说明 |
|----------|------|------|
| .session_*.json | 56 | 临时 session 文件 |
| report.*.json | 1 | 诊断报告文件 |
| registry.db | 1 | 空数据库文件 |

#### 已备份文件
| 文件 | 备份位置 |
|------|----------|
| messages.db | data/messages.db.backup.20260404 |

### 3. 配置文件 (保留在根目录)

| 文件 | 说明 |
|------|------|
| pyproject.toml | Python 项目配置 |
| requirements.txt | 依赖列表 |
| requirements-dev.txt | 开发依赖 |
| Makefile | 构建脚本 |
| docker-compose.yml | Docker 编排 |
| Dockerfile.multiprocess | Docker 镜像 |
| mkdocs.yml | 文档站点配置 |
| version.json | 版本信息 |
| start_worker.py | 启动脚本 |

### 4. 隐藏配置文件 (保留)

| 文件 | 说明 |
|------|------|
| .env / .env.example | 环境变量配置 |
| .gitignore | Git 忽略规则 |
| .gitattributes | Git 属性配置 |
| .pre-commit-config.yaml | 预提交钩子 |
| .governance-config.yaml | 治理配置 |
| .editorconfig | 编辑器配置 |
| .dockerignore | Docker 忽略规则 |

## 目录结构

```
SharedBrain/
├── README.md                 # 项目主文档
├── AGENTS.md                 # Agent 指南
├── ARCHITECTURE.md           # 架构文档
├── docs/archive/root_cleanup_20260428/SOUL.md                   # 核心理念
├── CHANGELOG.md              # 变更日志
├── ...                       # 其他核心文档
│
├── analysis/                 # 分析报告目录
│   ├── audits/              # 审计报告
│   ├── deliverables/        # 交付物
│   ├── milestones/          # 里程碑
│   ├── plans/               # 计划文档
│   └── review reports       # 评审报告（含原 root review reports）
│
├── data/                     # 数据目录
├── docs/                     # 文档站点
├── nucleus/                  # 核心内核
├── organs/                   # 业务器官
├── tests/                    # 测试代码
├── bin/                      # 工具脚本
├── config/                   # 配置文件
├── docs/archive/legacy_20260428/demos/                    # 演示代码
├── docs/deployment/               # 部署配置
└── ...                       # 其他标准目录
```

## 整理统计

| 类别 | 操作 | 数量 |
|------|------|------|
| 文档分类 | 移动 | 21 个文件 |
| 临时文件 | 删除 | 58 个文件 |
| 数据文件 | 备份 | 1 个文件 |
| 目录创建 | 新建 | 4 个子目录 |

## 改进效果

### 整理前
- 根目录有 30+ 个文档文件
- 56 个临时 session 文件
- 文档类型混杂，难以查找

### 整理后
- 根目录保留 13 个核心文档
- 临时文件全部清理
- 报告文档按类型分类存放
- 结构清晰，易于维护

## 后续建议

1. **定期清理**: 建议每周清理 `.session_*.json` 临时文件
2. **文档归档**: 已完成的里程碑文档可定期归档到 `analysis/archive/`
3. **备份策略**: `data/` 目录中的重要数据库应定期备份
4. **Git 忽略**: 考虑将 `.session_*.json` 添加到 `.gitignore`

---

**整理完成时间**: 2026-04-04  
**执行者**: AI Assistant  
**状态**: ✅ 完成
