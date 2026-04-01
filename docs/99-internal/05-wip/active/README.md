---
Type: DomainNavigator
Layer: L2
Domain: docs/implementation/active/20260302-role-worker-decoupling
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/25-implementation/active/README.md
Keywords: [implementation, roles, workers, decoupling]
Summary: Navigator for the role-worker decoupling implementation project.
---

# 👥 docs/25-implementation/active/20260302-role-worker-decoupling/ — Role-Worker Decoupling

## 🗺️ 位置与职责

> 该项目记录角色身份与 worker 执行体解耦的实施路径、阶段设计与技术规格。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 项目总入口 | 首次进入项目 |
| `phase-1-foundation/` | Phase 1 基础设施 | 开始基础实施 |
| `phase-2-mapping/` | Phase 2 映射 | 角色-Worker 映射 |
| `phase-3-memory/` | Phase 3 记忆 | 记忆系统集成 |
| `phase-4-security/` | Phase 4 安全 | 权限与安全 |
| `phase-5-interaction/` | Phase 5 交互 | 角色交互协议 |
| `phase-6-migration/` | Phase 6 迁移 | 迁移与优化 |
| `technical-specs/` | 技术规格 | 数据模型 / API / 性能 |
| `summary.md` | 项目总结 | 查看完成概览 |

## ✍️ 操作规范

- 每个 phase 保持独立，不混写任务与设计
- 技术规格优先服务于当前 phase
- 结束后将项目迁移到内部归档

## 🔗 依赖关系

- 上级导航：`docs/25-implementation/active/README.md`
- 架构依据：`docs/20-architecture/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/active/20260302-role-worker-decoupling/README.md
```

## 📚 文档位置

- [phase-1-foundation/](phase-1-foundation/)
- [phase-2-mapping/](phase-2-mapping/)
- [phase-3-memory/](phase-3-memory/)
- [phase-4-security/](phase-4-security/)
- [phase-5-interaction/](phase-5-interaction/)
- [phase-6-migration/](phase-6-migration/)

## 🔄 如何更新本文件

- 新增 phase 或技术规格时更新路由表
- 项目完成时同步项目汇总与上级索引
- 每次修改后更新 `Updated:` 字段
