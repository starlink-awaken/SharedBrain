---
Type: DomainNavigator
Layer: L2
Domain: docs/implementation/active/20260303-role-worker-enhancement
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/25-implementation/active/README.md
Keywords: [implementation, roles, workers, collaboration]
Summary: Navigator for the role-worker enhancement implementation project.
---

# 🔧 docs/25-implementation/active/20260303-role-worker-enhancement/ — Role-Worker Enhancement

## 🗺️ 位置与职责

> 该项目记录 role-worker 协作增强的设计、评审与执行入口。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 项目总入口 | 首次进入项目 |
| `design/` | 设计文档 | 查看方案细节 |
| `phase-1-2-design.md` | Phase 1-2 总设计 | 查看主线设计 |
| `tasks.md` | 任务清单 | 查看执行项 |
| `technical-spec.md` | 技术规格 | 查看接口与实现约束 |
| `reviews.md` | 评审记录 | 查看 review 结论 |

## ✍️ 操作规范

- 设计、评审、任务清单分开维护
- 进入实现前先确认技术规格是否完整
- 完成后移入内部归档

## 🔗 依赖关系

- 上级导航：`docs/25-implementation/active/README.md`
- 架构依据：`docs/20-architecture/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/active/20260303-role-worker-enhancement/README.md
```

## 📚 文档位置

- [design/](design/)
- [phase-1-2-design.md](phase-1-2-design.md)
- [tasks.md](tasks.md)
- [technical-spec.md](technical-spec.md)
- [reviews.md](reviews.md)

## 🔄 如何更新本文件

- 新增设计或任务文档时更新路由表
- 评审结论变化时同步技术规格
- 每次修改后更新 `Updated:` 字段
