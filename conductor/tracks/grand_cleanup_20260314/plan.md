# Implementation Plan: 全域架构治理、Mock 清理与资产同步 (Grand Cleanup)

## Phase 1: 全域审计与负债识别 (P0) [checkpoint: 5ea51fc]
- [x] Task: 全量 Mock/TODO 扫描与识别
    - [x] 编写并运行 `bin/devtools/governance/scan_debts.py`。
    - [x] 导出 `DEBT_AUDIT_LIST.md`，识别出 320 处实现层负债。
- [x] Task: 近期音轨回归 Review
    - [x] 针对 `Global Stability Cleanup` 和 `Omni-Evolution` 的代码进行二次对齐检查。
    - [x] 识别出 SelfHealer、EvolutionForge 和 P2P Sync 中的残留 Mock。
- [x] Task: Conductor - User Manual Verification 'Phase 1: 审计与识别' (Protocol in workflow.md)

## Phase 2: Mock 真实化与逻辑加固 (P1) [checkpoint: f76a7f0]
- [x] Task: LLM 诊断与策略真实化 4250195
    - [x] 替换 `SelfHealer` 中的 Mock 策略生成为真实的 `D-Execution` LLM 调用。
    - [x] 替换 `EvolutionForge` 中的模拟逻辑（实装 LLM-ROI 评分）。
    - [x] 修正了 `llm_provider` 在 `D-Execution` 中的 Mock 实现。
- [x] Task: 确定性逻辑加固 f76a7f0
    - [x] 升级 `swarm.py` 移除模拟执行休眠。
    - [x] 升级 `peer_discovery.py` 将模拟 ping 替换为真 DHT RPC 调用。
    - [x] 联动 `DHTNode` 与 `D-Memory` 实现真实 Facts 同步。
- [x] Task: 债务正式追踪 f76a7f0
    - [x] 建立 `TECHNICAL_DEBT.md` 并录入 4 项长期追踪债务。
- [x] Task: Conductor - User Manual Verification 'Phase 2: Mock 真实化' (Protocol in workflow.md)

## Phase 3: 资产与文档全量同步 (P1)
- [ ] Task: NKS 事实同步 (Crystallization)
    - [ ] 将 P2P、CRDT 及自愈闭环的相关事实写入 NKS 数据库。
- [ ] Task: 全量类型存根 (.pyi) 再生
    - [ ] 运行 `stubgen` 更新所有 D-* 和 Z-* 域的类型描述。
- [ ] Task: 全量文档传播更新
    - [ ] 扫描并更新所有 `AGENTS.md`，确保与最新导入路径及功能一致。
- [ ] Task: Conductor - User Manual Verification 'Phase 3: 资产同步' (Protocol in workflow.md)

## Phase 4: 质量回归与合规收官 (P2)
- [ ] Task: Metadata Audit 最终清零
    - [ ] 运行 `bin/metadata_audit.py`，修复剩余的所有跨域导入或 frontmatter 错误。
- [ ] Task: 核心测试集全量回归
    - [ ] 执行 `nucleus/` 和核心器官的所有单元测试。
- [ ] Task: Conductor - User Manual Verification 'Phase 4: 治理收官' (Protocol in workflow.md)
