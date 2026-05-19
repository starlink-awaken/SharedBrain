---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# SharedBrain B-OS 修复计划 — 基于六大场景深度Review

## Context

基于刚才对 SharedBrain B-OS 六大核心场景的深度 Review，发现以下关键问题需要修复：

### Review 发现汇总

| 场景 | 严重问题 | 影响 |
|------|---------|------|
| #1 Swarm自愈 | EAR广播网络缺失、内存存储重启丢失 | 无法真实施 |
| #2 知识Harvest | QualityGate阈值0.6硬编码、BM25失败无监控 | 运维困难 |
| #3 联邦拍卖 | Demo代码全mock，无真实实现 | 核心功能缺失 |
| #4 六层记忆 | L5集体记忆缺失、reputation方法名不一致 | 架构不完整 |
| #5 免疫响应 | THREAT_RESPONSES[1]重复、SafeMode无法退出 | 逻辑bug |
| #6 能量经济 | 全局单例、MIN_QUALITY_THRESHOLD硬编码 | 可维护性差 |

## 待修复任务 (按优先级)

### 🔴 P0 — 必须修复

1. **场景#3**: 实现真实 Epoch Omega 拍卖逻辑
   - TaskBidder.create_bid() 真实实现
   - P2P广播网络层
   - 拍卖结果存储

2. **场景#1**: EAR广播网络层
   - EmergencyAuditClient 持久化存储
   - EAR广播机制(gossip/pubsub)
   - 专家自动路由

### 🟡 P1 — 重要修复

3. **场景#4**: 统一 reputation 方法名
   - crdt_engine: `get_reputation` → `get_score`
   - 添加兼容别 名

4. **场景#5**: 免疫响应逻辑修复
   - 移除 THREAT_RESPONSES[1] 重复
   - 添加 SafeMode 优雅退出

5. **场景#2**: 统一质量阈值
   - 提取 `MIN_QUALITY_THRESHOLD = 0.6` 常量
   - 统一管理

### 🟢 P2 — 优化项

6. **场景#6**: 全局单例重构
   - 依赖注入替代全局 _ledger
   - 审计 `:memory:` 线程安全

7. **场景#4**: L5 集体记忆
   - 设计文档
   - 核心组件占位

## 关键文件

- `organs/D_Governance/organs/governance/federation/family_hive.py` — 联邦
- `organs/D_Immunity/organs/emergency_audit_client.py` — EAR Client
- `organs/D_Immunity/organs/emergency_audit_server.py` — EAR Server
- `organs/D_Memory/organs/crdt_engine.py` — CRDT Engine
- `organs/D_Immunity/organs/immunity_guard_constants.py` — 免疫常量
- `organs/D_Harvest/quality/gate.py` — 质量门控
- `organs/D_Economy/organs/nectar_engine.py` — Nectar引擎

## 验证方案

1. 单元测试: `pytest tests/unit/organs/ -v`
2. 集成测试: `pytest tests/integration/ -v`
3. 场景Demo验证:
   - `python docs/archive/legacy_20260428/demos/scenarios/scenario_f_swarm_rca.py`
   - `python docs/archive/legacy_20260428/demos/scenarios/scenario_d_omega_auction.py`
4. 代码质量: `ruff check organs/`
