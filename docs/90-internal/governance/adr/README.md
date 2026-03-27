---
Type: DomainNavigator
Layer: L3
Domain: docs/internal/governance/adr
Status: ACTIVE
Updated: 2026-03-27
Authority: docs/90-internal/AGENTS.md
Keywords: [adr, architecture-decision, governance, internal]
Summary: ADR directory navigator for internal architecture decisions and related RFCs.
---

# 📚 docs/90-internal/governance/adr/ — ADR Navigator

## 🗺️ 位置与职责

> `docs/90-internal/governance/adr/` 存放内部架构决策记录（ADR）与少量相关治理提案。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | ADR 总入口 | 首次进入 ADR 目录 |
| `ADR-*.md` | 架构决策记录 | 查阅或新增架构决策 |
| `ADR-020-coordination-lifeform-layers.md` | Coordination / Lifeform 分层决策 | 引入 vNext 正式语义层 |
| `ADR-021-hive-continuum-extension.md` | HIVE-CONTINUUM 扩展决策 | 命名 wave-2 seams 与治理边界 |
| `RFC-*.md` | 治理提案 / 兼容 RFC | 需要讨论治理路径时 |

## ✍️ 操作规范

- 已接受的 ADR 只允许通过新 ADR 标记废弃，不直接改写历史
- ADR 文件使用统一编号与 kebab-case 标题
- RFC 仅在确有治理提案语义时放入本目录，不替代 ADR

## 🔗 依赖关系

- 上级导航：`docs/90-internal/governance/README.md`
- 相关债务：`docs/90-internal/governance/debt/README.md`
- 相关报告：`docs/90-internal/governance/reports/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/governance/adr/README.md
```

## 📚 文档位置

- [ADR-001-layer-dependency-arrow.md](ADR-001-layer-dependency-arrow.md) — 早期层依赖箭头决策
- [ADR-006-bos-uri-protocol.md](ADR-006-bos-uri-protocol.md) — BOS-URI 协议
- [ADR-019-llm-rate-limit-retry.md](ADR-019-llm-rate-limit-retry.md) — LLM 限流重试策略
- [ADR-020-coordination-lifeform-layers.md](ADR-020-coordination-lifeform-layers.md) — Coordination / Sovereign Lifeform 正式分层
- [ADR-021-hive-continuum-extension.md](ADR-021-hive-continuum-extension.md) — HIVE-CONTINUUM 第二阶段扩展
- [RFC-001-unify-zcore-rfc-pipeline-path.md](RFC-001-unify-zcore-rfc-pipeline-path.md) — RFC 示例

## 🔄 如何更新本文件

- 新增 ADR/RFC 时更新路由表与文档位置
- 状态变更时保持索引与正文一致
- 每次修改后更新 `Updated:` 字段
