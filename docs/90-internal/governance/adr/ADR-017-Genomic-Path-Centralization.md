# ADR-017: 全域路径中心化与拓扑归一化 (Genomic Path Centralization)

## 1. Context
SharedBrain B-OS 在 Epoch Zeta 之前存在大量早期编号路径（如 `05-Memory`, `06-Excrete`）以及在内核目录中混杂动态数据的违规行为。这种拓扑结构不仅破坏了系统的可移植性，还导致了寻址逻辑的碎片化。

## 2. Decision
授权 `PathResolver` 作为全域路径寻址的唯一、中心化权威。将所有动态数据（.db, .json, logs）强制剥离出代码目录，统一收敛至 `data/` 和 `config/` 空间。

## 3. Implementation
- 升级 `L0-Genome/path_resolver.py`，注入全域解析协议。
- 物理移除根目录及内核下的 Legacy 目录。
- 重构全量核心组件，终结硬编码寻址。

## 4. Consequence
- **Positive**: 实现了 100% 的动静分离，大幅提升了系统的可观测性与部署灵活性。
- **Neutral**: 核心测试用例需同步更新寻址逻辑。
- **Constraint**: 任何新增加的路径必须通过 `PathResolver` 注册，严禁直接使用相对路径字符串。

---
**Status**: APPROVED by @Prime (via user steering)
**RFC-ID**: RFC-017
