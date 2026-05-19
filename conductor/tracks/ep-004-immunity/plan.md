---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# 实施计划: TRK-004-IMM — 免疫硬化与资源熔断

## 1. 感知：全链路异常识别 (Sense) [checkpoint: 20febff]
- [x] 在 `D_Immunity` 中实现 `TraceAnalyzer` 类。 bfac25c
- [x] 订阅 `ExecutionCoordinator` 的执行流日志。 b667fc2
- [x] 定义“代谢风暴 (Metabolic Storm)”检测启发式规则。 e9622d8

## 2. 建模：熔断协议 (Scaffolding) [checkpoint: 87b8102]
- [x] 起草 `RFC-2026-004-Resource-Quarantine.md`。 45e4804
- [x] 定义 `BOS-Immunity-Shield` 响应头。 5c30cf0

## 3. 实现：护栏实装 (Implementation) [checkpoint: 602c8a6]
- [x] **递归护栏**：在 `ExecutionCoordinator` 中实现 `X-BOS-Depth` 检测。 c4f4b4f
- [x] **动态熔断**：实现 `ImmunityGuard` 的 `quarantine_trace(trace_id)` 方法。 7483ad8
- [x] **拦截器更新**：增强 `BaseMembrane._constraint_check`，检查当前 Trace 是否处于隔离状态。 4f1f7fc

## 4. 验证与审计 (Validate) [checkpoint: b3233f2]
- [x] 编写攻击脚本模拟“递归炸弹”。 92ac8bf
- [x] 验证系统是否能在 1 秒内自动切断异常 Trace。 92ac8bf

## 5. 进化与沉淀 (Evolve)
- [x] 将“自动隔离”机制沉淀为 `ImmunityArchetype`。 c1a38c9
- [x] 在 `bin/bos pulse` 中增加“隔离状态”标识。 8faf90a
