---
Type: ModuleNavigator
Layer: L0
Domain: nucleus
Module: Z-Gateway
Status: ACTIVE
Updated: 2026-04-30
Authority: 2
Compiled-From: []
Keywords: [gateway, federation, p2p, federation-protocol, l0-interfaces]
---

# 🌐 Z-Gateway — 联邦/网关协议接口 (L0)

## ⚡ 快查

- 联邦协议接口 → `interfaces/federation_protocol.py`

## 🗺️ 位置与职责

> `nucleus/Z-Gateway/` 是 SharedBrain B-OS 的 **L0 联邦/网关契约层**——只声明节点间联邦通信、P2P 握手与跨节点能力路由的基础协议接口。具体实现（reputation ledger、p2p discovery、MCP server、extension market 等）位于 `organs/D-Gateway/`。
>
> **零容忍**：本层禁止 reverse import organ；接口签名变更 = 公开协议变更，需向后兼容或 RFC。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `interfaces/federation_protocol.py` | 联邦协议契约 | P2P / 节点间协议变更 |

## ✍️ 操作规范

- L0 纪律：只 `import` 标准库 / Z-Spore；不可 `from organs...` 或 `from nucleus.Z_Microkernel...`
- 联邦协议是公开 API → 改动需保持版本协商空间
- 实现层 (`organs/D-Gateway/`) 必须依赖本接口

## 🔗 依赖关系

- **依赖于**：标准库；Z-Spore 抽象（如 needed）
- **被依赖于**：`organs/D-Gateway/`（联邦运行时）、跨节点 RPC
- **对外接口**：`from nucleus.Z_Gateway.interfaces import FederationProtocol`

## ✅ 验证与测试

```bash
# 层隔离校验
python3 bin/validate_layer_isolation.py

# 完整套
.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

## 📚 文档位置

- L0 上层导航：`nucleus/AGENTS.md`
- 实现层：`organs/D_Gateway/AGENTS.md`

## 🔄 如何更新本文件

- 新增联邦/网关接口 → 路由表追加
- 修改后跑：`python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/Z-Gateway/AGENTS.md`
