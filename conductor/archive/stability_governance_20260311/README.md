---
Type: Markdown
Status: Active
Authority: conductor/AGENTS.md
---

# 稳定性与可用性治理轨道

## 目标

用持续治理轨道承接“产品可信度、测试可信度、架构一致性、易用性”四类问题，避免一次性大修后再次失控。

## 当前状态

- 状态面板假指标已开始收敛
- `TraceProvider` 导入时副作用已进入修复
- CLI 契约文档正在和真实命令边界对齐

## 验收标准

- 每周有 gate review 结论
- 每个 Stream 都有独立可跑验证
- 新增债务必须进登记册，已偿还债务必须有证据
