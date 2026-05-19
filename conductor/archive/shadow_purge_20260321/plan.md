---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: The Final Shadow Purge (TRK-033-SHADOW-PURGE)

## Phase 1: 演化奇点 (Evolution Loop Singularity)
### 任务 1.1: 增强 SporeDistiller 侦察能力
- [x] Task: 修改 `organs/D_Genesis/organs/spore_distiller.py`，增加对 `CodeSmell` 事实的识别逻辑。
- [x] Sub-task: 实装 `trigger_mutation()` 接口，直接脉冲调用 `AutoHealer`。

### 任务 1.2: 闭环验证
- [x] Task: 编写一个端到端测试，模拟一个低效函数被 Distiller 发现并被 Healer 自动化修复。

### 任务 1.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 1: Evolution Loop' (Protocol in workflow.md)

## Phase 2: 防御透明化 (Shield Hardening & Feedback)
### 任务 2.1: 实装物理盾预检
- [~] Task: 修改 `bin/bos_cli/status.py`，增加对 `cgroup.procs` 写入权限的物理检测。
- [x] Sub-task: 实装 `bos immunity doctor` 诊断子命令。

### 任务 2.2: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 2: Shield Feedback' (Protocol in workflow.md) (1a56775)

## Phase 3: 债务清偿 (Doc Debt Liquidation)
### 任务 3.1: 重写 KI 关键文档
- [~] Task: 更新 `organs/D_KnowledgeIntegration/docs/DEVELOPMENT.md`。
- [ ] Sub-task: 全局搜索并替换残余的 "mock" 术语。

### 任务 3.2: 奇点达成仪式
- [ ] Task: 发布 `v9.0.0-ABSOLUTE-SINGULARITY`。

### 任务 3.3: 验证
- [ ] Task: Conductor - User Manual Verification 'Phase 3: The Purge' (Protocol in workflow.md)
