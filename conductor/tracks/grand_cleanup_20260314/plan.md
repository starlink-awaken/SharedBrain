# Implementation Plan: 全域架构治理、Mock 清理与资产同步 (Grand Cleanup)

## Phase 1: 全域审计与负债识别 (P0)
- [ ] Task: 全量 Mock/TODO 扫描与识别
    - [ ] 编写扫描脚本，定位所有包含 "mock"、"TODO"、"fake" 的代码。
    - [ ] 导出审计清单，分类为“待真实化”或“待记录负债”。
- [ ] Task: 近期音轨回归 Review
    - [ ] 针对 `Global Stability Cleanup` 和 `Omni-Evolution` 的代码进行二次对齐检查。
- [ ] Task: Conductor - User Manual Verification 'Phase 1: 审计与识别' (Protocol in workflow.md)

## Phase 2: Mock 真实化与逻辑加固 (P1)
- [ ] Task: LLM 诊断与策略真实化
    - [ ] 替换 `SelfHealer` 中的 Mock 策略生成为真实的 `D-Execution` LLM 调用。
    - [ ] 替换 `EvolutionForge` 中的模拟逻辑。
- [ ] Task: 确定性逻辑加固
    - [ ] 将临时 Stub 函数改为符合架构预期的确定性实现。
- [ ] Task: 债务正式追踪
    - [ ] 更新 `TECHNICAL_DEBT.md`，录入无法立即修复的问题。
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Mock 真实化' (Protocol in workflow.md)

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
