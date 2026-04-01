---
Type: DomainNavigator
Layer: L2
Domain: docs/architecture/rfcs
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/20-architecture/AGENTS.md
Keywords: [rfc, architecture, proposal, governance]
Summary: RFC navigator for architecture proposals and cross-cutting change requests.
---

# 🧾 docs/20-architecture/rfcs/ — RFC Navigator

## 🗺️ 位置与职责

> `docs/20-architecture/rfcs/` 存放需要讨论、审查或推进的架构 RFC 提案。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | RFC 总入口 | 首次进入 rfcs 目录 |
| `RFC-003-Universal-Storage-DAL.md` | Universal Storage DAL | 通用存储数据访问层提案 |

## ✍️ 操作规范

- RFC 属于提案层，不等于已生效规范
- 进入实施前应明确映射到协议或代码契约
- 保持 RFC 与当前架构状态的边界清晰

## 🔗 依赖关系

- 上级导航：`docs/20-architecture/README.md`
- 协议入口：`docs/20-architecture/protocols/README.md`
- 内部治理：`docs/90-internal/governance/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/rfcs/README.md
```

## 📚 文档位置

- [RFC-003-Universal-Storage-DAL.md](RFC-003-Universal-Storage-DAL.md) — Universal Storage DAL

## 🔄 如何更新本文件

- 新增 RFC 时更新路由表
- RFC 状态变化时同步索引与正文
- 每次修改后更新 `Updated:` 字段
