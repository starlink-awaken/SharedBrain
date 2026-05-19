---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: 全域架构治理、Mock 清理与资产同步 (Grand Cleanup)

## 1. Overview
本音轨是对 SharedBrain 近期飞速演化后的“回头看”行动。我们将对全域代码进行深度扫描，彻底清除残留的 Mock 逻辑，加固不稳定的架构连接点，并强制同步所有文档与类型资产，确保系统状态、代码实现与文档描述三位一体。

## 2. Functional Requirements
### 2.1 全域深度 Review (Full System Audit)
- **REV-01**: 扫描 `nucleus/` 和 `organs/` 下的所有 Python 模块，提取包含 "mock"、"TODO"、"stub" 或模拟逻辑的代码块。
- **REV-02**: 针对近期完成的 `Global Stability Cleanup` 和 `Omni-Evolution` 音轨进行回归 Review，确保无遗留负债。

### 2.2 Mock 清理与真实化 (Mock Remediation)
- **MOCK-01**: **LLM 真实接入**：将 `SelfHealer` 和 `EvolutionForge` 中模拟策略生成的 Mock 逻辑替换为真实的 `D_Execution` 接口调用。
- **MOCK-02**: **逻辑加固**：对于非 AI 类的模拟逻辑，改用高保真的确定性实现。
- **MOCK-03**: **债务追踪**：对于暂时无法真实化的部分，统一录入 `TECHNICAL_DEBT.md` 进行正式追踪。

### 2.3 资产与文档扩散同步 (Asset & Doc Sync)
- **SYNC-01**: **NKS 知识图谱同步**：将本次治理及近期演化的事实 (Facts) 强制 crystallization 到 NKS。
- **SYNC-02**: **类型存根同步**：全量重新生成 `.pyi` 文件，确保跨域导入的 IDE 感知 100% 正确。
- **SYNC-03**: **文档传播更新**：根据最新的架构变动（如 P2P、自愈闭环），同步更新全量 `AGENTS.md` 和核心文档。

### 2.4 质量治理 (Quality Governance)
- **QUAL-01**: 修复所有 `metadata_audit.py` 报告的潜在违规（包括新引入的跨域导入）。
- **QUAL-02**: 执行全量核心测试集的 Batch Verification。

## 3. Acceptance Criteria
- [ ] 系统中不存在未标记、未追踪的模拟逻辑（Mock）。
- [ ] `self_healer.py` 成功调用真实 LLM 产生至少一次自愈指令。
- [ ] NKS 知识图谱已更新，包含 CRDT 和 P2P 相关事实。
- [ ] `metadata_audit.py` 运行结果为 100% SUCCESS。
- [ ] 全量类型存根 (.pyi) 已更新。

## 4. Out of Scope
- 本音轨不涉及 UI/UX 的视觉细节优化。
- 不涉及底层协议的根本性重设计。
