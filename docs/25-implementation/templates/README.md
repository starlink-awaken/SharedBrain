---
Type: DomainNavigator
Layer: L1
Domain: docs/implementation/templates
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/25-implementation/AGENTS.md
Keywords: [templates, implementation, docs, execution]
Summary: Template navigator for implementation documents and reusable project artifacts.
---

# 🧩 docs/25-implementation/templates/ — Implementation Templates

## 🗺️ 位置与职责

> `docs/25-implementation/templates/` 存放实施阶段可复用的文档模板。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 模板总入口 | 首次进入 templates 目录 |
| `project-readme-template.md` | 项目 README 模板 | 创建新项目说明 |
| `requirements-template.md` | 需求文档模板 | 编写需求规格 |
| `design-template.md` | 设计文档模板 | 编写设计说明 |
| `tasks-template.md` | 任务清单模板 | 编写任务分解 |
| `feature-spec-template/` | 功能规格模板 | 记录功能设计 |
| `bugfix-spec-template/` | 缺陷修复模板 | 记录缺陷修复 |
| `refactoring-spec-template/` | 重构模板 | 记录重构方案 |

## ✍️ 操作规范

- 模板文件只定义结构，不写项目事实
- 新模板应尽量与当前 docs 组织规范一致
- 使用模板时应删除不需要的占位章节

## 🔗 依赖关系

- 上级导航：`docs/25-implementation/README.md`
- 参考资料：`docs/50-reference/README.md`
- 策略入口：`docs/10-strategy/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/templates/README.md
```

## 📚 文档位置

- [project-readme-template.md](project-readme-template.md) — 项目 README 模板
- [requirements-template.md](requirements-template.md) — 需求文档模板
- [design-template.md](design-template.md) — 设计文档模板
- [tasks-template.md](tasks-template.md) — 任务清单模板

## 🔄 如何更新本文件

- 新增模板时更新路由表
- 模板结构变化时同步使用说明
- 每次修改后更新 `Updated:` 字段
