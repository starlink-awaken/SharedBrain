# Implementation Plan: SharedBrain Phase Delta — Performance, P2P & Evolution

## Phase 1: 性能深度治理 (P0)
- [ ] **Task: /api/huge 性能手术**
    - [ ] 编写性能压测用例，复现 999999ms 延迟。
    - [ ] 分析 SQL 查询计划，识别索引缺失或大表全扫描问题。
    - [ ] 优化查询逻辑并应用索引。
- [ ] **Task: 关键路径 (Critical Path) 提速**
    - [ ] 引入异步处理机制，解耦耗时同步调用。
- [ ] **Task: Conductor - User Manual Verification 'Phase 1: 性能提速' (Protocol in workflow.md)**

## Phase 2: Kademlia P2P 协议实装 (P1)
- [ ] **Task: 核心 DHT 逻辑实现**
    - [ ] 在 `organs/D-Gateway/organs/` 下实现 `dht_node.py`。
    - [ ] 实现 Ping, Store, Find_Node, Find_Value 四大 RPC。
- [ ] **Task: 节点生命周期管理**
    - [ ] 实装 Bootstrapping 逻辑，支持新节点加入。
- [ ] **Task: Conductor - User Manual Verification 'Phase 2: P2P 发现' (Protocol in workflow.md)**

## Phase 3: 自愈闭环打通 (P1)
- [ ] **Task: MetricsOracle 联动触发器**
    - [ ] 实现 `HealthThresholdTrigger` 监听健康分变化。
- [ ] **Task: D-Genesis 策略生成**
    - [ ] 基于健康分下降的原因（如延迟高、错误多）生成修复指令。
- [ ] **Task: D-Logos 自动执行**
    - [ ] 对接 `AutoFixEngine` 执行元数据或配置修复。
- [ ] **Task: Conductor - User Manual Verification 'Phase 3: 演化闭环' (Protocol in workflow.md)**

## Phase 4: 集群稳定性测试与归档 (P2)
- [ ] **Task: 多节点联合压力测试**
- [ ] **Task: 更新架构文档 ARCHITECTURAL_AUDIT**
- [ ] **Task: Conductor - User Manual Verification 'Phase 4: 最终交付' (Protocol in workflow.md)**
