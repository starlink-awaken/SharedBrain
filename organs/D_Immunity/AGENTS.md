---
Type: ModuleNavigator
Layer: L2
Domain: organs
Module: D-Immunity
Status: ACTIVE
Updated: 2026-03-10
Authority: 3
Compiled-From: [README.md, SECURITY.md]
Keywords: [immunity, security, RBAC, audit, sandbox, BaseMembrane, ZeroTrust, isolation]
---

# 🛡️ D-Immunity — 免疫安全域 (Zero-Trust Security & Audit)

## ⚡ 快查

- 修改 RBAC 规则 → `organs/rbac/` 或 `organs/policy/`
- 修改沙盒拦截逻辑 → `organs/membrane/` 或 `organs/base_membrane.py`
- 修改审计日志 → `organs/audit/`
- 查阅 ZeroTrust 配置 → `organs/zero_trust.py` 或 `config/`

## 🗺️ 位置与职责

> D-Immunity 是 B-OS 的免疫系统，负责零信任安全架构、威胁感知（TL0–TL5）、RBAC 访问控制、沙盒拦截与全量审计日志，确保所有操作经过显式授权。

**位置**: `organs/D-Immunity/`
**Layer**: D — Domain Organ
**Constraint**: `[!!] ZeroTrust_Enforcement` — 每次操作必须经过显式授权，无默认信任。

---

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `security_manager.py` | 安全编排主控制器，协调威胁检测与响应 | 执行任何需要安全审核的操作时 |
| `rbac.py` | RBAC 角色与权限管理，角色绑定与撤销 | 检查 Agent 角色、绑定权限、撤销访问时 |
| `permission_checker.py` | 逐操作权限验证 | 每次操作前验证 Agent 是否有权执行 |
| `permission_guard.py` | 权限守卫中间件，装饰器拦截 | 在函数/方法级别声明权限要求时 |
| `audit_ledger.py` | 安全事件审计账本，持久化记录 | 记录所有安全事件、授权决定、违规行为 |
| `audit_result.py` | 审计结果数据模型定义 | 序列化/反序列化审计记录时 |
| `syntax_auditor.py` | 代码语法审计，检测危险模式 | 提交新代码或执行动态代码时 |
| `health_check.py` | 免疫系统自检，验证安全组件存活 | 系统启动和定期健康探针时 |
| `metabolic_lock.py` | 代谢操作锁，防止并发安全竞争；psutil 真实 CPU/内存资源监控（`validate_internal_state()` + `monitor_agent_resources()`），`resource.setrlimit` 硬配额（Linux/macOS 自适应），eBPF 状态探测（Linux+bcc 可用时），macOS graceful degradation | 高风险操作需要独占锁，或排查资源超限/eBPF 集成状态时 |
| `runtime_call_tracker.py` | 运行时调用频率监控，每 Agent 滑动窗口计数，WARN/BLOCK 两级告警（WARN ≥100/min，BLOCK ≥500/min）；模块级单例 + `membrane_hook()` 回调 | 需要查询 Agent 调用频率或调试行为异常时 |
| `behavioral_fingerprint.py` | 行为基线建立（Welford 在线均值/标准差，`WARMUP_SAMPLES=10`）+ Z-score 偏差检测（`Z_SCORE_THRESHOLD=3.0`）+ 代谢冻结触发（连续 3 次异常 → ImmunityGuard 冻结） | 分析 Agent 异常行为模式，查询冻结状态时 |
| `runtime_hooks_init.py` | Daemon 启动钩子注册，将 RuntimeCallTracker 的 `membrane_hook` 注入 `BaseMembrane._MEMBRANE_RUNTIME_HOOK`，在 `_constraint_check()` 末尾非阻塞调用 | 排查 Membrane Hook 是否激活，或调试 Daemon 启动钩子序列时 |
| `secret_shield.py` | 密钥与敏感数据屏蔽 | 处理 API keys、tokens、credentials 时 |
| `self_healer.py` | 自动修复受损安全组件 | 检测到安全配置漂移时 |
| `redis_backends.py` | Redis 后端适配（速率限制、分布式锁） | 需要持久化速率限制状态时 |
| `persistent_rate_limiter.py` | 持久化速率限制器 | 防止 Agent 操作速率超限时 |
| `bayesian_updater.py` | 贝叶斯威胁模型更新 | 根据历史行为动态调整威胁评分时 |
| `causality_resonance_engine.py` | 因果共振分析，检测异常行为链 | 分析多步骤攻击模式时 |
| `role_audit_logger.py` | 角色变更专项审计日志 | 记录角色创建、修改、删除事件时 |
| `role_permissions.py` | 角色-权限映射表 | 查询或修改角色权限集时 |
| `resource_lock.py` | 资源级别锁管理 | 需要对特定资源加独占锁时 |
| `resource_telemetry.py` | 资源使用遥测，安全视角 | 监控异常资源消耗模式时 |
| `codexbar_telemetry.py` | CodexBar 专用遥测 | 追踪代码执行遥测数据时 |
| `devil_audit_gate.py` | 高风险操作恶魔审计门 | 执行 TL3+ 威胁级别操作前 |
| `matrix_core.py` | 安全矩阵核心逻辑 | 构建/查询安全决策矩阵时 |
| `matrix_models.py` | 安全矩阵数据模型 | 序列化矩阵状态时 |
| `main_controller.py` | 域控制器，对外统一入口 | 从外部域调用免疫服务时 |
| **`organs/l0_genome/`** | L0 基因组拦截层（最底层安全防线） | |
| `organs/l0_genome/interceptor.py` | 操作拦截器，捕获所有系统调用 | 实现 SACRED 路径保护时 |
| `organs/l0_genome/rule_engine.py` | 安全规则引擎，评估威胁等级 | 应用 TL0-TL5 响应规则时 |
| `organs/l0_genome/signature_validator.py` | 操作签名验证 | 验证操作来源合法性时 |
| `organs/l0_genome/violation_logger.py` | 违规行为专项日志 | 记录所有安全规则违反事件时 |
| `organs/l0_genome/models.py` | L0 层数据模型 | 序列化 L0 安全事件时 |
| **`organs/monitoring/`** | 实时安全监控子系统 | |
| `organs/monitoring/agent_monitor.py` | Agent 行为实时监控 | 追踪 Agent 操作序列时 |
| `organs/monitoring/alert_manager.py` | 安全告警管理，路由告警通知 | 安全事件需要推送告警时 |
| `organs/monitoring/metrics_collector.py` | 安全指标采集器 | 收集威胁统计、拦截率指标时 |
| `organs/monitoring/report_generator.py` | 安全报告生成器 | 生成定期安全审计报告时 |
| `data/` | 静态安全配置数据（规则集、白名单） | 加载威胁规则和权限配置时 |
| `rules/` | 域特定安全规则（DSL 规则文件） | 自定义威胁检测规则时 |

