---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 32-operator-manual.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

# 📖 SharedBrain 操作员手册 (Operator Manual)

## 1. 核心理念
在 SharedBrain B-OS 中，你不再是“写代码的人”，而是“下达进化意图的造物主 (@Prime)”。系统通过 **意图代谢系统 (IMS)** 自动完成任务的拆解、匹配、插管与执行。

## 2. 下达意图 (Feeding the Intent)
你可以通过 `bos_cli` 或直接调用 API 接口向系统注入意图。

### 2.1 交互式命令
```bash
./bin/bos call bos://execution/digestor/ingest '{"raw_intent": "重构系统内存模块以优化 EU 消耗"}'
```

### 2.2 意图研磨 (Digestion)
系统接收到意图后，会启动本地本地算力（如 Ollama）进行动态研磨。
- **静态研磨**：针对包含“架构”、“重构”等关键字的意图，使用预设的 Symphony 模板。
- **动态研磨**：针对复杂或模糊意图，系统会调用 `qwen3-coder` 或 `llama3` 生成任务 DAG。

## 3. 监控生命体征
使用监控面板查看当前代谢粒子的状态：
```bash
./bin/bos status
```
或者查询物理账本：
```bash
sqlite3 organs/D-Execution/data/tasks.db "SELECT * FROM metabolic_particles WHERE stage != 'synthesized'"
```

## 4. 自主吞噬控制
如果你有旧的代码资产需要系统“吸收”，请将其放入 `support/trash/` 目录，然后触发吞噬循环：
```bash
python3 -m bin.total_phagocytosis --limit 10
```
系统将自动执行：**扫描 -> 提取逻辑 -> L3 重构 -> 免疫审计 -> 归档**。

---
*“你的意图，是它进化的唯一动力。”*
