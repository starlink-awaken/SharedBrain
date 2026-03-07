---
Type: Gene
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L0
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for README.md'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---

# 🤖 Workers Archetype Library
## 0. 形式化摘要 ≝

```logic
Archetype ≡ Template + Parameters + Instantiation
Interface ≡ Input + Output + State
Authority ≡ Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
```



## 1. 定义
本目录存放 B-OS 全量智能体（Worker）的静态逻辑蓝图。每一个 `.yaml` 定义了一类 Worker 的人格、能力集与接入协议。

## 2. 分类
- `cli_agents.yaml`: 封装命令行交互能力的 Agent（如 Claude-Code, Kiro-CLI）。
- `ide_agents.yaml`: 深度集成在编辑器内的 Agent（如 Trae, Cursor）。
- `terminal_agents.yaml`: 负责终端环境治理与执行的 Agent（如 OpenCode）。
- `plugin_agents.yaml`: 作为工具插件挂载的轻量级 Agent。
