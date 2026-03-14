# Implementation Plan: SharedBrain Swarm & Growth — Matrix, Shield & Circuit

## Phase 1: 联邦智能矩阵实装 (P0) [checkpoint: matrix-synced]
- [x] Task: 升级 FactGraph 联邦查询
    - [x] 设计异步并行查询调度器 (Parallel Query Scheduler)。
    - [x] 对接 DHT `FIND_VALUE` / `QUERY_FACTS` 进行跨节点知识检索。
- [x] Task: 知识流式合并 (Streaming Integration)
    - [x] 实装结果去重与 CRDT 合并逻辑。
- [x] Task: Conductor - User Manual Verification 'Phase 1: 群体意识' (Protocol in workflow.md)

## Phase 2: 主权盾牌意图审计 (P1) [checkpoint: shield-audited]
- [x] Task: 意图漂移检测器 (Drift Detector)
    - [x] 在 `D-Immunity` 编写 `IntentAuditor` 类。
    - [x] 编写语义审计 Prompt，对比 Intent 与 Action Ledger。
- [x] Task: 惩罚与熔断联动
    - [x] 联动 `BaseMembrane` 的 Circuit Breaker 实现进程级阻断。
- [x] Task: Conductor - User Manual Verification 'Phase 2: 主权防御' (Protocol in workflow.md)

## Phase 3: 神经生长回路 (P1)
- [~] Task: 演化需求提取
    - [ ] 扩展 `EvolutionForge`，分析 `failures.db` 识别缺失能力。

- [ ] Task: 自动化工具工场 (Tool Factory)
    - [ ] 联动 `D-Logos` 调用 LLM 生成 Python 工具代码。
    - [ ] 实现代码沙箱校验与热加载机制。
- [ ] Task: Conductor - User Manual Verification 'Phase 3: 功能生长' (Protocol in workflow.md)

## Phase 4: 全局稳定性与演化测试 (P2)
- [ ] Task: 模拟“饥饿”与“生长”压力测试
- [ ] Task: 更新架构事实 NKS
- [ ] Task: Conductor - User Manual Verification 'Phase 4: 最终交付' (Protocol in workflow.md)
