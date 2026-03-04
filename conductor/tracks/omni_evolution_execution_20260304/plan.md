# 实施计划 (Implementation Plan): SharedBrain B-OS 战略迭代与全域演进

## Phase 1: 物理层大扫除 (Physical Layer Cleanup)
- [ ] Task: 物理清理重复的功能域目录
    - [ ] 备份当前 `organs/`
    - [ ] 编写脚本自动合并 `D_` 到 `D-` 目录
    - [ ] 全局搜索并替换所有的 `D_` 引用为 `D-`
- [ ] Task: 建立单真值源基因组 (SSOT)
    - [ ] 删除 `nucleus/Z-Core/L0-Genome/` 下的冗余物理文件
    - [ ] 建立指向 `nucleus/Z-Spore/dna/` 的符号链接
- [ ] Task: Conductor - User Manual Verification 'Phase 1: 物理层大扫除' (Protocol in workflow.md)

## Phase 2: 核心功能补完 (Core Functionality Closure)
- [ ] Task: 实现 D-Execution 合并器 (Structural Merger)
    - [ ] 实现 `structural_merger.py` 处理代码冲突
    - [ ] 集成到 Symphony Protocol 的 `Polishing` 阶段
- [ ] Task: 实现角色状态持久化 (Role Persistence)
    - [ ] 开发 `SQLiteRoleRuntimeStateStorage`
    - [ ] 替换 `D-Memory` 中的内存实现，并添加崩溃恢复测试
- [ ] Task: Conductor - User Manual Verification 'Phase 2: 核心功能补完' (Protocol in workflow.md)

## Phase 3: 治理系统升级 (Governance System Upgrade)
- [ ] Task: 法律压缩与规则缓存
    - [ ] 将 90+ L2 法律重组为分层架构
    - [ ] 在 `URIRouter` 审计链中引入缓存机制
- [ ] Task: 物理 EU 映射实现
    - [ ] 在 `BaseMembrane` 中引入 psutil 或类似机制监控物理资源
    - [ ] 更新 `EnergyLedger` 以支持基于真实负载的 EU 扣除
- [ ] Task: Conductor - User Manual Verification 'Phase 3: 治理系统升级' (Protocol in workflow.md)

## Phase 4: 未来演进原型 (Future Evolution Prototype)
- [ ] Task: 分布式寻址原型验证
    - [ ] 设计分布式 `URIRouter` 技术方案
    - [ ] 实现简单的多节点心跳与路由发现原型
- [ ] Task: 自愈与进化闭环设计
    - [ ] 撰写自愈回路协议草案
- [ ] Task: Conductor - User Manual Verification 'Phase 4: 未来演进原型' (Protocol in workflow.md)