---

## ✍️ 操作规范

### 命名规范

- 所有 Python 模块：`snake_case`，必须包含模块 docstring，含 `Contracts` 部分
- 安全事件类型常量：`THREAT_LEVEL_*`（TL0–TL5）
- 权限标识符：`domain:resource:action` 三段式（如 `nucleus:z-core:write`）
- 审计事件 ID：UUID v4，所有审计记录必须携带
- RBAC 角色：大写字母（如 `AGENT_WORKER`, `PRIME_ADMIN`）

### 约束

| 约束 | 规则 |
|------|------|
| **ZeroTrust** | 每次操作必须经过显式授权检查，绝无默认允许 |
| **SACRED 路径** | `nucleus/Z-Core` 和 `nucleus/Z-Microkernel/organs/_shield_mixin.py` 受 BaseMembrane 强制保护 |
| **威胁响应** | TL0–TL1: 记录日志; TL2+: 自动隔离到 `quarantine/`; TL4–TL5: 触发 Safe Mode |
| **隔离区** | 隔离文件 7 天自动清理，记录完整审计链 |
| **修复令牌** | 非关键操作在 Safe Mode 下需持有有效修复令牌 |
| **审计完整性** | 审计日志不可删除、不可篡改，异步写入不阻塞主流程 |
| **速率限制** | 所有外部 Agent 操作受 `persistent_rate_limiter.py` 约束 |

---

## 🔗 依赖关系

- **依赖于**:
  - `nucleus/Z-Microkernel/` — BaseMembrane 沙盒拦截基础设施
  - `nucleus/Z-Core/` — 核心系统原语
  - Redis — 持久化速率限制和分布式锁后端
- **被依赖于**:
  - 所有 D-* 域 — 操作前须通过 D-Immunity 权限检查
  - `conductor/` — 编排层调用安全检查
  - `nucleus/Z-Spore/` — 启动时初始化安全上下文
- **对外接口**:
  - `main_controller.py` — 域统一 RPC 入口
  - `permission_checker.py` — 同步权限检查 API
  - `audit_ledger.py` — 审计事件写入 API
  - BOS-URI: `bos://immunity/rbac/*`, `bos://immunity/audit/*`, `bos://immunity/threat/*`

---

## 📐 标准器官模式

所有 D-* 域遵循相同的目录结构：

```
D-Immunity/
├── __init__.py              ← 导出域主类（SecurityManager）
├── main_controller.py       ← 对外统一 RPC 入口
├── organs/                  ← 内部实现子模块
│   ├── adapters/            ← 外部系统适配器（Redis, 外部 SIEM）
│   ├── core/                ← 核心逻辑（预留扩展）
│   ├── l0_genome/           ← L0 基因组拦截层（最底层防线）
│   ├── models/              ← 内部数据模型
│   ├── monitoring/          ← 实时监控子系统
│   ├── services/            ← 服务层（预留扩展）
│   └── utils/               ← 工具函数
├── data/                    ← 静态配置数据
├── rules/                   ← 域特定规则文件
├── SECURITY.md              ← 安全政策文档
└── README.md                ← 人类可读文档
```

---

## ✅ 验证与测试

```bash
python3 -m pytest tests/unit/organs/D-Immunity/ -q --override-ini="addopts=" --timeout=60
```

**关键测试场景**:
- RBAC 角色绑定与权限检查
- TL0–TL5 威胁等级升级与自动隔离
- SACRED 路径拦截（不应被绕过）
- 修复令牌签发与验证
- 审计日志完整性（写入后不可变）
- 速率限制器（超限后操作被拒绝）

---

## 📚 文档位置

- `organs/D-Immunity/README.md` — 完整架构设计与使用指南
- `organs/D-Immunity/SECURITY.md` — 安全策略与威胁模型
- `docs/` — B-OS 系统级安全架构文档

---

## 🔄 如何更新本文件

新增安全机制时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate organs/D-Immunity/AGENTS.md`
